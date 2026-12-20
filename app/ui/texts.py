"""All English UI strings. Single source of truth for the management bot."""
from __future__ import annotations

from typing import TYPE_CHECKING

# Safe at runtime: app.models imports nothing from app, so there is no cycle.
from app.models import ALL_CONTENT_TYPES, DEFAULT_CONTENT_TYPES

if TYPE_CHECKING:
    from app.models import (
        Job, Source, Destination, Admin, BlockedWord, WorkerState, Userbot, ChannelAccessRow,
    )

# ── Status labels ──────────────────────────────────────────────────────────────

STATUS_LABELS: dict[str, str] = {
    "draft":         "📝 Draft",
    "pending":       "⏳ Pending",
    "running":       "▶️ Running",
    "paused":        "⏸ Paused",
    "completed":     "✅ Completed",
    "cancelled":     "🚫 Cancelled",
    "failed":        "❌ Failed",
    "waiting_retry": "🔄 Waiting to retry",
}

STATUS_ICONS: dict[str, str] = {
    "draft":         "📝",
    "pending":       "⏳",
    "running":       "▶️",
    "paused":        "⏸",
    "completed":     "✅",
    "cancelled":     "🚫",
    "failed":        "❌",
    "waiting_retry": "🔄",
}

def job_status_label(job: "Job") -> str:
    """
    Status label for a job.

    A continuous job has two phases, and they look very different to the user:
    it first copies history (a normal bulk run), then listens for new messages.
    """
    if getattr(job, "continuous", False):
        if not getattr(job, "backfill_done", False):
            if job.status == "running":
                return "▶️ Copying history"
            if job.status == "pending":
                return "⏳ Waiting to copy history"
        else:
            if job.status == "running":
                return "🟢 Listening in background"
            if job.status == "pending":
                return "🔄 Waiting to listen"
    return STATUS_LABELS.get(job.status, job.status)


def job_status_icon(job: "Job") -> str:
    if getattr(job, "continuous", False) and job.status in ("running", "pending"):
        if not getattr(job, "backfill_done", False):
            return "▶️" if job.status == "running" else "⏳"
        return "🟢" if job.status == "running" else "🔄"
    return STATUS_ICONS.get(job.status, "•")


SCAN_STATUS_ICONS: dict[str, str] = {
    "pending": "⏳",
    "running": "▶️",
    "done":    "✅",
    "failed":  "❌",
}

MODE_LABELS: dict[str, str] = {
    "all":        "📋 All messages",
    "date_range": "📅 Date range",
    "id_range":   "🔢 ID range",
    "single_id":  "1️⃣ Single message",
}

# Same labels without the emoji, for lines that already carry one of their own.
MODE_LABELS_PLAIN: dict[str, str] = {
    "all":        "All messages",
    "date_range": "Date range",
    "id_range":   "ID range",
    "single_id":  "Single message",
}

WORKER_STATUS_LABELS: dict[str, str] = {
    "idle":    "💤 Waiting",
    "running": "▶️ Running",
    "stopped": "⏹ Stopped",
    "error":   "❌ Error",
}

# ── Button labels ──────────────────────────────────────────────────────────────

BTN_MAIN_MENU       = "🏠 Main menu"
BTN_JOBS            = "📂 Jobs"
BTN_NEW_JOB         = "➕ New job"
BTN_SOURCES         = "📡 Sources"
BTN_DESTINATIONS    = "📤 Destinations"
BTN_BLOCKED_WORDS   = "🚫 Blocked words"
BTN_ADMINS          = "👥 Admins"
BTN_SETTINGS        = "⚙️ Settings"
BTN_BACK            = "⬅️ Back"
BTN_CANCEL          = "❌ Cancel"
BTN_CONFIRM         = "✅ Confirm"
BTN_DELETE          = "🗑 Delete"
BTN_REFRESH         = "🔄 Refresh"
BTN_ADD             = "➕ Add"
BTN_SUBMIT_JOB      = "▶️ Submit to run"
BTN_PAUSE_JOB       = "⏸ Pause job"
BTN_RESUME_JOB      = "▶️ Resume job"
BTN_EDIT_JOB        = "✏️ Edit job"
BTN_RESTART_JOB     = "▶️ Restart and resume"
BTN_SAVE_AND_RESTART = "▶️ Save and restart"
BTN_EDIT_CONTENT_TYPES = "📁 Content types"
BTN_EDIT_DESTS      = "🎯 Edit destinations"
BTN_RESET_EXCLUSIONS = "🔄 Reset access exclusions"
BTN_EDIT_ACCOUNTS   = "🤖 Running accounts"
BTN_CANCEL_JOB      = "⏹ Cancel job"
BTN_DELETE_JOB      = "🗑 Delete job"
BTN_YES_DELETE      = "✅ Yes, delete"
BTN_YES_CANCEL      = "✅ Yes, cancel"
BTN_YES_CLEAR       = "✅ Yes, delete all"
BTN_FILTER_TOGGLE_ON  = "🚫 Filter: yes"
BTN_FILTER_TOGGLE_OFF = "✅ Filter: no"
BTN_GROUP_TOGGLE_ON   = "✅ Send as group: yes"
BTN_GROUP_TOGGLE_OFF  = "❌ Send as group: no"
BTN_TEXT_TOGGLE_ON    = "✅ Copy text: yes"
BTN_TEXT_TOGGLE_OFF   = "❌ Copy text: no"
BTN_CONTINUOUS_ON     = "🔄 Continuous sync: yes"
BTN_CONTINUOUS_OFF    = "⏹ Continuous sync: no"
BTN_STOP_LISTENING    = "⏸ Stop listening"
BTN_START_LISTENING   = "🟢 Start listening"
BTN_WZD_ALL_ACCOUNTS  = "🤖 All accounts"
BTN_WZD_ACCOUNTS_DONE = "✔ Back to summary"
BTN_SAVE_DRAFT      = "💾 Save as draft"
BTN_TRANSFER_STATS  = "📊 Transfer statistics"
BTN_SCAN_DUPES      = "🔍 Scan duplicates"
BTN_VIEW_SCAN       = "📄 View scan report"
BTN_DELETE_DUPES    = "🗑 Delete duplicates"
BTN_RESCAN          = "🔄 Rescan"
BTN_RETRY_SCAN      = "🔄 Try again"

# ── Screen titles ──────────────────────────────────────────────────────────────

TITLE_MAIN_MENU       = "🏠 <b>MirrioX — Control panel</b>"
TITLE_JOBS            = "📂 <b>Jobs</b>"
TITLE_JOB_DETAIL      = "📋 <b>Job details</b>"
TITLE_NEW_JOB         = "➕ <b>New job</b>"
TITLE_EDIT_JOB        = "✏️ <b>Edit job</b>"
TITLE_SOURCES         = "📡 <b>Source channels</b>"
TITLE_SOURCE_DETAIL   = "📡 <b>Source details</b>"
TITLE_DESTINATIONS    = "📤 <b>Destination channels</b>"
TITLE_DEST_DETAIL     = "📤 <b>Destination details</b>"
TITLE_BLOCKED_WORDS   = "🚫 <b>Blocked words</b>"
TITLE_ADMINS          = "👥 <b>Admins</b>"
TITLE_SETTINGS        = "⚙️ <b>Settings</b>"
TITLE_CONFIRM_DELETE  = "⚠️ <b>Confirm deletion</b>"
TITLE_CONFIRM_CANCEL  = "⚠️ <b>Confirm cancellation</b>"
TITLE_CONFIRM_CLEAR   = "⚠️ <b>Confirm deleting all words</b>"
TITLE_ERROR           = "❌ <b>Error</b>"
TITLE_SCAN_REPORT          = "🔍 <b>Duplicates report</b>"
TITLE_SCAN_PICKER          = "🔍 <b>Duplicate scan</b>"
TITLE_SCAN_CHANNEL_MENU    = "🔍 <b>Channel menu</b>"
TITLE_CONFIRM_DELETE_DUPES = "⚠️ <b>Confirm deleting duplicates</b>"
BTN_SCAN_DUPES_MENU        = "🔍 Duplicate scan"

