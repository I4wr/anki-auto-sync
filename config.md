**sync_interval_minutes** - how often to sync while Anki sits open. Set to `0`
to turn the timer off and keep only the after-review sync.

**sync_after_review** - sync a few seconds after you leave the reviewer and
return to the deck list, which is when your phone is most likely to want the
new review history.

**minimum_seconds_between_syncs** - floor between syncs from any source,
including the sync button. Stops a finished review session from triggering a
sync right after the timer already did one.

**hide_sync_window** - sync without the "Syncing..." window or busy cursor,
including when you press the Sync button. Set to `false` for Anki's normal
sync display. Errors, AnkiWeb messages and full-sync prompts are never hidden.

**show_finished_tooltip** - set to `true` to keep the small "Collection synced"
note that fades out after a sync. Always shown if `hide_sync_window` is `false`.

**verbose** - print a line to the console for every sync and every skipped
attempt. Launch `anki-console.exe` instead of `anki.exe` to see the output.

A sync is skipped, not queued, while you are reviewing, while a dialog such as
Browse or Preferences is open, or while another Anki operation is running. The
next tick picks it up.
