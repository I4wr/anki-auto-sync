# Quiet syncing (formerly the separate Quiet Sync add-on)
#
# Runs Anki's collection sync without the "Syncing..." progress window or the
# spinning busy cursor. Covers every sync: the timer, the Sync button, and sync
# on open/close.
#
# Things that genuinely need you still appear: sync errors, AnkiWeb messages,
# the "upload or download?" full-sync prompt, and the progress window of a full
# upload/download (which can take minutes and closes your other windows).
#
# Relies on private ProgressManager methods, so re-check after a major Anki
# update. If they are gone, importing this file fails before changing anything
# and the timer carries on without it.

from __future__ import annotations

import aqt.sync
from aqt import gui_hooks
from aqt.progress import ProgressManager
from aqt.utils import tr

from .settings import config

# Look everything up before patching, so a missing name leaves Anki untouched.
_orig_start = ProgressManager.start
_orig_show_win = ProgressManager._showWin
_orig_set_busy_cursor = ProgressManager._set_busy_cursor
_orig_tooltip = aqt.sync.tooltip

# Set by sync_will_start; the next progress window to open belongs to the sync.
_claim_next_window = False
# The progress window of the sync in flight, which we never let appear.
_hidden_win = None


def _is_hidden(pm: ProgressManager) -> bool:
    return _hidden_win is not None and pm._win is _hidden_win


def _start(self, *args, **kwargs):
    global _claim_next_window, _hidden_win
    win = _orig_start(self, *args, **kwargs)
    if _claim_next_window:
        _claim_next_window = False
        # None means the sync is nested inside some other operation's progress
        # window; leave that one alone.
        if win is not None:
            _hidden_win = win
    return win


def _show_win(self) -> None:
    if _is_hidden(self):
        return
    _orig_show_win(self)


def _set_busy_cursor(self) -> None:
    if _is_hidden(self):
        return
    _orig_set_busy_cursor(self)


def _tooltip(*args, **kwargs):
    msg = kwargs.get("msg", args[0] if args else None)
    if msg == tr.sync_collection_complete():
        conf = config()
        if conf.get("hide_sync_window") and not conf.get("show_finished_tooltip"):
            return None
    return _orig_tooltip(*args, **kwargs)


def on_sync_will_start() -> None:
    global _claim_next_window
    _claim_next_window = bool(config().get("hide_sync_window"))


def on_sync_did_finish() -> None:
    global _claim_next_window, _hidden_win
    _claim_next_window = False
    _hidden_win = None


ProgressManager.start = _start
ProgressManager._showWin = _show_win
ProgressManager._set_busy_cursor = _set_busy_cursor
aqt.sync.tooltip = _tooltip

gui_hooks.sync_will_start.append(on_sync_will_start)
gui_hooks.sync_did_finish.append(on_sync_did_finish)