# ── Userbot accounts ───────────────────────────────────────────────────────────

BTN_USERBOTS          = "🤖 Userbot accounts"
BTN_ADD_USERBOT       = "➕ Add account"
BTN_ENABLE_USERBOT    = "✅ Enable"
BTN_DISABLE_USERBOT   = "⏸ Disable"
BTN_REMOVE_USERBOT    = "🗑 Remove account"
BTN_YES_REMOVE        = "✅ Yes, remove"

TITLE_USERBOTS        = "🤖 <b>Userbot accounts</b>"
TITLE_USERBOT_DETAIL  = "🤖 <b>Account details</b>"
TITLE_ADD_USERBOT     = "🤖 <b>Add userbot account</b>"

# ── Ad-hoc code execution + script library ─────────────────────────────────────
BTN_RUN_CODE          = "🖥 Run code / jobs"
BTN_RUN_QUICK         = "▶️ Quick run"
BTN_SCRIPTS           = "📚 Saved scripts"
BTN_RUN_HISTORY       = "🕘 Run history"
BTN_SAVE_SCRIPT       = "➕ New script"
BTN_EDIT_SCRIPT       = "✏️ Edit code"
BTN_DELETE_SCRIPT     = "🗑 Delete script"
BTN_YES_DELETE_SCRIPT = "✅ Yes, delete"

TITLE_RUN_MENU        = "🖥 <b>Run code / jobs</b>"
TITLE_SCRIPTS         = "📚 <b>Script library</b>"
TITLE_SCRIPT_DETAIL   = "📄 <b>Script</b>"

USERBOT_STATUS_LABELS: dict[str, str] = {
    "active":       "✅ Active",
    "inactive":     "⏸ Disabled",
    "unauthorized": "🔑 Not authorized",
    "error":        "❌ Error",
}

PROMPT_USERBOT_PHONE = (
    f"{TITLE_ADD_USERBOT}\n\n"
    "Step 1/3 — enter the phone number with country code:\n"
    "<i>For example: +972501234567</i>"
)

PROMPT_USERBOT_CODE = (
    f"{TITLE_ADD_USERBOT}\n\n"
    "Step 2/3 — a code was sent to the Telegram app of that number.\n"
    "Enter the code you received:\n\n"
    "<i>Tip: if Telegram blocks pasting the code, enter it with spaces (1 2 3 4 5) — they will be ignored.</i>"
)

PROMPT_USERBOT_2FA = (
    f"{TITLE_ADD_USERBOT}\n\n"
    "Step 3/3 — this account has two-step verification enabled.\n"
    "Enter the 2FA password:"
)


def userbot_list_text(userbots: list) -> str:
    if not userbots:
        return (
            f"{TITLE_USERBOTS}\n\n"
            "No userbot accounts.\n\n"
            "<i>Add an account so the system can copy messages. "
            "The more active accounts there are, the more jobs run in parallel.</i>"
        )
    active = sum(1 for u in userbots if u.status == "active")
    lines = [
        f"{TITLE_USERBOTS}\n",
        f"Total: <b>{len(userbots)}</b> | Active: <b>{active}</b>",
        f"\n<i>Jobs are distributed automatically among the {active} active accounts "
        f"({active} jobs in parallel).</i>\n" if active else "\n<i>No active account — jobs will not run.</i>\n",
        "Select an account to manage:",
    ]
    return "\n".join(lines)


def userbot_detail_text(ub) -> str:
    status = USERBOT_STATUS_LABELS.get(ub.status, ub.status)
    uname = f"@{esc(ub.username)}" if ub.username else "—"
    tid = str(ub.telegram_id) if ub.telegram_id else "—"
    default_line = "\n⭐ Default account (set in .env, cannot be removed)" if ub.is_default else ""
    err = f"\n\n⚠️ {esc(ub.error_message[:200])}" if ub.error_message else ""
    return (
        f"{TITLE_USERBOT_DETAIL}: <b>{esc(ub.display())}</b>\n\n"
        f"Phone: <code>{esc(ub.phone or '—')}</code>\n"
        f"Username: {uname}\n"
        f"ID: {tid}\n"
        f"Status: {status}\n"
        f"session: <code>{esc(ub.session_name)}</code>\n"
        f"Added: {_fmt_dt(ub.added_at)}\n"
        f"Last seen: {_fmt_dt(ub.last_seen)}"
        f"{default_line}"
        f"{err}"
    )


def confirm_remove_userbot_text(name: str) -> str:
    return (
        f"⚠️ <b>Confirm account removal</b>\n\n"
        f"Remove the account <b>{esc(name)}</b>?\n\n"
        "Jobs this account is running will return to the queue and be shared among other accounts.\n"
        "The session file will be deleted — to bring the account back you will need to sign in again."
    )


def userbot_added_text(name: str) -> str:
    return (
        f"✅ <b>Account added successfully</b>\n\n"
        f"🤖 {esc(name)}\n\n"
        "The account is active and will start receiving jobs within a few seconds."
    )


# ── Ad-hoc code execution + script library ─────────────────────────────────────

def run_menu_text(ub) -> str:
    return (
        f"{TITLE_RUN_MENU}\n\n"
        f"🤖 Account: <b>{esc(ub.display())}</b>\n\n"
        "Run Python code on this account. The output and files will come back to you in a separate message.\n\n"
        "<i>Available in code: </i><code>client</code><i>, </i><code>me</code><i>, "
        "</i><code>send(text)</code><i>, </i><code>send_file(file, caption=)</code><i>. "
        "You can use </i><code>await</code><i> and </i><code>import</code><i>.</i>"
    )


PROMPT_RUN_CODE = (
    f"{TITLE_RUN_MENU}\n\n"
    "Send the Python code to run (multiple lines are fine).\n\n"
    "<i>Example:</i>\n"
    "<pre>msgs = await client.get_messages('@channel', limit=50)\n"
    "await send(f'got {len(msgs)} messages')</pre>"
)

RUN_SENT_TEXT = (
    "✅ <b>The run was sent to the account</b>\n\n"
    "The code will run in a moment and the result will arrive in a separate message."
)

PROMPT_SCRIPT_NAME = (
    f"{TITLE_SCRIPTS}\n\n"
    "Step 1/2 — enter a unique name for the script:"
)

PROMPT_SCRIPT_CODE = (
    f"{TITLE_SCRIPTS}\n\n"
    "Step 2/2 — send the script's Python code:"
)


def scripts_list_text(scripts: list, ub=None) -> str:
    target = f"\n🤖 Run on: <b>{esc(ub.display())}</b>\n" if ub is not None else "\n"
    if not scripts:
        return (
            f"{TITLE_SCRIPTS}\n{target}\n"
            "No saved scripts yet.\n\n"
            "<i>Save a script to easily run it again on any account.</i>"
        )
    return (
        f"{TITLE_SCRIPTS}\n{target}\n"
        f"Total: <b>{len(scripts)}</b> scripts.\n"
        "Select a script:"
    )


def script_detail_text(script: dict) -> str:
    code = script.get("code") or ""
    return (
        f"{TITLE_SCRIPT_DETAIL}: <b>{esc(script.get('name', '?'))}</b>\n\n"
        f"<pre>{esc(code[:2000])}</pre>"
    )


def script_confirm_delete_text(name: str) -> str:
    return (
        f"⚠️ <b>Confirm script deletion</b>\n\n"
        f"Delete the script <b>{esc(name)}</b>?"
    )
BTN_START_SCAN             = "▶️ Start scan"
BTN_STOP_SCAN              = "⏹ Stop scan"
BTN_RESET_SCAN             = "🗑 Reset data"
BTN_CONFIRM_RESET          = "✅ Yes, reset"
BTN_DEL_SCAN               = "🗑 Delete scan"
BTN_CONFIRM_DEL_SCAN       = "✅ Yes, delete scan"

# ── Main menu ──────────────────────────────────────────────────────────────────

