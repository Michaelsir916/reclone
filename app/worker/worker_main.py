"""
Userbot worker: startup recovery and multi-account supervision.
Run as: python main.py worker

Job execution itself lives in userbot_manager: one runner per active userbot
account, all working in parallel. This module owns startup recovery, the
singleton "primary" duties (scans, deletes, channel resolution) and every
admin notification.
"""
from __future__ import annotations

import asyncio
import logging
import signal
from datetime import datetime, timedelta
from typing import Optional

from telethon import TelegramClient
from telethon.errors import FloodWaitError

from app.config import Config
from app.network_errors import is_network_error
from app.repositories import job_repo, state_repo, scan_repo, userbot_repo, script_repo
from app.worker.scan_engine import ScanEngine
from app.worker.telegram_utils import get_entity_safe

logger = logging.getLogger(__name__)

_shutdown_event: asyncio.Event | None = None
_resolve_trigger: asyncio.Event | None = None

# How many channel probes one pass may spend. A probe is the most FloodWait-prone
# thing the worker does, so a list of twenty new channels is drained over several
# cycles rather than fired off in one burst.
_CHANNEL_PROBE_PER_CYCLE = 5

# One ScanEngine per client instance (only the primary runner ever uses these).
_scan_engines: dict[int, ScanEngine] = {}


def signal_resolve_now() -> None:
    """Called from bot handlers to wake the worker for immediate channel resolution."""
    if _resolve_trigger is not None:
        _resolve_trigger.set()


def run(config: Config) -> None:
    """Entry point for the worker process (blocking)."""
    asyncio.run(_async_run(config))


# Expose for combined mode in main.py
async def run_async(config: Config) -> None:
    await _async_run(config)


async def _async_run(config: Config) -> None:
    global _shutdown_event, _resolve_trigger
    _shutdown_event = asyncio.Event()
    _resolve_trigger = asyncio.Event()

    # Register signal handlers for graceful shutdown
    loop = asyncio.get_event_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, _request_shutdown)
        except NotImplementedError:  # nosec B110 — intentional: Windows doesn't support add_signal_handler
            pass

    # Single-account installs keep working untouched: the .env session is
    # registered as the default account the first time the worker starts.
    userbot_repo.ensure_default(config.TELETHON_SESSION)

    # Staged downloads are cleaned up in a `finally`, which survives a failed
    # send but not a killed process. Nothing can be in flight this early, so
    # anything still there is debris from a previous run.
    from app.worker.copy_engine import cleanup_temp_media
    cleanup_temp_media()

    _startup_recovery()

    active = userbot_repo.get_active()
    logger.info(
        "Worker starting with %d active userbot account(s): %s",
        len(active), ", ".join(u.display() for u in active) or "—",
    )

    from app.worker.userbot_manager import UserbotManager
    manager = UserbotManager(config, _shutdown_event)
    manager.set_resolve_trigger(_resolve_trigger)

    try:
        await manager.run()
    finally:
        state_repo.set_worker_status("stopped")
        _scan_engines.clear()
        logger.info("Worker stopped cleanly")


# ── Primary-account duties (scans, deletes, channel resolution) ───────────────

def _get_scan_engine(client: TelegramClient) -> ScanEngine:
    key = id(client)
    engine = _scan_engines.get(key)
    if engine is None:
        engine = ScanEngine(client)
        _scan_engines[key] = engine
    return engine


async def run_primary_duties(client: TelegramClient) -> bool:
    """
    Work that must happen on exactly one account: duplicate scans, bulk
    deletes and the heartbeat.

    Channel access checks are deliberately not here — they are per-account and
    every runner performs its own (see check_channels_for_account).

    Returns True if a scan or delete ran (so the caller should loop again
    immediately instead of sleeping).
    """
    scan_engine = _get_scan_engine(client)

    scan_task = scan_repo.get_pending_scan()
    if scan_task:
        logger.info(
            "Picked up duplicate scan #%d for channel=%s",
            scan_task["scan_id"], scan_task["channel_ref"],
        )
        try:
            await scan_engine.run_scan(scan_task["scan_id"])
            await send_scan_completion_notification(client, scan_task["scan_id"])
        except Exception as e:
            if is_network_error(e):
                logger.warning(
                    "Scan #%d: network error (%s) — resetting to pending for retry",
                    scan_task["scan_id"], e,
                )
                scan_repo.reset_running_scans_to_pending()
            else:
                logger.exception("Scan #%d: unexpected error: %s", scan_task["scan_id"], e)
                scan_repo.fail_scan(scan_task["scan_id"], str(e)[:500])
        return True

    del_task = scan_repo.get_pending_delete_job()
    if del_task:
        logger.info(
            "Picked up delete job #%d for scan_id=%d channel=%s",
            del_task["id"], del_task["scan_id"], del_task["channel_ref"],
        )
        await scan_engine.run_delete(
            del_task["id"], del_task["scan_id"], del_task["channel_ref"]
        )
        await send_delete_completion_notification(client, del_task["id"], del_task["scan_id"])
        return True

    state_repo.heartbeat()
    _requeue_stranded_jobs()
    await park_queue_if_all_capped(client)
    return False


