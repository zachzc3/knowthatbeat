# Know That Beat

A free music trivia game for the browser: guess the year, name the track, rank the hits. This repo publishes [knowthatbeat.com](https://knowthatbeat.com/).

**Don't edit the game here.** It's edited in [songdeck](https://github.com/zachzc3/songdeck). `build/sync.py` copies it over and changes only the parts that depend on the address. That runs every day and on every push (`.github/workflows/publish.yml`). To publish a change right away, run **Sync and publish** from the Actions tab.

Only these files belong to this repo: `README.md`, `build/`, `.github/` and `.gitignore`.

Printed cards never use this address. Their QR codes open songdeck's site, which must stay where it is.
