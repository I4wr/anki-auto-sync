# Auto Sync
#
# Anki only syncs when a profile is opened and closed. This adds a periodic
# sync on a timer, plus a sync when you leave the reviewer, for people who
# leave Anki running all day. quiet.py keeps those syncs (and manual ones) from
# popping up a progress window.
#
# Verified against Anki 25.09.2 (aqt 25.9.2).

from __future__ import annotations

import time

import aqt
from aqt import gui_hooks, mw
from aqt.qt import QTimer

from .settings import config

# A sync that never calls back would otherwise wedge the add-on for good.
STALE_SYNC_SECONDS = 600

_timer: QTimer | None = None
_last_sync = 0.0
_sync_started_at: float | None = None


def log(msg: str) -> None:
    print(f"[auto-sync] {msg}")


def debug(msg: str) -> None:
    if config().get("verbose"):
        log(msg)


def sync_in_flight() -> bool:
    global _sync_started_at
    if _sync_started_at is None:
        return False
    if time.time() - _sync_started_at > STALE_SYNC_SECONDS:
        log("previous sync never reported finishing; clearing the flag")
        _sync_started_at = None
        return False
    return True


def other_anki_windows_open() -> bool:
    "True if Browse, Add, Preferences, Stats and friends are open."
    try:
        return any(entry[1] is not None for entry in aqt.dialogs._dialogs.values())
    except Exception:
        # Private API. If its shape ever changes, fall back to allowing the sync
        # rather than silently disabling the add-on.
        return False


def skip_reason() -> str | None:
    "Why syncing right now would be a bad idea, or None if it is safe."
    if mw is None or mw.col is None:
        return "no collection loaded"
    if sync_in_flight():
        return "a sync is already running"
    if mw.state not in ("deckBrowser", "overview"):
        return f"main window state is {mw.state!r}"
    if not mw.pm.sync_auth():
        return "no saved AnkiWeb login"
    if mw.media_syncer.is_syncing():
        return "media sync is still running"
    if mw.progress.busy():
        return "another operation is in progress"
    if mw.app.activeModalWidget() is not None:
        return "a modal dialog is open"
    active = mw.app.activeWindow()
    if active is not None and active is not mw:
        return "another Anki window has focus"
    if other_anki_windows_open():
        return "another Anki window is open"
    return None


def sync_now(trigger: str) -> None:
    global _last_sync
    since = time.time() - _last_sync
    gap = config().get("minimum_seconds_between_syncs", 120)
    if since < gap:
        debug(f"skipped {trigger}: last sync was {int(since)}s ago")
        return
    if reason := skip_reason():
        debug(f"skipped {trigger}: {reason}")
        return
    _last_sync = time.time()
    debug(f"syncing ({trigger})")
    try:
        mw.on_sync_button_clicked()
    except Exception as exc:
        log(f"sync failed ({trigger}): {exc!r}")


def on_sync_will_start() -> None:
    global _sync_started_at
    _sync_started_at = time.time()


def on_sync_did_finish() -> None:
    global _sync_started_at, _last_sync
    _sync_started_at = None
    # Covers manual syncs too, so pressing Y does not get followed by a
    # redundant automatic one a minute later.
    _last_sync = time.time()


def on_state_change(new_state: str, old_state: str) -> None:
    if old_state != "review" or new_state not in ("deckBrowser", "overview"):
        return
    if not config().get("sync_after_review", True):
        return
    # Give Anki a moment to tear the reviewer down first.
    QTimer.singleShot(3000, lambda: sync_now("finished reviewing"))


def start_timer() -> None:
    global _timer, _last_sync
    stop_timer()
    try:
        minutes = float(config().get("sync_interval_minutes", 15))
    except (TypeError, ValueError):
        log("sync_interval_minutes is not a number; falling back to 15")
        minutes = 15.0
    # Anki may have just synced on profile open, so start the clock from here.
    _last_sync = time.time()
    if minutes <= 0:
        log("periodic sync disabled (sync_interval_minutes <= 0)")
        return
    _timer = QTimer(mw)
    _timer.setInterval(int(minutes * 60_000))
    _timer.timeout.connect(lambda: sync_now("timer"))
    _timer.start()
    log(f"periodic sync every {minutes:g} min")


def stop_timer() -> None:
    global _timer
    if _timer is not None:
        _timer.stop()
        _timer.deleteLater()
        _timer = None


gui_hooks.profile_did_open.append(start_timer)
gui_hooks.profile_will_close.append(stop_timer)
gui_hooks.state_did_change.append(on_state_change)
gui_hooks.sync_will_start.append(on_sync_will_start)
gui_hooks.sync_did_finish.append(on_sync_did_finish)

# Quiet syncing patches Anki internals, so an Anki update may break it. If so,
# syncs just show their normal window again; the timer is unaffected.
try:
    from . import quiet  # noqa: F401
except Exception as exc:
    log(f"quiet syncing is unavailable: {exc!r}")