def _requeue_stranded_jobs() -> None:
    """
    Rescue sharded jobs that finished their last chunk but were never closed.

    See job_chunk_repo.find_stranded_jobs for how a job gets into that state.
    Putting it back to 'pending' is enough: the account that claims it re-plans
    nothing (its chunks already exist and are done) and goes straight to closing
    it out, report included.
    """
    from app.repositories import job_chunk_repo

    for job_id in job_chunk_repo.find_stranded_jobs():
        logger.warning(
            "Job #%d: all chunks done but the job was never closed — re-queuing "
            "so an account can finalise it",
            job_id,
        )
        job_repo.update_status(job_id, "pending")


def _request_shutdown() -> None:
    logger.info("Shutdown signal received")
    if _shutdown_event:
        _shutdown_event.set()


def _startup_recovery() -> None:
    """
    Inspect DB state on startup and recover safely.

    Recovery cases:
    1. worker_state.status = 'running' with a current_job_id
       → The worker crashed mid-job. Re-queue the job as 'pending'.
       The copy engine will resume from last_processed_id using the
       copied_messages dedup table.

    2. Any jobs stuck in status='running' (orphaned from a previous crash
       where worker_state wasn't updated)
       → Re-queue them as 'pending'.

    3. Jobs in 'waiting_retry' are left as-is. The poll loop handles
       next_retry_at correctly.

    4. clean shutdown (idle/stopped) — just log and continue.

    5. Any userbot assignment from the previous run is stale — clear them all so
       jobs can be claimed fresh by whichever accounts come up this time. The same
       goes for job chunks: nobody holds one across a restart, and each keeps its
       own checkpoint, so a re-claimed chunk resumes instead of restarting.
    """
    logger.info("Running startup recovery...")
    ws = state_repo.get_worker_state()
    recovered = 0

    cleared = job_repo.clear_all_assignments()
    if cleared:
        logger.info("Recovery: cleared %d stale userbot assignment(s)", cleared)

    from app.repositories import job_chunk_repo
    chunks = job_chunk_repo.release_all_running()
    if chunks:
        logger.info("Recovery: released %d job chunk(s) held at shutdown", chunks)

    if ws.status == "running" and ws.current_job_id:
        job = job_repo.get_by_id(ws.current_job_id)
        if job and job.status == "running":
            logger.warning(
                "Recovery: job #%d was running at shutdown. "
                "Checkpoint: msg_id=%s. Re-queuing as pending.",
                job.id, job.last_processed_id,
            )
            job_repo.update_status(job.id, "pending")
            recovered += 1
        elif job and job.status in ("completed", "cancelled", "failed"):
            logger.info(
                "Recovery: job #%d already in terminal state '%s' — no action needed",
                job.id, job.status,
            )
    elif ws.status in ("running",):
        logger.warning("Recovery: worker_state shows running but no job_id — resetting to idle")

    # Also catch any orphaned 'running' jobs (defensive)
    orphaned = job_repo.get_all(status_filter=["running"])
    for job in orphaned:
        logger.warning(
            "Recovery: orphaned job #%d '%s' in running state — re-queuing",
            job.id, job.name,
        )
        job_repo.update_status(job.id, "pending")
        recovered += 1

    # Reset any scans stuck in 'running' state from a previous crash
    stuck_scans = scan_repo.reset_running_scans_to_pending()
    if stuck_scans:
        logger.info("Recovery: reset %d stuck scan(s) back to pending", stuck_scans)

    # Ad-hoc tasks stuck 'running' are marked as errored, not retried: a snippet may
    # have side effects, so re-running an interrupted task could duplicate them.
    stuck_tasks = script_repo.reset_running_tasks_to_error("Stopped due to worker restart")
    if stuck_tasks:
        logger.info("Recovery: marked %d interrupted ad-hoc task(s) as error", stuck_tasks)

    if recovered:
        logger.info("Recovery: re-queued %d job(s)", recovered)
    elif not stuck_scans:
        logger.info("Recovery: no action needed")

    state_repo.set_worker_status("idle")