def main_menu_text(
    worker_status: str,
    active_job: "Job | None",
    active_scan: dict | None = None,
    active_delete_job: dict | None = None,
) -> str:
    ws_label = WORKER_STATUS_LABELS.get(worker_status, worker_status)
    if active_job:
        eta_sec = job_eta_seconds(active_job)
        eta_str = f" | ETA: {_format_eta(eta_sec)}" if eta_sec else ""

        job_line = (
            f"📋 Active job: <b>{esc(active_job.name)}</b> "
            f"[{job_status_label(active_job)}]\n"
            f"   Copied: {active_job.copied_count} | Skipped: {active_job.skipped_count}{eta_str}"
        )
    else:
        job_line = "No active job right now"

    scan_line = ""
    if active_scan:
        st = "▶️ Scanning" if active_scan.get("status") == "running" else "⏳ Waiting to scan"
        c = active_scan.get("messages_scanned", 0)
        t = active_scan.get("total_messages", 0)
        pct = f"({int(c/t*100)}%) " if t else ""
        
        eta_str = ""
        if t > 0:
            rem = max(0, t - c)
            if rem > 0 and active_scan.get("status") in ("running", "pending"):
                eta_sec = _estimate_scan_time(rem)
                eta_str = f"\n   ⏱ Estimated time: {_format_eta(eta_sec)}"

        title = active_scan.get("channel_title") or active_scan.get("channel_ref") or "?"
        scan_line = f"\n\n🔍 Duplicates: {st} <b>{pct}{c:,}</b> of <b>{t:,}</b> messages ({esc(title)}){eta_str}"

    delete_line = ""
    if active_delete_job:
        st = "▶️ Deleting" if active_delete_job.get("status") == "running" else "⏳ Waiting to delete"
        d = active_delete_job.get("deleted_count", 0)
        title = active_delete_job.get("channel_title") or active_delete_job.get("channel_ref") or "?"
        delete_line = f"\n\n🗑 Deletion: {st} <b>{d:,}</b> deleted ({esc(title)})"

    return (
        f"{TITLE_MAIN_MENU}\n\n"
        f"🖥 Worker: {ws_label}\n"
        f"{job_line}"
        f"{scan_line}"
        f"{delete_line}"
    )


# ── Job list ───────────────────────────────────────────────────────────────────

def jobs_list_text(jobs: list["Job"]) -> str:
    has_jobs = bool(jobs)
    if not has_jobs:
        return f"{TITLE_JOBS}\n\nNo jobs yet."
    return f"{TITLE_JOBS}\n\nSelect a job from the list:"


def scan_row_text(scan: dict) -> str:
    """One-line label for a scan in the unified job list."""
    icon = SCAN_STATUS_ICONS.get(scan.get("status", ""), "🔍")
    channel = scan.get("channel_title") or scan.get("channel_ref") or "?"
    return f"🔍 {channel[:38]} {icon}"


# ── Job detail ─────────────────────────────────────────────────────────────────

_DIVIDER = "────────────"


def job_detail_text(
    job: "Job",
    source: "Source | None",
    dests: "list[Destination | None]",
    queue_position: "int | None" = None,
) -> str:
    """
    Two blocks separated by a divider: what the job is doing right now on top,
    what it was configured to do below. Everything that is not always true —
    queue position, ETA, retry, error — is a line that simply isn't there when
    it doesn't apply, so the screen stays short in the common case.
    """
    src_str = source.display() if source else f"[#{job.source_id}]"
    dst_str = " • ".join(
        d.display() if d else f"[#{i}]"
        for i, d in zip(job.destination_id_list(), dests)
    )
    dst_label = "Destination" if len(dests) <= 1 else "Destinations (random)"

    ct_parts = [p.strip() for p in (job.content_types or DEFAULT_CONTENT_TYPES).split(",") if p.strip()]
    ct_map = {"image": "Images", "video": "Videos", "file": "Files", "text": "Text"}
    ct_str = " | ".join(ct_map[p] for p in ("image", "video", "file", "text") if p in ct_parts) or "—"

    scope = MODE_LABELS_PLAIN.get(job.mode, job.mode)
    if job.mode == "date_range":
        scope += f" {job.date_from}–{job.date_to}"
    elif job.mode == "id_range":
        scope += f" #{job.id_from}–#{job.id_to}"
    elif job.mode == "single_id":
        scope += f" #{job.single_message_id}"

    # ── Live block ──
    live = [
        f"📊 {job.copied_count:,} copied | {job.skipped_count:,} skipped | "
        f"{job.failed_count:,} failed"
    ]
    live += _render_runners(job)

    if queue_position:
        live.append(f"⏳ Queue position: #{queue_position}")

    eta_sec = job_eta_seconds(job, include_paused=True)
    if eta_sec:
        prefix = "When resumed, remaining:" if job.status == "paused" else "Remaining:"
        live.append(f"⏱️ {prefix} {_format_eta(eta_sec)}")

    if job.continuous:
        live.append(
            "🟢 Listening for new messages"
            if job.backfill_done
            else "🔜 Next: continuous sync"
        )

    if job.status == "waiting_retry":
        retry = f"🔁 Retry {job.retry_count}/{job.max_retries}"
        if job.next_retry_at:
            retry += f" · at {_fmt_dt(job.next_retry_at)}"
        live.append(retry)

    # ── Config block ──
    cfg = [
        f"📁 Source: {esc(src_str)}",
        f"🎯 {dst_label}: {esc(dst_str)}",
        f"📦 Content: {scope} | {ct_str}",
        f"🔎 Word filter: {'on' if job.use_blocked_words else 'off'}",
    ]
    allowed = _job_allowed_accounts(job)
    if allowed:
        cfg.append(f"🔒 Restricted to accounts: {allowed}")
    if job.last_processed_id:
        cfg.append(f"🔖 Resume point: #{job.last_processed_id}")
    # Durable per-pair watermark: shown for single-destination jobs so it is clear,
    # even after the queue was cleared, how far this channel pair is already synced.
    dest_list = job.destination_id_list()
    if len(dest_list) == 1:
        from app.repositories import channel_sync_repo

        state = channel_sync_repo.get(job.source_id, dest_list[0])
        if state and state.get("last_synced_id"):
            synced_line = f"🛰️ Synced up to #{state['last_synced_id']}"
            if state.get("last_synced_at"):
                synced_line += f" · {_fmt_dt(state['last_synced_at'])}"
            cfg.append(synced_line)
    cfg.append(f"🕒 Started: {_fmt_dt(job.started_at)}")
    cfg.append(f"🔄 Last update: {_fmt_dt(job.last_updated_at)}")
    if job.completed_at:
        cfg.append(f"🏁 Finished: {_fmt_dt(job.completed_at)}")

    # ── Footer ──
    footer = []
    if job.error_message:
        # One dated line only — the full history lives behind the errors button.
        from app.repositories import job_error_repo

        latest = job_error_repo.page(job.id, limit=1)
        when = f" · {_fmt_dt(latest[0]['created_at'])}" if latest else ""
        footer.append(f"⚠️ {esc(job.error_message[:120])}{when}")
    if job.report_url:
        footer.append(f"📋 <a href=\"{job.report_url}\">Errors / skips report</a>")

    blocks = [
        f"{job_status_label(job)}\n<b>{esc(_job_title(job))}</b>",
        "\n".join(live),
        _DIVIDER + "\n" + "\n".join(cfg),
    ]
    if footer:
        blocks.append("\n".join(footer))
    return "\n\n".join(blocks)


def _job_title(job: "Job") -> str:
    """Job names are auto-generated as 'source > destination'; show it as an arrow."""
    return job.name.replace(" > ", " → ")


# ── Job errors ─────────────────────────────────────────────────────────────────

JOB_ERRORS_PAGE_SIZE = 10


