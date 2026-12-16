#!/usr/bin/env python3
"""30-minute news scanner: reads RSS feeds (no AI, free) and keeps a shortlist.

Writes a JSON shortlist of money-relevant headlines. A scheduled Claude run
reads the shortlist a few times a day and decides what, if anything, to write.
The scanner only spots stories. It never copies article text beyond the
headline and the feed's own short summary.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import re
from pathlib import Path
from zoneinfo import ZoneInfo

import feedparser
import yaml

AGENT = "CompoundNewsScanner/1.0 (+https://compound.ie)"
RETAIN_DAYS = 7
SUMMARY_MAX = 280


def clean(value: str) -> str:
    value = html.unescape(value or "")
    value = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def entry_time(entry) -> dt.datetime | None:
    for field in ("published_parsed", "updated_parsed"):
        parsed = entry.get(field)
        if parsed:
            return dt.datetime(*parsed[:6], tzinfo=dt.timezone.utc)
    return None


def has_term(text: str, terms: list[str]) -> list[str]:
    low = text.casefold()
    found = []
    for term in terms:
        t = str(term).casefold()
        if re.search(rf"(?<![a-z0-9]){re.escape(t)}(?![a-z0-9])", low):
            found.append(str(term))
    return found


def in_dublin_window(now: dt.datetime, start: int = 7, end: int = 23) -> bool:
    local = now.astimezone(ZoneInfo("Europe/Dublin"))
    minutes = local.hour * 60 + local.minute
    return start * 60 <= minutes <= end * 60


def story_id(title: str) -> str:
    norm = re.sub(r"[^a-z0-9]+", "", title.casefold())[:120]
    return hashlib.sha1(norm.encode()).hexdigest()[:12]


CB_BLOCK = re.compile(
    r'spotlight-title">\s*<a href="([^"]+)">\s*(.*?)\s*</a>.*?spotlight-label">\s*(\d{1,2} \w+ \d{4})',
    re.S,
)


def parse_centralbank(markup: str):
    """Central Bank of Ireland has no RSS; read its news-media page (robots allow it)."""
    entries = []
    for link, title, date in CB_BLOCK.findall(markup):
        try:
            when = dt.datetime.strptime(date, "%d %B %Y").replace(hour=12, tzinfo=dt.timezone.utc)
        except ValueError:
            continue
        entries.append({"title": html.unescape(title), "link": link, "published_parsed": when.timetuple(),
                        "summary": ""})
    return SimpleFeed(entries)


class SimpleFeed:
    def __init__(self, entries):
        self.entries = entries
        self.status = 200


def fetch_html(url: str):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", "ignore")


def scan(cfg: dict, now: dt.datetime, hours: int, parse=feedparser.parse):
    cutoff = now - dt.timedelta(hours=hours)
    items, health = [], {}
    for feed in cfg["feeds"]:
        name = feed["name"]
        try:
            if feed.get("type") == "centralbank-html":
                parsed = parse_centralbank(fetch_html(feed["url"]))
            else:
                parsed = parse(feed["url"], agent=AGENT)
        except Exception as exc:  # network errors must not stop the scan
            health[name] = f"error: {type(exc).__name__}"
            continue
        status = getattr(parsed, "status", None)
        if not parsed.entries:
            health[name] = f"no items (status {status})"
            continue
        health[name] = f"ok ({len(parsed.entries)} items)"
        for entry in parsed.entries:
            title = clean(entry.get("title", ""))
            link = str(entry.get("link", "")).strip()
            published = entry_time(entry)
            if not title or not link or published is None:
                continue
            if not cutoff <= published <= now + dt.timedelta(minutes=5):
                continue
            summary = clean(entry.get("summary", "") or entry.get("description", ""))[:SUMMARY_MAX]
            text = f"{title} {summary}"
            if has_term(text, cfg.get("skip_terms", [])):
                continue
            money = has_term(text, cfg.get("money_terms", []))
            kind = feed.get("kind", "outlet")
            # Irish regulators publish little, and all of it is a possible lead.
            if not money and not (kind == "official" and feed.get("region") == "IE"):
                continue
            irish = has_term(text, cfg.get("irish_terms", []))
            score = len(money) + 2 * len(irish) + (3 if kind == "official" else 0)
            items.append({
                "id": story_id(title),
                "title": title,
                "url": link,
                "source": name,
                "kind": kind,
                "region": feed.get("region", "IE"),
                "published": published.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "summary": summary,
                "signals": sorted(set(money + irish)),
                "score": score,
            })
    return items, health


def merge(existing: dict, items: list[dict], health: dict, now: dt.datetime) -> dict:
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    by_id = {s["id"]: s for s in existing.get("stories", [])}
    new = 0
    for item in items:
        if item["id"] in by_id:
            seen = by_id[item["id"]]
            alt = seen.setdefault("also_reported_by", [])
            if item["source"] != seen["source"] and item["source"] not in alt:
                alt.append(item["source"])
                seen["score"] += 1  # several outlets carrying it = stronger signal
            continue
        item["first_seen"] = stamp
        by_id[item["id"]] = item
        new += 1
    keep_after = (now - dt.timedelta(days=RETAIN_DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    stories = [s for s in by_id.values() if s["published"] >= keep_after]
    stories.sort(key=lambda s: s["first_seen"], reverse=True)
    return {"updated": stamp, "new_this_scan": new, "feed_health": health, "stories": stories}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/news-scanner.yml")
    ap.add_argument("--output", default="shortlist.json")
    ap.add_argument("--hours", type=int, default=14)
    ap.add_argument("--ignore-window", action="store_true", help="scan outside 07:00-23:00 Dublin time")
    args = ap.parse_args()

    now = dt.datetime.now(dt.timezone.utc)
    if not args.ignore_window and not in_dublin_window(now):
        print("Outside 07:00-23:00 Dublin time; skipping.")
        return 0
    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    items, health = scan(cfg, now, args.hours)
    out = Path(args.output)
    existing = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    result = merge(existing, items, health, now)
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{result['new_this_scan']} new, {len(result['stories'])} on shortlist")
    for name, state in health.items():
        print(f"  {name}: {state}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