async def _notify(chat_id_str: str | None, text: str, ref_id: int, label: str) -> None:
    """
    Send a notification via the management bot. Shared helper for all worker notifications.

    `ref_id` is whatever the notification is about — usually a job, but not
    always. The log line says so rather than calling every id a job: printing
    "Job #12" for a *source* #12 sent anyone grepping the log for that job
    chasing an event that had nothing to do with it.
    """
    if not chat_id_str:
        return
    try:
        chat_id = int(chat_id_str)
    except (ValueError, TypeError):
        return
    from app.bot.bot_main import send_notification
    await send_notification(chat_id, text)
    logger.info("Notification sent [%s] for #%d", label, ref_id)


async def send_network_disruption_notification(
    client: TelegramClient,
    job_id: int,
    error_msg: str,
    *,
    reconnecting: bool = False,
    resumed: bool = False,
) -> None:
    job = job_repo.get_by_id(job_id)
    job_name = job.name if job else f"#{job_id}"

    if resumed:
        text = (
            f"✅ <b>Network disconnect — reconnected</b>\n\n"
            f"📋 Job: <b>{job_name}</b>\n"
            f"▶️ The job continues from the last checkpoint."
        )
    elif reconnecting:
        text = (
            f"⚠️ <b>Network disconnect during a job</b>\n\n"
            f"📋 Job: <b>{job_name}</b>\n"
            f"🔌 The job stopped at the last checkpoint.\n"
            f"🔄 Trying to reconnect automatically..."
        )
    else:
        text = (
            f"❌ <b>Network disconnect — job failed</b>\n\n"
            f"📋 Job: <b>{job_name}</b>\n"
            f"💬 Details: {error_msg}"
        )

    await _notify(state_repo.get_setting("main_chat_id"), text, job_id, f"network_disruption resumed={resumed}")


async def send_flood_wait_notification(
    client: TelegramClient,
    job_id: int,
    wait_s: int,
    max_retries: int,
    label: str,
) -> None:
    """
    Telegram throttled an account past the job's retry budget.

    Reported separately from a network disruption: nothing is wrong with the
    connection, and calling it one sent the admin chasing a problem that did not
    exist. This is Telegram asking for a slower pace.
    """
    job = job_repo.get_by_id(job_id)
    job_name = job.name if job else f"#{job_id}"
    text = (
        f"🐢 <b>Telegram asked to slow down (FloodWait)</b>\n\n"
        f"📋 Job: <b>{job_name}</b>\n"
        f"🤖 Account: <b>{label}</b>\n"
        f"⏳ Last wait: {wait_s} seconds\n"
        f"🔁 All {max_retries} attempts used — the job was paused.\n\n"
        f"The account is not blocked. You can press 'Resume' to continue from the checkpoint, "
        f"and it is advisable to increase the delays in Settings first."
    )
    await _notify(state_repo.get_setting("main_chat_id"), text, job_id, "flood_wait")


async def send_no_access_notification(
    client: TelegramClient, job_id: int, tried_accounts: int
) -> None:
    """Every active userbot lacks access to this job's channels — tell the admin."""
    from app.repositories import source_repo as _src_repo

    job = job_repo.get_by_id(job_id)
    if job is None:
        return
    src = _src_repo.get_source_by_id(job.source_id)
    dst_str = ", ".join(
        d.display() if (d := _src_repo.get_destination_by_id(i)) else f"#{i}"
        for i in job.destination_id_list()
    )

    def _esc(s: str) -> str:
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    text = (
        f"🚫 <b>No access to the channel</b>\n\n"
        f"📋 Job: <b>{_esc(job.name)}</b>\n"
        f"📡 Source: {_esc(src.display() if src else f'#{job.source_id}')}\n"
        f"📤 Destination: {_esc(dst_str)}\n\n"
        f"Tried {tried_accounts} userbot accounts — none of them is a member of the channel.\n"
        f"Add one of the accounts to the channel and restart the job."
    )
    await _notify(state_repo.get_setting("main_chat_id"), text, job_id, "no_access")


