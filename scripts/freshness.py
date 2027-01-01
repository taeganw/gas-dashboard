"""Label old prices on the page and report them.

Run by publish.sh after the price fetch. From 1 day old the footer reads "Prices from <date>"; from 2 days
it also exits 2 with a one-line message on stdout, which publish.sh hands to the notifier.
"""
import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

from fileio import write_atomic

ROOT = Path(__file__).resolve().parent.parent
LABEL_AFTER_DAYS = 1
ALERT_AFTER_DAYS = 2


def age_days(updated: str, today: date) -> int:
    return (today - datetime.strptime(updated, "%Y-%m-%d %I:%M %p UTC").date()).days


def label(html: str, updated: str) -> str:
    day = datetime.strptime(updated, "%Y-%m-%d %I:%M %p UTC")
    return re.sub(r"<footer>(?:Updated|Prices from)[^\u00b7<]*\u00b7", f"<footer>Prices from {day:%b} {day.day} \u00b7", html)


def main(root: Path = ROOT, today: date | None = None) -> int:
    today = today or datetime.now(timezone.utc).date()
    updated = json.loads((root / "prices.json").read_text())["updated"]
    age = age_days(updated, today)
    if age < LABEL_AFTER_DAYS:
        return 0
    page = root / "index.html"
    write_atomic(page, label(page.read_text(encoding="utf-8"), updated))
    if age < ALERT_AFTER_DAYS:
        return 0
    print(f"Gas prices are {age} days old (last good fetch {updated})")
    return 2


if __name__ == "__main__":
    sys.exit(main())
