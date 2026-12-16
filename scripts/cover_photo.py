#!/usr/bin/env python3
"""Find and pin a good, recent cover photo for a Compound article.

Usage (needs UNSPLASH_ACCESS_KEY in the environment; PEXELS_API_KEY optional):

  python scripts/cover_photo.py search "television living room" [--max-age-years 4]
      Lists candidate photos from Unsplash (and Pexels if a key is set), best first.
      Candidates are landscape, at least 2400px wide, uploaded within the age limit,
      and never one of the photos already used by another article.

  python scripts/cover_photo.py pin <slug> unsplash:<id> --alt "what the photo shows"
      Triggers the Unsplash download endpoint (required by their API guidelines),
      saves a 1600px copy to compound/site/static/images/covers/<slug>.jpg and
      prints the front matter to paste into the article.

  python scripts/cover_photo.py check content/wealth/some-article.md
      Flags weak covers: archival/old photos, generic fallbacks, missing credit.

Rules: see "Article cover photography policy" in AGENTS.md.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
COVERS = ROOT / "compound" / "site" / "static" / "images" / "covers"
UA = "compound-ie-cover-photo/1.0"
MIN_WIDTH = 2400
UTM = "utm_source=compound_ie&utm_medium=referral"


def http_json(url: str, headers: dict[str, str]) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA, **headers})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def unsplash_key() -> str:
    key = os.getenv("UNSPLASH_ACCESS_KEY", "").strip()
    if not key:
        sys.exit("UNSPLASH_ACCESS_KEY is not set (ask for it; never commit it).")
    return key


def used_photo_ids() -> set[str]:
    """Photo ids already used as covers, so no two articles share a photo."""
    ids: set[str] = set()
    for p in CONTENT.rglob("*.md"):
        text = p.read_text(encoding="utf-8", errors="ignore")[:6000]
        ids.update(re.findall(r"unsplash\.com/photos/[\w-]*?([A-Za-z0-9_-]{11})\b", text))
        ids.update(re.findall(r"pexels\.com/photo/[\w-]*?-(\d+)/?", text))
        ids.update(re.findall(r"pexels-photo-(\d+)", text))
        ids.update(re.findall(r"unsplash_photo_id:\s*['\"]?([\w-]+)", text))
    return ids


def search_unsplash(query: str, max_age_years: float) -> list[dict]:
    key = unsplash_key()
    url = "https://api.unsplash.com/search/photos?" + urllib.parse.urlencode(
        {"query": query, "orientation": "landscape", "per_page": 30, "order_by": "relevant"}
    )
    data = http_json(url, {"Authorization": f"Client-ID {key}"})
    used = used_photo_ids()
    now = datetime.now(timezone.utc)
    out = []
    for p in data.get("results", []):
        created = datetime.fromisoformat(p["created_at"].replace("Z", "+00:00"))
        age = (now - created).days / 365.25
        if p["width"] < MIN_WIDTH or age > max_age_years or p["id"] in used:
            continue
        out.append({
            "source": "unsplash", "id": p["id"], "age_years": round(age, 1),
            "size": f'{p["width"]}x{p["height"]}', "likes": p.get("likes", 0),
            "desc": p.get("alt_description") or p.get("description") or "",
            "photographer": p["user"]["name"], "page": p["links"]["html"],
        })
    return out


def search_pexels(query: str) -> list[dict]:
    key = os.getenv("PEXELS_API_KEY", "").strip()
    if not key:
        return []
    url = "https://api.pexels.com/v1/search?" + urllib.parse.urlencode(
        {"query": query, "orientation": "landscape", "size": "large", "per_page": 20})
    data = http_json(url, {"Authorization": key})
    used = used_photo_ids()
    return [{
        "source": "pexels", "id": str(p["id"]), "age_years": "?",
        "size": f'{p["width"]}x{p["height"]}', "likes": 0, "desc": p.get("alt", ""),
        "photographer": p["photographer"], "page": p["url"],
    } for p in data.get("photos", []) if p["width"] >= MIN_WIDTH and str(p["id"]) not in used]


def cmd_search(a: argparse.Namespace) -> None:
    rows = search_unsplash(a.query, a.max_age_years) + search_pexels(a.query)
    if not rows:
        print("No candidates. Try other wordings (place, object, person, activity); no graphic fallback is allowed.")
        return
    for r in rows[:15]:
        print(f'{r["source"]}:{r["id"]}  {r["size"]}  {r["age_years"]}y  by {r["photographer"]}\n    {r["desc"]}\n    {r["page"]}')
    print("\nOpen the page, LOOK at the photo, and only pin one that clearly shows the story's subject.")


def cmd_pin(a: argparse.Namespace) -> None:
    from PIL import Image
    source, _, pid = a.photo.partition(":")
    if source != "unsplash":
        sys.exit("pin supports unsplash:<id>; for Pexels use hero_image_url as in AGENTS.md.")
    key = unsplash_key()
    p = http_json(f"https://api.unsplash.com/photos/{pid}", {"Authorization": f"Client-ID {key}"})
    # Unsplash API guideline: trigger the download endpoint when a photo is used.
    http_json(p["links"]["download_location"], {"Authorization": f"Client-ID {key}"})
    raw_url = p["urls"]["raw"] + ("&" if "?" in p["urls"]["raw"] else "?") + "w=1600&q=80&fm=jpg&fit=max"
    req = urllib.request.Request(raw_url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        img = Image.open(io.BytesIO(r.read())).convert("RGB")
    COVERS.mkdir(parents=True, exist_ok=True)
    dest = COVERS / f"{a.slug}.jpg"
    img.save(dest, "JPEG", quality=82)
    created = p["created_at"][:10]
    user = p["user"]
    rel = f"/static/images/covers/{a.slug}.jpg"
    alt = a.alt.replace('"', "'")
    credit = f'Photo: {user["name"]} on Unsplash (uploaded {created})'
    print(f"Saved {dest.relative_to(ROOT)} ({img.size[0]}x{img.size[1]})\n\nFront matter:\n")
    print(f'''image: {rel}
social_image: {rel}
image_alt: "{alt}"
image_credit: "{credit}"
image_source: "{p["links"]["html"]}?{UTM}"
image_license: "Unsplash License — https://unsplash.com/license"
unsplash_photo_id: "{pid}"
require_pinned_hero: true''')


WEAK = re.compile(r"archival|archive|file photo|stock|graphic", re.I)


def cmd_check(a: argparse.Namespace) -> None:
    bad = 0
    for f in a.files:
        head = Path(f).read_text(encoding="utf-8").split("---")[1]
        credit = " ".join(re.findall(r"(?:hero_)?image_credit:\s*(.+)", head))
        src = " ".join(re.findall(r"(?:hero_)?image_source:\s*(.+)", head))
        problems = []
        if WEAK.search(credit):
            problems.append("credit says archival/stock")
        if "geograph" in src or "commons.wikimedia" in src:
            m = re.search(r"taken[^0-9]*(\d{4})", credit, re.I)
            if m and datetime.now().year - int(m.group(1)) > 4:
                problems.append(f"photo from {m.group(1)}")
        if not credit:
            problems.append("no credit")
        if problems:
            bad += 1
            print(f"WEAK  {f}: " + "; ".join(problems))
    sys.exit(1 if bad else 0)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--max-age-years", type=float, default=4)
    s.set_defaults(fn=cmd_search)
    s = sub.add_parser("pin"); s.add_argument("slug"); s.add_argument("photo"); s.add_argument("--alt", required=True)
    s.set_defaults(fn=cmd_pin)
    s = sub.add_parser("check"); s.add_argument("files", nargs="+"); s.set_defaults(fn=cmd_check)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