async def send_completion_notification(client: TelegramClient, job_id: int) -> None:
    """Send job summary to the admin chat via the management bot after a job ends."""
    from app.repositories import source_repo

    job = job_repo.get_by_id(job_id)
    if not job or job.status not in ("completed", "failed"):
        return

    src = source_repo.get_source_by_id(job.source_id)

    src_str = src.display() if src else f"#{job.source_id}"
    dst_str = ", ".join(
        d.display() if (d := source_repo.get_destination_by_id(i)) else f"#{i}"
        for i in job.destination_id_list()
    )

    def _esc(s: str) -> str:
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    status_emoji = "✅" if job.status == "completed" else "❌"
    status_word = "completed" if job.status == "completed" else "failed"

    report_line = ""
    if job.report_url:
        report_line = f'\n\n📋 <a href="{job.report_url}">Error / skip report</a>'

    text = (
        f"{status_emoji} <b>{_esc(job.name)}</b> — {status_word}\n\n"
        f"📡 Source: {_esc(src_str)}\n"
        f"📤 Destination: {_esc(dst_str)}\n\n"
        f"📊 Copied: {job.copied_count:,} | Skipped: {job.skipped_count:,} | Failed: {job.failed_count:,}"
        f"{report_line}"
    )

    await _notify(state_repo.get_setting("main_chat_id"), text, job_id, "completion")


async def send_scan_completion_notification(client: TelegramClient, scan_id: int) -> None:
    """Send scan result summary to the admin chat after a scan ends."""
    scan = scan_repo.get_scan_by_id(scan_id)
    if not scan:
        return

    status = scan.get("status", "")
    channel_name = scan.get("channel_title") or scan.get("channel_ref") or "?"
    scanned = scan.get("messages_scanned", 0)
    groups = scan.get("duplicate_groups", 0)
    wasted = scan.get("wasted_count", 0)
    report_url = scan.get("report_url")
    error_msg = scan.get("error_msg") or ""

    def _esc(s: str) -> str:
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    if status == "done":
        if groups == 0:
            text = (
                f"✅ <b>Duplicate scan completed</b>\n\n"
                f"📡 Channel: <b>{_esc(channel_name)}</b>\n"
                f"📊 Scanned: <b>{scanned:,}</b> messages\n"
                f"🎉 No duplicates found!"
            )
        else:
            report_line = ""
            if report_url:
                report_line = f'\n\n📄 <a href="{report_url}">Detailed report with links</a>'
            text = (
                f"✅ <b>Duplicate scan completed</b>\n\n"
                f"📡 Channel: <b>{_esc(channel_name)}</b>\n"
                f"📊 Scanned: <b>{scanned:,}</b> messages\n"
                f"🔁 Duplicate groups: <b>{groups:,}</b>\n"
                f"🗑 Can be deleted: <b>{wasted:,}</b> messages"
                f"{report_line}"
            )
    else:
        text = (
            f"❌ <b>Duplicate scan failed</b>\n\n"
            f"📡 Channel: <b>{_esc(channel_name)}</b>\n"
            f"💬 Error: {_esc(error_msg[:200])}"
        )

    chat_id_str = state_repo.get_setting("main_chat_id")
    if not chat_id_str:
        return
    try:
        chat_id = int(chat_id_str)
    except (ValueError, TypeError):
        return
    from app.bot.bot_main import send_notification
    await send_notification(chat_id, text)
    logger.info("Scan #%d: completion notification sent", scan_id)


async def send_delete_completion_notification(
    client: TelegramClient, delete_job_id: int, scan_id: int
) -> None:
    """Send bulk-delete result summary to the admin chat."""
    scan = scan_repo.get_scan_by_id(scan_id)
    channel_name = (scan or {}).get("channel_title") or (scan or {}).get("channel_ref") or "?"

    from app.repositories.scan_repo import get_latest_delete_job
    del_job = get_latest_delete_job(scan_id)
    if not del_job:
        return

    del_status = del_job.get("status", "")
    deleted = del_job.get("deleted_count", 0)
    error_msg = del_job.get("error_msg") or ""

    def _esc(s: str) -> str:
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    if del_status == "done":
        text = (
            f"🗑 <b>Duplicate deletion completed</b>\n\n"
            f"📡 Channel: <b>{_esc(channel_name)}</b>\n"
            f"✅ Deleted: <b>{deleted:,}</b> messages"
        )
    else:
        text = (
            f"❌ <b>Duplicate deletion failed</b>\n\n"
            f"📡 Channel: <b>{_esc(channel_name)}</b>\n"
            f"💬 Error: {_esc(error_msg[:200])}"
        )

    chat_id_str = state_repo.get_setting("main_chat_id")
    if not chat_id_str:
        return
    try:
        chat_id = int(chat_id_str)
    except (ValueError, TypeError):
        return
    from app.bot.bot_main import send_notification
    await send_notification(chat_id, text)
    logger.info("Delete job #%d: completion notification sent", delete_job_id)