def job_errors_text(
    job: "Job",
    entries: list[dict],
    page: int = 0,
    total: int = 0,
) -> str:
    """The dedicated errors screen: one dated entry per error, newest first."""
    header = f"⚠️ <b>Errors</b>\n{esc(_job_title(job))}"

    if not entries:
        return f"{header}\n\nNo errors recorded for this job. 🎉"

    from app.repositories import userbot_repo

    lines = []
    for e in entries:
        who = ""
        if e.get("userbot_id"):
            ub = userbot_repo.get_by_id(e["userbot_id"])
            if ub:
                who = f" · {esc(ub.display())}"
        lines.append(
            f"🕐 {_fmt_dt(e['created_at'])}{who}\n"
            f"<code>{esc(str(e['error'])[:200])}</code>"
        )

    first = page * JOB_ERRORS_PAGE_SIZE + 1
    last = first + len(entries) - 1
    counter = f"Showing {first}–{last} of {total:,}"

    return f"{header}\n<i>{counter}</i>\n\n" + "\n\n".join(lines)


# ── Job creation wizard ────────────────────────────────────────────────────────

def _job_allowed_accounts(job: "Job") -> str:
    """Names of the accounts a job is restricted to, or '' when it runs on all."""
    allowed = job.allowed_ids()
    if not allowed:
        return ""
    from app.repositories import userbot_repo

    names = [
        esc(ub.display())
        for ub in (userbot_repo.get_by_id(i) for i in sorted(allowed))
        if ub
    ]
    return ", ".join(names)


def _render_runners(job: "Job") -> list[str]:
    """
    Chunk progress and which account(s) are on this job, as 0-2 lines.

    A sharded job has no single owner: the leader in assigned_userbot_id is just
    the account that claimed it out of the queue, while any number of others may
    be working chunks of it right now. Reading the accounts off the chunks is the
    only way to show who is actually copying.
    """
    from app.repositories import job_chunk_repo, userbot_repo

    done, total = job_chunk_repo.progress(job.id)
    if total == 0:
        if not job.assigned_userbot_id:
            return []
        ub = userbot_repo.get_by_id(job.assigned_userbot_id)
        return [f"👥 {esc(ub.display())}"] if ub else []

    working_ids = set(job_chunk_repo.active_userbot_ids(job.id))
    if job.assigned_userbot_id:
        working_ids.add(job.assigned_userbot_id)
    names = [
        esc(ub.display())
        for ub in (userbot_repo.get_by_id(i) for i in sorted(working_ids))
        if ub
    ]

    lines = [f"🧩 {done:,}/{total:,} chunks"]
    # Three account names on one line is most of the screen, and the names add
    # nothing while they all work the same job — the count is the useful part.
    if len(names) > 2:
        lines.append(f"👥 {len(names)} accounts working in parallel")
    elif names:
        lines.append(f"👥 {', '.join(names)}")
    return lines


def wizard_header(step: int, total: int, partial: dict) -> str:
    lines = [f"<b>Step {step}/{total}</b>"]
    if partial.get("name"):
        lines.append(f"Name: {esc(partial['name'])}")
    names = partial.get("source_names", [])
    if names:
        if len(names) == 1:
            lines.append(f"Source: {esc(names[0])}")
        else:
            lines.append(f"Sources: {len(names)} selected")
    if partial.get("dest_name"):
        lines.append(f"Destination: {esc(partial['dest_name'])}")
    if partial.get("mode"):
        lines.append(f"Mode: {MODE_LABELS.get(partial['mode'], partial['mode'])}")
    return "\n".join(lines)


WIZARD_SELECT_CONTENT_TYPES = "Select which content types to copy:"
WIZARD_ENTER_NAME = "Enter a name for the job:"
WIZARD_SELECT_SOURCE = "Select source channels (you can pick several) — press ✔ Done when finished:"
WIZARD_SELECT_DEST = "Select a destination channel:"
WIZARD_SELECT_MODE = "Select a copy mode:"
WIZARD_ENTER_DATE_FROM = "Enter the start date (DD/MM/YYYY or DD/MM/YYYY HH:MM):"
WIZARD_ENTER_DATE_TO = "Enter the end date (DD/MM/YYYY or DD/MM/YYYY HH:MM):"
WIZARD_ENTER_ID_FROM = "Enter the first message ID (number):"
WIZARD_ENTER_ID_TO = "Enter the last message ID (number):"
WIZARD_ENTER_SINGLE_ID = "Enter the message ID:"
WIZARD_FILTER_AND_CONFIRM = "Review the details and confirm:"
WIZARD_SELECT_ACCOUNTS = (
    "Select which accounts will run the job:\n"
    "<i>Mark ✅ the allowed accounts. If all are marked, the job runs on all "
    "active accounts (default). Selecting one account pins the job to it only.</i>"
)

NO_SOURCES_YET = "No sources defined yet. Add a source first."
NO_DESTINATIONS_YET = "No destinations defined yet. Add a destination first."


def _wizard_allowed_names(partial: dict) -> "list[str] | None":
    """
    Names of the accounts allowed to run the job, or None when unrestricted.

    'Unrestricted' covers both the untouched default and the case where every
    active account is still selected — either way the job runs on all of them.
    """
    from app.repositories import userbot_repo

    active = userbot_repo.get_active()
    active_ids = {u.id for u in active}
    selected = partial.get("allowed_ubs")
    if not selected or set(selected) >= active_ids:
        return None
    return [u.display() for u in active if u.id in selected]


def wizard_accounts_label(partial: dict) -> str:
    """Short label for the summary-screen accounts button."""
    names = _wizard_allowed_names(partial)
    if names is None:
        return "🤖 Accounts: all accounts"
    return f"🤖 Accounts: {len(names)} selected"


def wizard_summary_text(partial: dict, word_count: int) -> str:
    mode = partial.get("mode", "")
    mode_label = MODE_LABELS.get(mode, mode)
    filter_status = f"Yes ({word_count} words)" if partial.get("use_blocked_words", True) else "No"
    group_status = "Yes" if partial.get("group_media", True) else "No"
    text_status = "Yes" if partial.get("copy_text", True) else "No"
    continuous = partial.get("continuous", False)

    ct_set = partial.get("content_types", set(ALL_CONTENT_TYPES))
    ct_labels = []
    if "image" in ct_set:
        ct_labels.append("🖼 Images")
    if "video" in ct_set:
        ct_labels.append("🎬 Videos")
    if "file" in ct_set:
        ct_labels.append("📎 Files")
    if "text" in ct_set:
        ct_labels.append("💬 Text")
    content_types_str = ", ".join(ct_labels) if ct_labels else "—"

    params = ""
    if mode == "date_range":
        params = f"\nDate range: {partial.get('date_from','?')} – {partial.get('date_to','?')}"
    elif mode == "id_range":
        params = f"\nID range: #{partial.get('id_from','?')} – #{partial.get('id_to','?')}"
    elif mode == "single_id":
        params = f"\nMessage ID: #{partial.get('single_id','?')}"

    src_names = partial.get("source_names", [])
    if len(src_names) == 1:
        src_str = esc(src_names[0])
    elif len(src_names) > 1:
        src_str = f"{len(src_names)} sources: " + ", ".join(esc(n) for n in src_names)
    else:
        src_str = "?"

    allowed_names = _wizard_allowed_names(partial)
    accounts_str = "All accounts" if allowed_names is None else ", ".join(esc(n) for n in allowed_names)

    mode_line = f"🔧 Mode: {mode_label}{params}\n"
    if continuous:
        mode_line += (
            "🔄 Continuous sync: <b>Yes</b>\n"
            "<i>Step 1: copies the history according to the mode selected above.\n"
            "Step 2: keeps listening and copies each new message as it arrives.\n"
            "Runs in the background at low priority and does not finish until you stop it.</i>\n"
        )

    return (
        f"{TITLE_NEW_JOB}\n\n"
        f"📝 Name: <b>{esc(partial.get('name','?'))}</b>\n"
        f"📡 Source: {src_str}\n"
        f"📤 Destination: {esc(partial.get('dest_name','?'))}\n"
        f"{mode_line}"
        f"📁 Content types: {content_types_str}\n"
        f"🚫 Word filter: {filter_status}\n"
        f"📦 Send as group: {group_status}\n"
        f"📝 Copy text: {text_status}\n"
        f"🤖 Running accounts: {accounts_str}\n\n"
        f"Confirm to save as a draft."
    )


