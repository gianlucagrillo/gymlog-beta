# Gym log – test version

https://gianlucagrillo.github.io/gymlog-beta/

A copy of [Gym log](https://github.com/gianlucagrillo/gymlog) used to try changes before they reach the real app.

- Same `index.html`: served from `/gymlog-beta/` it switches to test mode.
- Its own storage (`beta:` keys, its own photo database). The real app's data is never written; only its sync token and settings are read, to copy the data.
- It never writes to the data repo. Writes are pretended, so every screen behaves as usual.
- The **TEST** pill at the top lets you move the clock to any day and hour, copy the real data again, or go back to the real app.
- In the real app it opens from Settings → Test version. Inside the Android app it keeps Health Connect.

Update: run `sync-from-gymlog.ps1` (copies `..\gymlog` and bumps the cache name), then commit and push.
Promotion: the same `index.html` is committed to the real repo.