async def send_task_completion_notification(task_id: int) -> None:
    """Send the result of an ad-hoc code task back to the admin via the control bot."""
    task = script_repo.get_task(task_id)
    if not task:
        return

    from app.repositories import userbot_repo as _ub_repo
    from app.ui.texts import esc

    ub = _ub_repo.get_by_id(task["userbot_id"])
    label = esc(ub.display()) if ub else f"#{task['userbot_id']}"

    if task.get("status") == "done":
        header = "✅ <b>Code run completed</b>"
    else:
        header = "❌ <b>Code run failed</b>"

    # Escape first, then trim to fit: esc() expands &, <, > (one char → up to five),
    # so trimming the raw output could still blow past Telegram's 4096-char cap once
    # escaped — and an over-long message is silently dropped by send_notification.
    body = esc(task.get("output") or "(no output)")
    frame = (
        f"{header}\n\n"
        f"🤖 Account: <b>{label}</b>\n"
        f"🆔 Task: <code>#{task['id']}</code>\n\n"
        f"<pre></pre>"
    )
    budget = 4096 - len(frame) - 20  # small safety margin for the truncation note
    if len(body) > budget:
        body = body[:budget]
        # Never cut mid-entity (e.g. inside "&lt;") — Telegram would reject the whole
        # message. Back off to before any dangling '&' with no matching ';'.
        amp = body.rfind("&")
        if amp > body.rfind(";"):
            body = body[:amp]
        body += "\n…(output truncated)"

    text = (
        f"{header}\n\n"
        f"🤖 Account: <b>{label}</b>\n"
        f"🆔 Task: <code>#{task['id']}</code>\n\n"
        f"<pre>{body}</pre>"
    )

    chat_id_str = task.get("chat_id")
    if chat_id_str in (None, ""):
        chat_id_str = state_repo.get_setting("main_chat_id")
    if not chat_id_str:
        return
    try:
        chat_id = int(chat_id_str)
    except (ValueError, TypeError):
        return
    from app.bot.bot_main import send_notification
    await send_notification(chat_id, text)
    logger.info("Ad-hoc task #%d: completion notification sent", task_id)


def account_is_capped(userbot_id: int) -> bool:
    """
    True once this account has copied its DAILY_LIMIT for the day.

    Telegram enforces its limits per account, so the cap is a fact about the
    *account*, never about the job: a capped account simply stops claiming work
    (see UserbotRunner._loop) while the others keep going at full speed. Only
    when every active account is capped does the queue wait — park_queue_if_all_capped.
    """
    from app.ui.texts import DAILY_LIMIT

    return job_repo.get_daily_count_for_userbot(userbot_id) >= DAILY_LIMIT


def _next_midnight_il() -> datetime:
    from datetime import timezone
    from zoneinfo import ZoneInfo

    now_il = datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Jerusalem"))
    return (now_il + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)


async def park_queue_if_all_capped(client: TelegramClient) -> None:
    """
    Hold the queue until midnight only when *no* account has budget left.

    Without this the queue would sit at 'pending' with nobody able to claim it and
    no word to the admin. With it, the wait is explicit and announced — and it can
    never happen while a single account still has quota to spend.
    """
    from app.ui.texts import DAILY_LIMIT

    active = userbot_repo.get_active()
    if not active:
        return
    if any(not account_is_capped(u.id) for u in active):
        return

    parked = job_repo.get_all(status_filter=["pending"])
    if not parked:
        return

    next_midnight_il = _next_midnight_il()
    from datetime import timezone
    retry_at = next_midnight_il.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    for job in parked:
        job_repo.update_status(
            job.id,
            "waiting_retry",
            error=f"Daily limit: all accounts have transferred {DAILY_LIMIT:,} messages today",
            next_retry_at=retry_at,
        )
        logger.warning(
            "Job #%d: every active account (%d) is out of daily quota — parked until %s",
            job.id, len(active), retry_at,
        )
        await send_daily_limit_notification(client, job.id, next_midnight_il)


