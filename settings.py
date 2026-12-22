# Settings shared by the timer (__init__.py) and quiet syncing (quiet.py).

from __future__ import annotations

from aqt import mw

DEFAULTS = {
    "sync_interval_minutes": 15,
    "sync_after_review": True,
    "minimum_seconds_between_syncs": 120,
    "hide_sync_window": True,
    "show_finished_tooltip": False,
    "verbose": False,
}


def config() -> dict:
    merged = dict(DEFAULTS)
    merged.update(mw.addonManager.getConfig(__name__) or {})
    return merged
