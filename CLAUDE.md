# gas-dashboard

Static 800x480 e-paper-style pages (`index.html`, `news.html`, `trends.html`) published via GitHub Pages. `scripts/fetch_prices.py`, `fetch_news.py`
and `publish.sh` refresh `prices.json`, `news.json`, `trends.json`, `history.json` daily.

## Rules
- **Public repo content:** pages and JSON are public. Never add API keys, device IDs, emails or personal data. Keys belong in untracked local config.
- Pages must render without client-side JS (they are screenshotted). Keep the 800x480 canvas.
- Don't push from here unless asked; `publish.sh` is the supported path. Back up `history.json` before changing its schema.
- Dependencies are pinned in `scripts/requirements.txt` (py_gasbuddy, aiohttp); add new ones there. Keep network calls bounded with timeouts and
  tolerate source failures (keep the last good data).
- FlareSolverr runs as the `gas-dashboard-flaresolverr` container, created by `scripts/flaresolverr.sh`. Known-good image:
  `ghcr.io/flaresolverr/flaresolverr@sha256:139dfee1c6f89249c8d665d1333a42e8ec74ec0a86bc6bb1c8461e10d3a66a47`; recreate it from that digest, not `:latest`.
- Prices older than a day are labelled on the page; older than two days, `publish.sh` emails through `$NOTIFY_CMD` (default `~/scripts/notify.py`).
- Tests: `.venv/bin/python -m unittest discover -s tests` (offline).
