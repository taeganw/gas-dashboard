# gas-dashboard

Static 800x480 e-paper-style pages (`index.html`, `news.html`, `trends.html`) published via GitHub Pages. `scripts/fetch_prices.py`, `fetch_news.py`
and `publish.sh` refresh `prices.json`, `news.json`, `trends.json`, `history.json` daily.

## Rules
- **Public repo content:** pages and JSON are public. Never add API keys, device IDs, emails or personal data. Keys belong in untracked local config.
- Pages must render without client-side JS (they are screenshotted). Keep the 800x480 canvas.
- Don't push from here unless asked; `publish.sh` is the supported path. Back up `history.json` before changing its schema.
- Dependencies are pinned in `scripts/requirements.txt` (py_gasbuddy, aiohttp); add new ones there. Keep network calls bounded with timeouts and
  tolerate source failures (keep the last good data).