def _content_types_display(content_types: str) -> str:
    """Human-readable, ordered list of content-type labels for a job."""
    parts = [p.strip() for p in (content_types or DEFAULT_CONTENT_TYPES).split(",") if p.strip()]
    ct_map = {"image": "🖼 Images", "video": "🎬 Videos", "file": "📎 Files", "text": "💬 Text"}
    labels = [ct_map[p] for p in ("image", "video", "file", "text") if p in parts]
    return ", ".join(labels) or "—"


def job_edit_text(job: "Job", word_count: int, accounts_str: str) -> str:
    """Editable-settings summary for a draft/paused job. Source/dest/range are fixed."""
    filter_status = f"Yes ({word_count} words)" if job.use_blocked_words else "No"
    group_status = "Yes" if job.group_media else "No"
    text_status = "Yes" if job.copy_text else "No"
    continuous_status = "Yes" if job.continuous else "No"
    status_label = job_status_label(job)
    checkpoint = f"#{job.last_processed_id}" if job.last_processed_id else "—"

    return (
        f"{TITLE_EDIT_JOB}\n\n"
        f"📋 <b>{esc(job.name)}</b> — {status_label}\n"
        f"Saved resume point: {checkpoint}\n\n"
        f"<b>Editable settings:</b>\n"
        f"🤖 Running accounts: {accounts_str}\n"
        f"📁 Content types: {_content_types_display(job.content_types)}\n"
        f"🚫 Word filter: {filter_status}\n"
        f"📦 Send as group: {group_status}\n"
        f"📝 Copy text: {text_status}\n"
        f"🔄 Continuous sync: {continuous_status}\n\n"
        f"<i>Source/mode/range cannot be changed — this preserves the resume point "
        f"and history. After editing, press 'Resume job' to continue from where it stopped.</i>"
    )


def job_edit_accounts_text(job: "Job") -> str:
    """The account allow-list picker, in the edit context."""
    return (
        f"{TITLE_EDIT_JOB}\n\n"
        f"📋 <b>{esc(job.name)}</b>\n\n"
        f"{WIZARD_SELECT_ACCOUNTS}"
    )


def job_edit_destinations_text(job: "Job") -> str:
    """The destination picker, in the edit context."""
    return (
        f"{TITLE_EDIT_JOB}\n\n"
        f"📋 <b>{esc(job.name)}</b>\n\n"
        "Select the destination channels for the job:\n"
        "<i>When several destinations are selected, each message is sent to one of them at random "
        "(an album is sent whole to the same destination). Duplicate blocking is enforced across all destinations together.</i>"
    )


def job_edit_content_types_text(job: "Job") -> str:
    return (
        f"{TITLE_EDIT_JOB}\n\n"
        f"📋 <b>{esc(job.name)}</b>\n\n"
        f"{WIZARD_SELECT_CONTENT_TYPES}"
    )


def job_allowed_accounts_str(job: "Job") -> str:
    """'All accounts' or the comma-joined names of the job's allow-list."""
    allowed = job.allowed_ids()
    if not allowed:
        return "All accounts"
    from app.repositories import userbot_repo

    names = [
        esc(ub.display())
        for ub in (userbot_repo.get_by_id(i) for i in sorted(allowed))
        if ub
    ]
    return ", ".join(names) if names else "All accounts"


DAILY_LIMIT = 20_000


def moon_progress_bar(percent: float, total_cells: int = 10) -> str:
    """Moon-phase progress bar. Fills right→left (RTL): 🌑 empty, 🌒🌓🌔 partial, 🌕 full."""
    progress = max(0.0, min(100.0, percent)) / 100
    filled = progress * total_cells
    full_count = int(filled)
    remainder = filled - full_count

    if full_count < total_cells and remainder > 0:
        if remainder >= 0.67:
            partial = "🌔"
        elif remainder >= 0.34:
            partial = "🌓"
        else:
            partial = "🌒"
        empty_count = total_cells - full_count - 1
    else:
        partial = ""
        empty_count = total_cells - full_count

    return "🌑" * empty_count + partial + "🌕" * full_count


def transfer_stats_text(stats: dict, userbots: list["Userbot"]) -> str:
    today_total = stats["since_midnight"]
    
    active_userbots = [u for u in userbots if u.status == "active"]
    shared_limit = len(active_userbots) * DAILY_LIMIT if active_userbots else DAILY_LIMIT
    
    pct_total = min(today_total / shared_limit * 100, 100) if shared_limit else 0
    bar_total = moon_progress_bar(pct_total)
    remaining_total = max(shared_limit - today_total, 0)
    limit_line_total = (
        f"\n{bar_total} {pct_total:.1f}%\n"
        f"Used: <b>{today_total:,}</b> / {shared_limit:,}  |  Remaining: <b>{remaining_total:,}</b>"
    )
    
    first_at = _fmt_dt(stats.get("first_at"))
    since_str = f" <i>(since {first_at.split(' ')[0]})</i>" if first_at != "—" else ""

    text = (
        "📊 <b>Transfer statistics (total)</b>\n\n"
        f"🕐 Last hour: <b>{stats['last_hour']:,}</b> messages\n"
        f"📅 Today (since midnight): <b>{stats['since_midnight']:,}</b> messages\n"
        f"📆 Last 24 hours: <b>{stats['last_24h']:,}</b> messages\n"
        f"🏆 Since the start: <b>{stats.get('all_time', 0):,}</b> messages{since_str}\n"
        f"\n<b>Total quota: {shared_limit:,} messages</b>"
        f" <i>({DAILY_LIMIT:,} per account × {len(active_userbots) or 1})</i>\n"
        f"{limit_line_total}\n"
    )

    if userbots:
        text += "\n👥 <b>Breakdown by account:</b>\n"
        for ub in userbots:
            ub_stats = stats.get("userbots", {}).get(
                ub.id, {"last_hour": 0, "since_midnight": 0, "last_24h": 0, "all_time": 0}
            )
            ub_today = ub_stats["since_midnight"]
            ub_all_time = ub_stats.get("all_time", 0)

            if ub.status != "active":
                status_str = f" ({STATUS_LABELS.get(ub.status, ub.status)})"
                text += (
                    f"\n🔸 <b>{ub.display()}</b>{status_str}\n"
                    f"   Transferred today: <b>{ub_today:,}</b> messages\n"
                    f"   Total since the start: <b>{ub_all_time:,}</b>\n"
                )
            else:
                pct = min(ub_today / DAILY_LIMIT * 100, 100)
                bar = moon_progress_bar(pct)
                text += (
                    f"\n🔹 <b>{ub.display()}</b>\n"
                    f"   Today: <b>{ub_today:,}</b> / {DAILY_LIMIT:,}  |  Remaining: <b>{max(DAILY_LIMIT - ub_today, 0):,}</b>\n"
                    f"   {bar}\n"
                    f"   Total since the start: <b>{ub_all_time:,}</b>\n"
                )
            
    return text


# ── Sources / destinations ─────────────────────────────────────────────────────

def source_list_text(sources: list["Source"]) -> str:
    if not sources:
        return f"{TITLE_SOURCES}\n\nNo sources defined yet."
    return f"{TITLE_SOURCES}\n\nSelect a source from the list:"


def source_detail_text(source: "Source", access: list["ChannelAccessRow"] | None = None) -> str:
    title = source.title or "—"
    rid = str(source.resolved_id) if source.resolved_id else "⏳ Pending verification"
    return (
        f"{TITLE_SOURCE_DETAIL}: <b>{esc(source.name)}</b>\n\n"
        f"Reference: <code>{esc(source.channel_ref)}</code>\n"
        f"Title: {esc(title)}\n"
        f"ID: {rid}\n"
        f"Access: {_access_summary(source, access or [])}\n"
        + _channel_access_lines(access or [])
        + _channel_extra_lines(source) +
        f"Added: {_fmt_dt(source.created_at)}"
    )


