# Auto Sync

An Anki add-on that syncs on a timer and after each review session, without
the "Syncing..." window getting in the way.

- Syncs every 15 minutes by default while Anki is open, and a few seconds after
  you leave a review.
- Skips a sync while you are reviewing, while another Anki window is open, or
  while another operation is running.
- Hides the progress window and busy cursor for every normal sync, including
  the Sync button. Errors, AnkiWeb messages and full-sync prompts still appear.

## Install

Copy these files into a folder named `auto_sync_timer` inside Anki's
`addons21` folder (Tools > Add-ons > View Files opens it), then restart Anki.

Settings are under Tools > Add-ons > Config and are described in
[config.md](config.md).

## Compatibility

Written for Anki 25.09.2. `quiet.py` relies on private Anki methods, so an Anki
update may break it. If they are missing at startup, syncs show their normal
window again and the timer keeps working.