async def send_daily_limit_notification(
    client: TelegramClient, job_id: int, next_midnight_il
) -> None:
    """Tell the admin the queue is out of daily quota on every account."""
    from app.ui.texts import DAILY_LIMIT, esc

    job = job_repo.get_by_id(job_id)
    job_name = esc(job.name) if job else f"#{job_id}"
    resume_time = next_midnight_il.strftime("%d/%m/%Y 00:00")

    accounts = "\n".join(
        f"🔸 {esc(ub.display())}: <b>{job_repo.get_daily_count_for_userbot(ub.id):,}</b>"
        f" / {DAILY_LIMIT:,}"
        for ub in userbot_repo.get_active()
    )

    text = (
        f"⏸ <b>Daily limit reached</b>\n\n"
        f"📋 Job: <b>{job_name}</b>\n\n"
        f"All userbot accounts have used up their daily quota:\n"
        f"{accounts}\n\n"
        f"🕛 The job will resume automatically tomorrow at midnight ({resume_time}).\n"
        f"<i>Adding another account will increase the total quota.</i>"
    )

    await _notify(state_repo.get_setting("main_chat_id"), text, job_id, "daily_limit")


async def check_channels_for_account(
    client: TelegramClient, userbot_id: int, max_probes: Optional[int] = None
) -> int:
    """
    Probe every source/destination this account hasn't checked yet and record
    whether it can reach them, so the UI can report access per account.

    Access is a per-account fact: one userbot may be a member of a channel while
    another is not. Every active account therefore runs this for itself, and the
    first one that gets through also fills in the channel's title, ID and extra
    info — a channel is resolvable as long as *some* account can see it.

    Paced on purpose. A probe is up to six API calls, most of them the resolve
    family with the longest FloodWaits Telegram hands out, and this used to run
    with no gap at all across every account at once from a single IP. A long
    pending list now drains over several cycles instead of in one burst.
    `max_probes` is the API budget for this pass — the caller lowers it while the
    account is busy copying, so the pacing never stalls a running job.

    Returns the number of seconds the caller should hold off before probing
    again: 0 normally, the FloodWait's own figure when Telegram asked us to wait.
    **Never sleeps that figure off itself** — this runs on the runner's poll loop
    and on the copy engine's per-message callback, so sleeping out a
    resolve-family FloodWait (routinely hundreds of seconds, sometimes hours)
    would take the whole account, and any job it was mid-way through, down with it.
    """
    from app.repositories import channel_access_repo, source_repo

    pending = channel_access_repo.get_unchecked_channels(userbot_id)
    if not pending:
        return 0

    delay_s = state_repo.get_int_setting("channel_check_delay_ms", 3000) / 1000.0
    budget = max(1, max_probes or _CHANNEL_PROBE_PER_CYCLE)
    spent = 0        # API budget spent, metadata passes included
    done = 0         # channels actually answered for

    for kind, channel_id, channel_ref in pending:
        if spent >= budget:
            logger.info(
                "Userbot #%d: %d channel(s) still unchecked — continuing next cycle",
                userbot_id, len(pending) - done,
            )
            return 0

        is_source = kind == channel_access_repo.KIND_SOURCE
        channel = (
            source_repo.get_source_by_id(channel_id)
            if is_source
            else source_repo.get_destination_by_id(channel_id)
        )
        if channel is None:
            continue  # deleted while we were working through the list

        if spent:
            await asyncio.sleep(delay_s)
        spent += 1

        try:
            entity = await get_entity_safe(client, channel_ref)
            # get_entity alone resolves public channels without membership; read one
            # message so the probe reflects what a job would actually be able to do.
            await client.get_messages(entity, limit=1)
        except FloodWaitError as e:
            # Not an access answer. Recording it as "no access" wrote a row that
            # get_unchecked_channels then filtered out, so the channel was never
            # probed again and looked permanently unreachable in the UI.
            logger.warning(
                "Userbot #%d: FloodWait %ds while probing %s '%s' — stopping this "
                "cycle, the channel stays unchecked",
                userbot_id, e.seconds, kind, channel_ref,
            )
            return e.seconds
        except Exception as e:
            channel_access_repo.record(kind, channel_id, userbot_id, False, str(e)[:300])
            logger.info(
                "Userbot #%d has no access to %s '%s' (%s): %s",
                userbot_id, kind, channel.name, channel_ref, e,
            )
            _mark_unreachable_if_nobody_has_access(kind, channel_id, str(e))
            done += 1
            continue

        channel_access_repo.record(kind, channel_id, userbot_id, True, None)
        done += 1
        logger.info(
            "Userbot #%d has access to %s '%s'", userbot_id, kind, channel.name
        )

        if channel.resolved_id is None:
            # Four more metadata calls — counted against the same budget.
            spent += 1
            try:
                await _resolve_channel_info(client, kind, channel_id, entity, channel_ref)
            except FloodWaitError as e:
                logger.warning(
                    "Userbot #%d: FloodWait %ds while reading metadata for %s '%s' — "
                    "access is recorded, the details will be filled in later",
                    userbot_id, e.seconds, kind, channel_ref,
                )
                return e.seconds

    return 0


