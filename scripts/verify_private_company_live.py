#!/usr/bin/env python3
"""HTTP verification of the latest private-company publication ledger after Pages deploy.

The build-time test confirms artifact contents; this checks actual canonical
HTTP pages and their licensed documentary/photo/social URLs, from GitHub's
public runner, *after* the deployment reports success.
"""
from __future__ import annotations

import json
import subprocess
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
LEDGER_DIR = ROOT / "monitoring/private-company-publications"
SITE = "https://compound.ie"
AD_LOADER = "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client="


def ads_expected() -> bool:
    from compound.site.build import load_site_config
    cfg = load_site_config(ROOT / "content")["adsense"]
    return cfg["enabled"] and bool(cfg["client"])


def check_ads(html: str, expected: bool, url: str) -> None:
    if expected:
        assert AD_LOADER in html, f"Ad loader missing: {url}"
    else:
        assert not any(token in html for token in (AD_LOADER, 'class="adsbygoogle"', 'data-wmm-ad-slot=')), f"Unexpected ads: {url}"


def company_profile_paths() -> dict[str, str]:
    watchlist = json.loads((ROOT / "content/company-watchlist.json").read_text(encoding="utf-8"))
    return {
        company["historical_private_slug"]: f'/stocks/{company["slug"]}/'
        for company in watchlist["listed"] if company.get("historical_private_slug")
    }


def fetch(url: str, *, binary: bool = False) -> bytes:
    assert url.startswith(SITE + "/"), f"Unexpected host: {url}"
    command = [
        "curl", "--fail", "--silent", "--show-error", "--location",
        "--retry", "8", "--retry-delay", "5", "--retry-all-errors",
        "--connect-timeout", "10", "--max-time", "30",
        "-H", "Cache-Control: no-cache", url,
    ]
    result = subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    content = result.stdout
    assert len(content) > (18000 if binary else 500), f"Unusually small public response: {url}"
    return content


def publication_ledgers(root: Path) -> list[tuple[date, Path]]:
    """Read both historical flat and current date-folder publication ledgers."""
    by_date: dict[date, Path] = {}
    paths = [(p.stem, p) for p in root.glob("20??-??-??.json")]
    paths += [(p.parent.name, p) for p in root.glob("20??-??-??/ledger.json")]
    for day, path in paths:
        ledger_date = date.fromisoformat(day)
        if ledger_date in by_date:
            raise ValueError(f"Ambiguous publication ledgers for {day}: {by_date[ledger_date]} and {path}")
        by_date[ledger_date] = path
    return sorted(by_date.items())


def verify() -> None:
    ledgers = publication_ledgers(LEDGER_DIR)
    if not ledgers:
        print("No private-company publication ledger to check")
        return
    ledger_date, ledger_file = ledgers[-1]
    if (date.today() - ledger_date).days > 7:
        print(f"Latest private-company ledger is older than seven days: {ledger_date}; skipping")
        return
    ledger = json.loads(ledger_file.read_text(encoding="utf-8"))
    assert isinstance(ledger.get("articles"), list), f"Missing publication article list: {ledger_file}"
    if "date" in ledger:
        assert ledger["date"] == ledger_date.isoformat(), f"Ledger date does not match path: {ledger_file}"
    migrated_profiles = company_profile_paths()
    count = 0
    for story in ledger["articles"]:
        if story.get("status") in {"blocked", "skipped", "held_for_review", "failed"}:
            continue
        url = story["canonical_url"]
        assert urlparse(url).netloc == "compound.ie"
        html = fetch(url).decode("utf-8")
        assert f'<link rel="canonical" href="{url}">' in html, url
        assert 'Compound Research</a>' in html, url
        check_ads(html, ads_expected(), url)
        if story.get("action") == "substantive_canonical_update":
            fingerprint = story.get("live_required_fingerprint")
            assert fingerprint, f"Missing distinct update fingerprint in ledger: {url}"
            assert fingerprint in html, f"Updated canonical content not yet publicly visible: {url}"
        profile_path = migrated_profiles.get(story["slug"], f'/companies/{story["slug"]}/')
        assert f'href="{profile_path}"' in html, url

        slug = Path(urlparse(url).path.rstrip("/")).name
        social = f"{SITE}/static/discover/{slug}-16x9.webp"
        assert f'property="og:image" content="{social}"' in html, url
        assert f'name="twitter:image" content="{social}"' in html, url
        image_bytes = fetch(social, binary=True)
        assert image_bytes[:4] == b"RIFF" and image_bytes[8:12] == b"WEBP", social
        cover = f"{SITE}/static/images/evergreen/{slug}.jpg"
        assert f'src="/static/images/evergreen/{slug}.jpg"' in html, url
        photo_bytes = fetch(cover, binary=True)
        assert len(photo_bytes) > 50000 and photo_bytes[:3] == b"\xff\xd8\xff", cover

        profile = SITE + profile_path
        hub = fetch(profile).decode("utf-8")
        assert f'href="{urlparse(url).path}"' in hub, f"Exact canonical article link missing from profile: {profile}"
        check_ads(hub, ads_expected(), profile)
        print(f"PASS: production HTML, ad loader, company hub, cover and OG/Twitter WebP: {url}")
        count += 1
    print(f"PASS: {count} independent private-company live publication(s), {ledger_date}")


if __name__ == "__main__":
    verify()
