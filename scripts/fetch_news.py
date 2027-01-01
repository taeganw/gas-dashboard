"""Fetch today's local North Idaho headlines and render a static news page.

Run daily by scripts/publish.sh alongside fetch_prices.py. Pulls KREM 2's
"local/idaho" RSS feed (Spokane CBS affiliate covering North Idaho,
including Coeur d'Alene and Post Falls), takes up to 5 of today's
headlines (in the Pacific timezone Kootenai County actually observes,
not UTC), writes news.json, and bakes the result into news.html so the
page needs no client-side JS to display correctly for a screenshot
pipeline (same 800x480 e-paper canvas as index.html).
"""

import html
import json
import socket
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from string import Template
from urllib.request import Request, urlopen
from urllib.error import URLError
from zoneinfo import ZoneInfo

from fileio import write_atomic

FEED_URL = "https://www.krem.com/feeds/syndication/rss/news/local/idaho"
SOURCE_NAME = "KREM 2 News"
LOCAL_TZ = ZoneInfo("America/Los_Angeles")  # Kootenai County, ID observes Pacific Time
TOP_N = 5
REQUEST_TIMEOUT = 20

ROOT = Path(__file__).resolve().parent.parent
NEWS_JSON = ROOT / "news.json"
TEMPLATE_HTML = ROOT / "scripts" / "news_template.html"
OUTPUT_HTML = ROOT / "news.html"

ROW_TEMPLATE = Template(
    """
    <li class="row">
      <span class="rank">$rank</span>
      <span class="details">
        <span class="headline">$headline</span>
        <span class="meta">$source · $time_ago</span>
      </span>
    </li>"""
)


def relative_time(published: datetime, now: datetime) -> str:
    delta = now - published
    seconds = delta.total_seconds()
    if seconds < 3600:
        return f"{max(1, int(seconds // 60))}m ago"
    if seconds < 86400:
        return f"{int(seconds // 3600)}h ago"
    if seconds < 7 * 86400:
        return f"{int(seconds // 86400)}d ago"
    return published.strftime("%b %-d")


def fetch_headlines():
    request = Request(FEED_URL, headers={"User-Agent": "gas-dashboard/1.0 (personal news tracker)"})
    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT) as response:
            raw = response.read()
    except URLError as exc:
        if not isinstance(exc.reason, socket.gaierror):
            raise
        # The host resolver occasionally returns SERVFAIL for KREM. curl's
        # DNS-over-HTTPS fallback still validates the site's TLS certificate.
        raw = subprocess.run(
            ["curl", "--fail", "--silent", "--show-error", "--location",
             "--max-time", str(REQUEST_TIMEOUT), "--doh-url", "https://1.1.1.1/dns-query",
             "--header", "User-Agent: gas-dashboard/1.0 (personal news tracker)", FEED_URL],
            capture_output=True, check=True, timeout=REQUEST_TIMEOUT + 5,
        ).stdout

    root = ET.fromstring(raw)
    now = datetime.now(timezone.utc)
    today_local = now.astimezone(LOCAL_TZ).date()

    parsed = []
    for item in root.findall(".//item"):
        title = (item.findtext("title") or "").strip()
        if not title:
            continue
        pub_date_text = item.findtext("pubDate")
        try:
            published = parsedate_to_datetime(pub_date_text)
        except (TypeError, ValueError):
            continue
        if published.tzinfo is None:
            published = published.replace(tzinfo=timezone.utc)
        parsed.append((published, title, item.findtext("link") or ""))

    todays = [p for p in parsed if p[0].astimezone(LOCAL_TZ).date() == today_local]
    # Fall back to the most recent items overall if nothing's posted yet
    # today (e.g. early morning before the feed has an update).
    source = todays if todays else parsed

    headlines = []
    for published, title, link in source[:TOP_N]:
        headlines.append(
            {
                "headline": title,
                "source": SOURCE_NAME,
                "link": link,
                "published": published.isoformat(),
                "time_ago": relative_time(published, now),
            }
        )
    return headlines


def render_html(headlines, updated_at):
    rows_html = "".join(
        ROW_TEMPLATE.substitute(
            rank=i + 1,
            headline=html.escape(h["headline"]),
            source=html.escape(h["source"]),
            time_ago=html.escape(h["time_ago"]),
        )
        for i, h in enumerate(headlines)
    )
    template = Template(TEMPLATE_HTML.read_text())
    output = template.substitute(rows=rows_html, updated=updated_at)
    write_atomic(OUTPUT_HTML, output)


def main():
    headlines = fetch_headlines()

    if not headlines:
        print("No headlines returned — leaving existing news.html/news.json untouched.", file=sys.stderr)
        sys.exit(1)

    updated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %I:%M %p UTC")

    write_atomic(NEWS_JSON, 
        json.dumps({"source": SOURCE_NAME, "updated": updated_at, "headlines": headlines}, indent=2)
    )
    render_html(headlines, updated_at)
    print(f"Wrote {len(headlines)} headlines to news.json and news.html")


if __name__ == "__main__":
    main()