async def _resolve_channel_info(
    client: TelegramClient, kind: str, channel_id: int, entity, channel_ref: str
) -> None:
    """Fill in title, ID and extra info for a channel this account can reach."""
    from app.repositories import channel_access_repo, source_repo

    is_source = kind == channel_access_repo.KIND_SOURCE
    title = getattr(entity, "title", channel_ref)

    if is_source:
        source_repo.update_source_resolved(channel_id, title, entity.id)
        source_repo.update_source_name(channel_id, title)
        source_repo.set_source_validation_error(channel_id, None)
    else:
        source_repo.update_destination_resolved(channel_id, title, entity.id)
        source_repo.update_destination_name(channel_id, title)
        source_repo.set_dest_validation_error(channel_id, None)
    logger.info("Resolved %s '%s': %s (id=%d)", kind, channel_ref, title, entity.id)

    # Metadata is a bonus — the channel is already resolved and reachable without it.
    try:
        extra = await _fetch_channel_extra_info(client, entity)
    except FloodWaitError:
        # The one failure that is not a bonus: it means we are being throttled,
        # and the caller has to stop probing rather than carry on to the next
        # channel and make it worse.
        raise
    except Exception as e:
        logger.warning("Could not fetch extra info for %s '%s': %s", kind, channel_ref, e)
        return

    was_restricted = _is_forwards_restricted(kind, channel_id)
    if is_source:
        source_repo.update_source_extra_info(channel_id, **extra)
    else:
        source_repo.update_destination_extra_info(channel_id, **extra)

    # Telling the admin now, before a job is ever started on this channel, is the
    # whole point: it changes how the copy will behave.
    if is_source and extra.get("forwards_restricted") and not was_restricted:
        await send_forwards_restricted_notification(channel_id)


def _mark_unreachable_if_nobody_has_access(kind: str, channel_id: int, error: str) -> None:
    """
    Flag the channel as inaccessible only once every active account has tried and
    failed — a single account's failure says nothing while others may still get in.
    """
    from app.repositories import channel_access_repo, source_repo

    if channel_access_repo.any_active_has_access(kind, channel_id):
        return
    if channel_access_repo.pending_active_checks(kind, channel_id) > 0:
        return

    if kind == channel_access_repo.KIND_SOURCE:
        source_repo.set_source_validation_error(channel_id, error)
    else:
        source_repo.set_dest_validation_error(channel_id, error)


async def _fetch_channel_extra_info(client: TelegramClient, entity) -> dict:
    """Fetch additional channel metadata. Returns a dict ready for update_*_extra_info."""
    from telethon.tl.types import (
        InputMessagesFilterPhotos,
        InputMessagesFilterVideo,
        InputMessagesFilterDocument,
    )

    from telethon.tl.types import Channel

    username = getattr(entity, "username", None)
    participants_count = getattr(entity, "participants_count", None)
    about = getattr(entity, "about", None)
    verified = bool(getattr(entity, "verified", False))
    # Free: the resolved Channel object already carries the flag, so knowing
    # whether the channel blocks forwarding costs no extra call. Only a real
    # Channel is authoritative, though — for anything else (a basic group, a
    # user) None is passed through and the stored answer is left alone, so
    # weaker metadata can never erase what a refused forward actually proved.
    forwards_restricted = bool(getattr(entity, "noforwards", False)) \
        if isinstance(entity, Channel) else None

    if getattr(entity, "broadcast", False):
        channel_type = "channel"
    elif getattr(entity, "megagroup", False):
        channel_type = "supergroup"
    elif getattr(entity, "gigagroup", False):
        channel_type = "community"
    else:
        channel_type = "group"

    # Every count is optional, so a failure is swallowed — with one exception.
    # A FloodWaitError swallowed here is exactly what makes the *next* call
    # flood too: these four run back to back on every newly resolved channel,
    # so the throttling above only works if this one error is allowed out.
    async def _count(**kwargs) -> Optional[int]:
        try:
            msgs = await client.get_messages(entity, limit=1, **kwargs)
            return msgs.total
        except FloodWaitError:
            raise
        except Exception:  # nosec B110 — optional metadata, failure is non-fatal
            return None

    total_messages = await _count()
    photos_count = await _count(filter=InputMessagesFilterPhotos)
    videos_count = await _count(filter=InputMessagesFilterVideo)
    docs_count = await _count(filter=InputMessagesFilterDocument)

    return {
        "username": username,
        "participants_count": participants_count,
        "about": about,
        "verified": verified,
        "channel_type": channel_type,
        "total_messages": total_messages,
        "photos_count": photos_count,
        "videos_count": videos_count,
        "docs_count": docs_count,
        "forwards_restricted": forwards_restricted,
    }