def scan_picker_text(dests: list) -> str:
    if not dests:
        return (
            f"{TITLE_SCAN_PICKER}\n\n"
            "No destination channels defined. Press <b>Enter manually</b> to enter a channel address."
        )
    return (
        f"{TITLE_SCAN_PICKER}\n\n"
        "Select a destination channel to scan, or press <b>Enter manually</b> to enter another channel address:\n"
        "<i>(A scan finds duplicate media files in the channel)</i>"
    )


def scan_report_text(scan: dict, channel_name: str) -> str:
    status = scan.get("status", "")
    scanned = scan.get("messages_scanned", 0)
    total = scan.get("total_messages", 0)
    groups = scan.get("duplicate_groups", 0)
    wasted = scan.get("wasted_count", 0)
    report_url = scan.get("report_url")
    error = scan.get("error_msg")

    header = f"{TITLE_SCAN_REPORT} — <b>{esc(channel_name)}</b>\n\n"

    if status == "pending":
        return header + "⏳ Waiting in the queue (the worker will start soon)..."

    if status == "running":
        pct = int(scanned / total * 100) if total else 0
        bar = "█" * (pct // 10) + "░" * (10 - pct // 10)
        
        eta_str = ""
        if total > 0:
            rem = max(0, total - scanned)
            if rem > 0:
                eta_sec = _estimate_scan_time(rem)
                eta_str = f"⏱ Estimated time left (optimal): {_format_eta(eta_sec)}\n\n"

        return (
            header
            + f"▶️ Scanning...\n"
            + f"[{bar}] {pct}%\n"
            + f"{scanned:,} / {total:,} messages\n\n"
            + eta_str
            + "Press 🔄 to refresh"
        )

    if status == "failed":
        reason = esc(error or "Unknown error")
        return header + f"❌ The scan failed / was stopped\n\n{reason}\n\nPress ▶️ to start again"

    # done
    if groups == 0:
        return (
            header
            + f"✅ The scan is complete\n\n"
            + f"📊 Scanned: <b>{scanned:,}</b> messages\n"
            + "🎉 No duplicates found!"
        )

    lines = [
        header,
        "✅ The scan is complete\n",
        f"📊 Scanned: <b>{scanned:,}</b> messages",
        f"🔁 Duplicate groups: <b>{groups:,}</b>",
        f"🗑 Can be deleted: <b>{wasted:,}</b> messages",
    ]
    if report_url:
        lines.append(f"\n📄 <a href=\"{report_url}\">Detailed report with links</a>")
    return "\n".join(lines)


def confirm_delete_dupes_text(wasted: int) -> str:
    return (
        f"{TITLE_CONFIRM_DELETE_DUPES}\n\n"
        f"This will delete <b>{wasted:,}</b> duplicate messages from the channel.\n"
        "The oldest message in each group will be kept.\n\n"
        "⚠️ This action cannot be undone!"
    )


def scan_channel_menu_text(channel_title: str) -> str:
    return f"{TITLE_SCAN_CHANNEL_MENU} — <b>{esc(channel_title)}</b>\n\nWhat would you like to do?"


def confirm_del_scan_text() -> str:
    return "⚠️ Do you want to delete this scan?\n\nThis will delete all the data of this specific scan."



def dest_list_text(dests: list["Destination"]) -> str:
    if not dests:
        return f"{TITLE_DESTINATIONS}\n\nNo destinations defined yet."
    return f"{TITLE_DESTINATIONS}\n\nSelect a destination from the list:"


def dest_detail_text(dest: "Destination", access: list["ChannelAccessRow"] | None = None) -> str:
    title = dest.title or "—"
    rid = str(dest.resolved_id) if dest.resolved_id else "⏳ Pending verification"
    return (
        f"{TITLE_DEST_DETAIL}: <b>{esc(dest.name)}</b>\n\n"
        f"Reference: <code>{esc(dest.channel_ref)}</code>\n"
        f"Title: {esc(title)}\n"
        f"ID: {rid}\n"
        f"Access: {_access_summary(dest, access or [])}\n"
        + _channel_access_lines(access or [])
        + _channel_extra_lines(dest) +
        f"Added: {_fmt_dt(dest.created_at)}"
    )


def _access_summary(ch, access: list["ChannelAccessRow"]) -> str:
    """One-line verdict for the channel, across every active userbot account."""
    if not access:
        return "⏳ No active userbot accounts"
    granted = sum(1 for r in access if r.has_access)
    pending = sum(1 for r in access if r.has_access is None)
    if granted:
        return f"✅ Accessible to {granted} of {len(access)} accounts"
    if pending:
        return "⏳ Pending check"
    return "❌ " + esc(ch.validation_error or "No account can access the channel")


def _channel_access_lines(access: list["ChannelAccessRow"]) -> str:
    """Per-account access report. Returns a string ending with \n, or '' when empty."""
    if not access:
        return ""
    lines = ["\n🤖 <b>Access by account:</b>"]
    for row in access:
        if row.has_access is None:
            lines.append(f"⏳ {esc(row.userbot_label)} — pending check")
        elif row.has_access:
            lines.append(f"✅ {esc(row.userbot_label)}")
        else:
            reason = esc((row.error or "No access")[:80])
            lines.append(f"❌ {esc(row.userbot_label)} — {reason}")
    return "\n".join(lines) + "\n"


def _channel_extra_lines(ch) -> str:
    """Build extra-info lines for a Source or Destination. Returns a string ending with \n."""
    lines = ""
    if ch.channel_type:
        lines += f"Type: {esc(ch.channel_type)}"
        if ch.verified:
            lines += " ✅ Verified"
        lines += "\n"
    if ch.forwards_restricted:
        lines += "🔒 The channel blocks forwarding (protected content)\n"
    if ch.username:
        lines += f"@: @{esc(ch.username)}\n"
    if ch.participants_count is not None:
        lines += f"👥 Subscribers: {ch.participants_count:,}\n"
    if ch.about:
        about_short = ch.about[:120] + ("…" if len(ch.about) > 120 else "")
        lines += f"📝 Description: {esc(about_short)}\n"
    if ch.total_messages is not None or ch.photos_count is not None:
        stats = []
        if ch.total_messages is not None:
            stats.append(f"📨 {ch.total_messages:,} messages")
        if ch.photos_count is not None:
            stats.append(f"🖼 {ch.photos_count:,} photos")
        if ch.videos_count is not None:
            stats.append(f"🎬 {ch.videos_count:,} videos")
        if ch.docs_count is not None:
            stats.append(f"📁 {ch.docs_count:,} files")
        lines += " | ".join(stats) + "\n"
    if lines:
        lines = "\n" + lines + "\n"
    return lines


PROMPT_SOURCE_NAME = f"{TITLE_SOURCES}\n\nStep 1 — enter a nickname for the source:"
PROMPT_SOURCE_REF  = f"{TITLE_SOURCES}\n\nStep 2 — enter @username, a numeric ID, or a t.me/ link:"
PROMPT_DEST_NAME   = f"{TITLE_DESTINATIONS}\n\nStep 1 — enter a nickname for the destination:"
PROMPT_DEST_REF    = f"{TITLE_DESTINATIONS}\n\nStep 2 — enter @username, a numeric ID, or a t.me/ link:"
CONFIRM_DELETE_SOURCE = "Delete the source? This action cannot be undone."
CONFIRM_DELETE_DEST   = "Delete the destination? This action cannot be undone."


# ── Blocked words ──────────────────────────────────────────────────────────────

def blocked_words_text(words: list["BlockedWord"]) -> str:
    if not words:
        return f"{TITLE_BLOCKED_WORDS}\n\nNo blocked words."
    lines = [f"{TITLE_BLOCKED_WORDS}\n", f"Total: {len(words)} words\n"]
    for w in words:
        lines.append(f"• {esc(w.word)}")
    return "\n".join(lines)


PROMPT_BLOCKED_WORD = f"{TITLE_BLOCKED_WORDS}\n\nEnter a word to block:"
CONFIRM_CLEAR_WORDS = "Delete all blocked words? This action cannot be undone."


# ── Admins ─────────────────────────────────────────────────────────────────────

def admin_list_text(admins: list["Admin"], bootstrap_ids: list[int]) -> str:
    lines = [f"{TITLE_ADMINS}\n"]
    if not admins and not bootstrap_ids:
        lines.append("No admins defined.")
    else:
        for tid in bootstrap_ids:
            lines.append(f"• <code>{tid}</code> — defined in config (cannot be removed)")
        for a in admins:
            if a.telegram_id not in bootstrap_ids:
                uname = f"@{a.username}" if a.username else ""
                lines.append(f"• {uname} <code>{a.telegram_id}</code>")
    lines.append("\n⚠️ Bootstrap admins are defined in .env and cannot be removed through the interface.")
    return "\n".join(lines)


PROMPT_ADMIN_ID = f"{TITLE_ADMINS}\n\nEnter the Telegram ID of the new admin (number):"
CONFIRM_REMOVE_ADMIN = "Remove this admin?"


# ── Settings ───────────────────────────────────────────────────────────────────

SETTINGS_LABELS: dict[str, str] = {
    "min_delay_ms":         "Minimum delay (ms)",
    "max_delay_ms":         "Maximum delay (ms)",
    # The old 'flood_wait_buffer_s' key was shown here but never read by any
    # code — editing it changed nothing. These are the keys the worker uses.
    "flood_buffer_min_s":   "FloodWait minimum buffer (seconds)",
    "flood_buffer_max_s":   "FloodWait maximum buffer (seconds)",
    "flood_inline_max_s":   "Absorb FloodWait in place up to (seconds)",
    "dest_min_delay_ms":    "Minimum delay per destination channel (ms)",
    "channel_check_delay_ms": "Delay between channel access checks (ms)",
    "max_download_mb":      "Per-file download cap (MB)",
    "parallel_connections": "Parallel connections per file transfer (1=off)",
    "max_retries":          "Maximum retries",
    "heartbeat_interval_s": "Worker heartbeat interval (seconds)",
}

TOGGLE_SETTINGS: dict[str, str] = {
    "group_media":     "Group photos/videos into an album (up to 10)",
    "skip_duplicates": "Skip duplicates (do not send content already sent to the destination)",
    "allow_download_upload": "Copy protected channels (transfer the whole file)",
}

EDITABLE_SETTINGS = list(SETTINGS_LABELS.keys())

# Toggles that default to OFF when the setting row is missing.
# Everything else defaults to ON, preserving the original behaviour.
TOGGLE_DEFAULT_OFF: frozenset[str] = frozenset({"skip_duplicates"})


def toggle_is_on(settings: dict[str, str], key: str) -> bool:
    default = "0" if key in TOGGLE_DEFAULT_OFF else "1"
    return settings.get(key, default) == "1"


def settings_text(settings: dict[str, str]) -> str:
    lines = [f"{TITLE_SETTINGS}\n"]
    for key, label in SETTINGS_LABELS.items():
        val = settings.get(key, "—")
        lines.append(f"• {label}: <b>{esc(val)}</b>")
    for key, label in TOGGLE_SETTINGS.items():
        status = "✅ On" if toggle_is_on(settings, key) else "❌ Off"
        lines.append(f"• {label}: <b>{status}</b>")
    return "\n".join(lines)


def prompt_setting(key: str) -> str:
    label = SETTINGS_LABELS.get(key, key)
    return f"{TITLE_SETTINGS}\n\nEnter a new value for <b>{label}</b>:"


# ── Hyper backup ───────────────────────────────────────────────────────────────

BTN_HYPER = "⚡ Hyper mode"

TITLE_HYPER = "⚡ <b>Hyper mode — automatic backup</b>"

# Media types a hyper filter can target, in display order.
HYPER_TYPES = ("video", "image", "file", "audio")
HYPER_TYPE_LABELS: dict[str, str] = {
    "video": "🎬 Videos",
    "image": "🖼 Images",
    "file":  "📎 Files",
    "audio": "🎵 Audio",
}
# Only video/audio carry a duration; a size bound applies to every type.
HYPER_TYPES_WITH_DURATION = frozenset({"video", "audio"})

# Short codes used in callback data ↔ DB column names.
HYPER_FIELD_COLUMNS: dict[str, str] = {
    "minsize": "min_size",
    "maxsize": "max_size",
    "mindur":  "min_duration",
    "maxdur":  "max_duration",
}
HYPER_FIELD_LABELS: dict[str, str] = {
    "minsize": "Minimum size",
    "maxsize": "Maximum size",
    "mindur":  "Minimum duration",
    "maxdur":  "Maximum duration",
}


def fmt_size(num_bytes: "int | None") -> str:
    if not num_bytes:
        return "—"
    mb = num_bytes / (1024 * 1024)
    if mb >= 1024:
        return f"{mb / 1024:.1f}GB"
    return f"{mb:.0f}MB" if mb >= 10 else f"{mb:.1f}MB"


def fmt_duration(seconds: "int | None") -> str:
    if not seconds:
        return "—"
    minutes = seconds / 60
    if minutes >= 1:
        return f"{minutes:.0f} min"
    return f"{seconds} sec"


def _rule_summary(media_type: str, rule: "dict | None") -> str:
    """One-line summary of a type's filter: 'All' / 'Off' / the active bounds."""
    if rule is None:
        return "All"
    if not rule.get("enabled", True):
        return "Off"
    parts: list[str] = []
    if rule.get("min_size") is not None:
        parts.append(f"≥{fmt_size(rule['min_size'])}")
    if rule.get("max_size") is not None:
        parts.append(f"≤{fmt_size(rule['max_size'])}")
    if media_type in HYPER_TYPES_WITH_DURATION:
        if rule.get("min_duration") is not None:
            parts.append(f"≥{fmt_duration(rule['min_duration'])}")
        if rule.get("max_duration") is not None:
            parts.append(f"≤{fmt_duration(rule['max_duration'])}")
    if not parts:
        return "All"
    joiner = " AND " if (rule.get("combine") or "and") == "and" else " OR "
    return joiner.join(parts)


def hyper_type_button(media_type: str, rule: "dict | None") -> str:
    return f"{HYPER_TYPE_LABELS.get(media_type, media_type)}: {_rule_summary(media_type, rule)}"


def hyper_account_list_text(userbots: list, statuses: dict) -> str:
    if not userbots:
        return (
            f"{TITLE_HYPER}\n\n"
            "No userbot accounts. Add an account first on the accounts screen, "
            "then you can enable Hyper backup for it."
        )
    active = sum(1 for s in statuses.values() if s)
    return (
        f"{TITLE_HYPER}\n\n"
        f"Active on <b>{active}</b> of <b>{len(userbots)}</b> accounts\n\n"
        "<i>Hyper automatically backs up every file/media an account uploads (in any chat) to a backup channel — "
        "with smart filtering, no duplicates, and subject to the daily quota.</i>\n\n"
        "🟢 = active | 🔴 = off\n"
        "Select an account to configure and manage:"
    )


def hyper_menu_text(ub, cfg: "dict | None", dsts: "list | None", queued: int = 0) -> str:
    enabled = bool(cfg and cfg["enabled"])
    status = "🟢 Active" if enabled else "🔴 Off"
    dsts = dsts or []
    if not dsts:
        dst_line = "<i>Not selected</i>"
        dst_label = "Backup channel"
    elif len(dsts) == 1:
        dst_line = esc(dsts[0].display())
        dst_label = "Backup channel"
    else:
        dst_line = esc(" · ".join(d.display() for d in dsts))
        dst_label = f"Backup channels ({len(dsts)})"
    copied = (cfg or {}).get("copied_count", 0)
    skipped = (cfg or {}).get("skipped_count", 0)
    failed = (cfg or {}).get("failed_count", 0)
    warn = ""
    if enabled and not dsts:
        warn = "\n\n⚠️ Select a backup channel so the mode can start working."
    queue_line = f"\n⏳ Queued to continue: <b>{queued}</b> (waiting for quota/sending)" if queued else ""
    fanout_note = (
        "to one of the backup channels (randomly distributed)" if len(dsts) > 1 else "to the backup channel"
    )
    return (
        f"{TITLE_HYPER}\n\n"
        f"Account: <b>{esc(ub.display())}</b>\n"
        f"Status: <b>{status}</b>\n"
        f"{dst_label}: {dst_line}\n\n"
        "<i>This mode automatically backs up every file/media this account uploads, in any chat, "
        f"{fanout_note} — with smart filtering and no duplicates.</i>\n\n"
        f"📊 Backed up: <b>{copied}</b> | Skipped: <b>{skipped}</b> | Failed: <b>{failed}</b>"
        f"{queue_line}"
        f"{warn}"
    )


def hyper_type_text(ub, media_type: str, rule: "dict | None") -> str:
    label = HYPER_TYPE_LABELS.get(media_type, media_type)
    enabled = rule is None or rule.get("enabled", True)
    combine = (rule or {}).get("combine", "and")
    combine_label = "AND (all conditions)" if combine == "and" else "OR (at least one condition)"
    lines = [
        f"{TITLE_HYPER}\n",
        f"Account: <b>{esc(ub.display())}</b>",
        f"Type: <b>{label}</b>",
        f"Status: <b>{'✅ Backed up' if enabled else '❌ Skipped'}</b>\n",
    ]
    if enabled:
        lines.append(f"Minimum size: <b>{fmt_size((rule or {}).get('min_size'))}</b>")
        lines.append(f"Maximum size: <b>{fmt_size((rule or {}).get('max_size'))}</b>")
        if media_type in HYPER_TYPES_WITH_DURATION:
            lines.append(f"Minimum duration: <b>{fmt_duration((rule or {}).get('min_duration'))}</b>")
            lines.append(f"Maximum duration: <b>{fmt_duration((rule or {}).get('max_duration'))}</b>")
        lines.append(f"\nCombining conditions: <b>{combine_label}</b>")
        lines.append("\n<i>An empty bound (—) = not checked. All empty = back up everything.</i>")
    return "\n".join(lines)


def hyper_dst_picker_text(ub) -> str:
    return (
        f"{TITLE_HYPER}\n\n"
        f"Account: <b>{esc(ub.display())}</b>\n\n"
        "Select one or more backup channels from the existing destinations:\n"
        "<i>✅ = selected. Tap again to remove. When several channels are selected, each file is backed up "
        "to one of them at random (the system ignores sends to the backup channels to avoid creating a loop).\n"
        "To add a new channel, add it first on the destinations screen.</i>"
    )


def hyper_prompt_value(media_type: str, field: str) -> str:
    label = HYPER_FIELD_LABELS.get(field, field)
    unit = "in minutes" if field in ("mindur", "maxdur") else "in megabytes (MB)"
    return (
        f"{TITLE_HYPER}\n\n"
        f"{HYPER_TYPE_LABELS.get(media_type, media_type)} — {label}\n\n"
        f"Enter a value {unit} (number). Enter 0 to clear the bound:"
    )


# ── Errors and confirmations ───────────────────────────────────────────────────

def error_text(msg: str) -> str:
    return f"{TITLE_ERROR}\n\n{esc(msg)}"


def confirm_delete_job_text(job_name: str) -> str:
    return (
        f"{TITLE_CONFIRM_DELETE}\n\n"
        f"Delete the job <b>{esc(job_name)}</b>?\n"
        "This action cannot be undone."
    )


def confirm_cancel_job_text(job_name: str) -> str:
    return (
        f"{TITLE_CONFIRM_CANCEL}\n\n"
        f"Cancel the job <b>{esc(job_name)}</b>?"
    )


# ── Utilities ──────────────────────────────────────────────────────────────────

def esc(text: str | None) -> str:
    """Escape HTML special characters."""
    if text is None:
        return ""
    return (
        text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
    )


def _fmt_dt(dt_str: str | None) -> str:
    """Parse a UTC datetime string from SQLite and return it in Israel local time (Asia/Jerusalem)."""
    if not dt_str:
        return "—"
    try:
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo
        _IL = ZoneInfo("Asia/Jerusalem")
        dt = datetime.strptime(dt_str[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
        return dt.astimezone(_IL).strftime("%d/%m/%Y %H:%M")
    except Exception:
        return dt_str[:16]


# ── ETA Utilities ──────────────────────────────────────────────────────────────

def _format_eta(seconds: float) -> str:
    if seconds <= 0:
        return "Calculating..."
    minutes = int(seconds / 60)
    if minutes < 1:
        return "Less than a minute"
    if minutes < 60:
        return f"about {minutes} minutes"
    hours = minutes // 60
    mins = minutes % 60
    if hours < 24:
        return f"about {hours} hours and {mins} minutes"
    days = hours // 24
    hrs = hours % 24
    return f"about {days} days and {hrs} hours"


def job_eta_seconds(job: "Job", include_paused: bool = False) -> "float | None":
    """
    Seconds left on a job, or None when there is nothing meaningful to estimate.

    The single entry point for both the main menu and the job screen, so they can
    never disagree about how long a job has left.

    A paused job is not progressing, so its ETA is a "once you resume" figure, not
    a countdown. The job screen shows it (labelled as such) because that is where
    the user decides whether to resume; the main menu does not.
    """
    if job.total_messages <= 0 or (job.continuous and job.backfill_done):
        return None
    estimable = ["running", "pending", "waiting_retry"]
    if include_paused:
        estimable.append("paused")
    if job.status not in estimable:
        return None
    remaining = max(
        0, job.total_messages - (job.copied_count + job.skipped_count + job.failed_count)
    )
    if remaining <= 0:
        return None

    from app.repositories import job_repo

    # Measured throughput wins whenever the job has produced enough of it: it
    # already reflects parallel accounts, skips, albums and FloodWait, none of
    # which the settings-based model below can see.
    rate = job_repo.recent_throughput(job.id)
    if rate:
        return remaining / rate
    return _estimate_copy_time(remaining, job)


def _estimate_copy_time(remaining_msgs: int, job: "Job | None" = None) -> float:
    """
    Settings-based estimate, used until a job has run long enough to be measured.

    Models one account's pacing, then corrects for the two things that make the
    raw pacing wrong in practice: several accounts sharing the work, and skipped
    messages, which are never sent and so pay no delay at all.
    """
    from app.repositories import state_repo
    settings = state_repo.get_settings_dict()
    min_ms = int(settings.get("min_delay_ms", 2000))
    max_ms = int(settings.get("max_delay_ms", 5000))
    batch_min = int(settings.get("batch_size_min", 50))
    batch_max = int(settings.get("batch_size_max", 100))
    pause_min = int(settings.get("batch_pause_min_s", 60))
    pause_max = int(settings.get("batch_pause_max_s", 120))

    avg_delay_s = (min_ms + max_ms) / 2000.0
    avg_batch = (batch_min + batch_max) / 2.0
    avg_pause = (pause_min + pause_max) / 2.0

    sec_per_msg = avg_delay_s + (avg_pause / avg_batch)
    if job is None:
        return remaining_msgs * sec_per_msg

    processed = job.copied_count + job.skipped_count
    if processed >= 100 and job.copied_count:
        # Assume what's left is skipped at the same rate as what's already done.
        remaining_msgs = int(remaining_msgs * (job.copied_count / processed))

    return remaining_msgs * sec_per_msg / _working_account_count(job)


def _working_account_count(job: "Job") -> int:
    """How many accounts are copying this job right now — at least 1."""
    from app.repositories import job_chunk_repo

    ids = set(job_chunk_repo.active_userbot_ids(job.id))
    if job.assigned_userbot_id:
        ids.add(job.assigned_userbot_id)
    return max(1, len(ids))


def _estimate_scan_time(remaining_msgs: int) -> float:
    # Scan fetches ~100 messages quickly, but uses _MSG_SLEEP_S (0.5s) per message 
    # and _BATCH_SLEEP_S (10s) every _BATCH_EVERY (50) messages.
    # So avg time per message is ~0.7 seconds.
    return remaining_msgs * 0.7