def _is_forwards_restricted(kind: str, channel_id: int) -> bool:
    """Current stored answer for one channel. Unknown counts as 'not restricted'."""
    from app.repositories import channel_access_repo, source_repo

    channel = (
        source_repo.get_source_by_id(channel_id)
        if kind == channel_access_repo.KIND_SOURCE
        else source_repo.get_destination_by_id(channel_id)
    )
    return bool(channel and channel.forwards_restricted)


async def note_forwards_restricted(source_id: int) -> None:
    """
    Record that a source blocks forwarding, alerting the admin the first time.

    Called from the copy engine, which is the authoritative witness: it learns
    this from Telegram refusing an actual forward, so it catches a channel whose
    metadata was never fetched as well as one that changed the setting later.
    The transition itself is the guard — no separate "already told them" column.
    """
    from app.repositories import source_repo

    src = source_repo.get_source_by_id(source_id)
    if src is None or src.forwards_restricted:
        return
    source_repo.set_source_forwards_restricted(source_id, True)
    await send_forwards_restricted_notification(source_id)


async def send_forwards_restricted_notification(source_id: int) -> None:
    """Tell the admin a source channel blocks forwarding, and what that means."""
    from app.repositories import source_repo
    from app.ui.texts import esc, toggle_is_on

    src = source_repo.get_source_by_id(source_id)
    if src is None:
        return

    settings = state_repo.get_settings_dict()
    if toggle_is_on(settings, "allow_download_upload"):
        conns = state_repo.get_int_setting("parallel_connections", 8)
        status_line = (
            f"✅ Copying will continue — each file is transferred in full, across {conns} parallel connections "
            f"to shorten the time.\n"
            f"⏱ Expect a slower pace than a regular channel, especially with large files."
        )
    else:
        status_line = (
            "⛔ Copying from this channel is off: the <b>Copy protected channels</b> switch in Settings "
            "is not enabled, so the messages will be marked as failed."
        )

    text = (
        f"🔒 <b>Protected channel — forwarding blocked</b>\n\n"
        f"📡 Source: <b>{esc(src.display())}</b>\n\n"
        f"The channel is marked in Telegram as protected content. Telegram blocks both regular forwarding "
        f"and sending by file reference, so <b>there is no way to copy from it without transferring "
        f"the file itself</b>.\n"
        f"{status_line}"
    )

    await _notify(state_repo.get_setting("main_chat_id"), text, source_id, "forwards_restricted")


async def send_copy_blocked_notification(job_id: int, source_id: int, error: str) -> None:
    """
    The job cannot copy at all: the fast path was refused and downloading is off.

    Separate from the discovery notification on purpose. That one only fires on
    the transition to "protected", so a source already on record produces no
    alert at all — and a job would then fail message after message in silence,
    which is the exact outcome the switch was added to prevent.
    """
    from app.repositories import source_repo
    from app.ui.texts import esc

    job = job_repo.get_by_id(job_id)
    src = source_repo.get_source_by_id(source_id)
    job_name = esc(job.name) if job else f"#{job_id}"
    src_name = esc(src.display()) if src else f"#{source_id}"

    text = (
        f"⛔ <b>Copying was blocked</b>\n\n"
        f"📋 Job: <b>{job_name}</b>\n"
        f"📡 Source: {src_name}\n\n"
        f"The channel blocks forwarding, and sending by file reference was rejected too:\n"
        f"<code>{esc(error)}</code>\n\n"
        f"The messages are recorded as failed and the job moves on — it does not get stuck.\n"
        f"To copy them anyway: enable "
        f"<b>Copy protected channels</b> in Settings and run the job again."
    )

    await _notify(state_repo.get_setting("main_chat_id"), text, job_id, "copy_blocked")
