#!/usr/bin/env python3
"""Attach a relevant image to every published Compound News article.

Primary path:
- Search Pexels with a story-specific query.
- Download the API-provided landscape crop for the website/Open Graph image.
- Download the API-provided portrait crop for Instagram.
- Write visible photographer/Pexels attribution into article front matter.

Fallback:
- If no PEXELS_API_KEY is configured or the search fails, create a unique branded
  Compound editorial JPEG so the article still has a raster cover and Google Discover derivatives.

RSS/source images are deliberately not scraped: licensing is handled separately.
"""

from __future__ import annotations

import argparse
import html
import hashlib
import shutil
import json
import math
import os
import re
from pathlib import Path
from typing import Any

import httpx
import yaml
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
STATIC = ROOT / "compound" / "site" / "static"
NEWS_IMAGES = STATIC / "images" / "news"
FRONT = re.compile(r"^---\s*\n(.*?)\n---\s*\n?", re.DOTALL)

PILLAR_FALLBACK = {
    "wealth": ("#f0e3d3", "#755436"),
    "health": ("#e4ebe1", "#365e4f"),
    "happiness": ("#e9e3ee", "#715e88"),
}

# Permanent, locally hosted editorial photographs used as a no-network safety net.
# Each generated cover is written to a slug-specific path, so the site keeps its
# one-cover-per-article validation while never falling back to text graphics.
LOCAL_PHOTOS = {
    "health": [
        {"file": "health.jpg", "credit": "Unsplash", "url": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e", "alt": "Illustrative health and wellbeing photograph"},
        {"file": "nutrition.jpg", "credit": "Unsplash", "url": "https://images.unsplash.com/photo-1494597564530-871f2b93ac55", "alt": "Illustrative healthy food photograph"},
        {"file": "mindful.jpg", "credit": "Unsplash", "url": "https://images.unsplash.com/photo-1506126613408-eca07ce68773", "alt": "Illustrative wellbeing photograph"},
        {"file": "adult-sleep.jpg", "credit": "Greg Pappas / Unsplash", "url": "https://unsplash.com/photos/woman-sleeping-on-bed-under-blankets-rUc9hVE-L-E", "alt": "Illustrative sleep photograph"},
        {"file": "oatmeal.jpg", "credit": "Brooke Lark / Unsplash", "url": "https://unsplash.com/photos/two-bowls-of-oatmeal-with-fruits-W9OKrxBqiZA", "alt": "Illustrative nutrition photograph"},
        {"file": "glp1-injector.jpg", "credit": "Haberdoedas / Unsplash", "url": "https://unsplash.com/photos/a-semaglutide-injection-pen-is-shown-TzKc7FGaL7Y", "alt": "Illustrative medicine photograph"},
    ],
    "wealth": [
        {"file": "wealth.jpg", "credit": "Unsplash", "url": "https://images.unsplash.com/photo-1484154218962-a197022b5858", "alt": "Illustrative financial planning photograph"},
        {"file": "tax-paperwork.jpg", "credit": "Kelly Sikkema / Unsplash", "url": "https://unsplash.com/photos/person-holding-paper-near-pen-and-calculator-xoU52jUVUXA", "alt": "Illustrative tax and household finance photograph"},
        {"file": "retirement-walk.jpg", "credit": "micheile henderson / Unsplash", "url": "https://unsplash.com/photos/man-and-woman-walking-on-road-during-daytime-PpZasS086os", "alt": "Illustrative retirement photograph"},
        {"file": "budget-dublin.jpg", "credit": "Yanhao Fang / Unsplash", "url": "https://unsplash.com/photos/samuel-beckett-bridge-and-dublin-cityscape-reflected-in-the-liffey-bjROiiuUXwA", "alt": "Illustrative Dublin economy and budget photograph"},
        {"file": "landscape.jpg", "credit": "Unsplash", "url": "https://images.unsplash.com/photo-1470770841072-f978cf4d019e", "alt": "Illustrative long-term planning photograph"},
    ],
    "happiness": [
        {"file": "happiness.jpg", "credit": "Unsplash", "url": "https://images.unsplash.com/photo-1499750310107-5fef28a66643", "alt": "Illustrative everyday life photograph"},
        {"file": "mindful.jpg", "credit": "Unsplash", "url": "https://images.unsplash.com/photo-1506126613408-eca07ce68773", "alt": "Illustrative mental wellbeing photograph"},
        {"file": "hobby-painting.jpg", "credit": "Unsplash", "url": "https://images.unsplash.com/photo-1513364776144-60967b0f800f", "alt": "Illustrative hobbies and creativity photograph"},
        {"file": "landscape.jpg", "credit": "Unsplash", "url": "https://images.unsplash.com/photo-1470770841072-f978cf4d019e", "alt": "Illustrative outdoor wellbeing photograph"},
    ],
}


def parse(path: Path) -> tuple[dict[str, Any], str, re.Match[str]]:
    raw = path.read_text(encoding="utf-8")
    match = FRONT.match(raw)
    if not match:
        raise ValueError(f"{path} has no YAML front matter")
    try:
        meta = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError as exc:
        raise ValueError(f"Invalid YAML front matter in {path}: {exc}") from exc
    return meta, raw, match


def is_published(meta: dict[str, Any]) -> bool:
    status = str(meta.get("publication_status") or ("draft" if meta.get("draft") else "published")).lower()
    return status == "published" and not meta.get("draft")


def is_published_news(meta: dict[str, Any]) -> bool:
    tags = {str(x).lower() for x in meta.get("tags") or []}
    canonical = str(meta.get("canonical_path") or "")
    return is_published(meta) and ("news" in tags or canonical.startswith("/news/"))


def is_stock_editorial(meta: dict[str, Any]) -> bool:
    """Stock news/research need a verified company photo, never a generic finance image.

    Automated SEC earnings reports intentionally use their financial charts rather than
    an unverified photo, and are covered by a separate publishing rule.
    """
    tags = {str(x).lower() for x in meta.get("tags") or []}
    return "automated-earnings" not in tags and (
        "stocks" in tags or "company-research" in tags
        or any(tag.startswith("stock-") for tag in tags)
    )


def image_exists(meta: dict[str, Any]) -> bool:
    image = str(meta.get("image") or "")
    if not image.startswith("/static/"):
        return False
    return (STATIC / image.removeprefix("/static/")).is_file()


def is_fallback(meta: dict[str, Any]) -> bool:
    credit = str(meta.get("image_credit") or "")
    image = str(meta.get("image") or "")
    source = str(meta.get("image_source") or "")
    generic_assets = {
        "/static/images/wealth.jpg",
        "/static/images/tax-paperwork.jpg",
        "/static/images/retirement-walk.jpg",
        "/static/images/budget-dublin.jpg",
        "/static/images/landscape.jpg",
        "/static/images/home-wealth.webp",
        "/static/images/happiness.jpg",
        "/static/images/mindful.jpg",
        "/static/images/hobby-painting.jpg",
        "/static/images/home-happiness.webp",
        "/static/images/health.jpg",
        "/static/images/nutrition.jpg",
        "/static/images/adult-sleep.jpg",
        "/static/images/oatmeal.jpg",
        "/static/images/glp1-injector.jpg",
    }
    generic_sources = {
        "https://images.unsplash.com/photo-1470770841072-f978cf4d019e",
        "https://images.unsplash.com/photo-1499750310107-5fef28a66643",
        "https://images.unsplash.com/photo-1506126613408-eca07ce68773",
        "https://images.unsplash.com/photo-1513364776144-60967b0f800f",
        "https://images.unsplash.com/photo-1441974231531-c6227db76b6e",
        "https://images.unsplash.com/photo-1494597564530-871f2b93ac55",
        "https://unsplash.com/photos/woman-sleeping-on-bed-under-blankets-rUc9hVE-L-E",
        "https://unsplash.com/photos/two-bowls-of-oatmeal-with-fruits-W9OKrxBqiZA",
        "https://unsplash.com/photos/a-semaglutide-injection-pen-is-shown-TzKc7FGaL7Y",
        "https://unsplash.com/photos/person-holding-paper-near-pen-and-calculator-xoU52jUVUXA",
        "https://unsplash.com/photos/man-and-woman-walking-on-road-during-daytime-PpZasS086os",
        "https://unsplash.com/photos/samuel-beckett-bridge-and-dublin-cityscape-reflected-in-the-liffey-bjROiiuUXwA",
        "https://images.unsplash.com/photo-1484154218962-a197022b5858",
    }
    return (
        credit.startswith("Illustration: Compound news fallback")
        or image in generic_assets
        or source in generic_sources
    )


def default_query(meta: dict[str, Any]) -> str:
    explicit = str(meta.get("news_image_query") or "").strip()
    if explicit:
        return explicit
    tags = [str(x).replace("-", " ") for x in meta.get("tags") or [] if str(x).lower() not in {"news", "ireland"}]
    pillar = str(meta.get("pillar") or "")
    generic = {
        "wealth": "finance economy money",
        "health": "healthcare research medicine",
        "happiness": "community lifestyle wellbeing",
        "sport": "sports stadium business",
    }.get(pillar, "Ireland news")
    useful = " ".join(tags[:3]).strip()
    return useful or generic


USED_PEXELS_PHOTO_IDS: set[int] = set()

def pexels_photo(query: str, api_key: str, seed_key: str = "", prefer_ranked: bool = False) -> dict[str, Any] | None:
    with httpx.Client(timeout=30, follow_redirects=True) as client:
        response = client.get(
            "https://api.pexels.com/v1/search",
            headers={"Authorization": api_key},
            params={"query": query, "orientation": "landscape", "size": "large", "per_page": 15},
        )
        response.raise_for_status()
        photos = response.json().get("photos") or []
        if not photos:
            return None

        # For an explicit editorial query, preserve Pexels relevance ranking.
        # Only rotate generic/tag-derived searches, where avoiding repeated stock
        # matters more than choosing between near-equivalent results.
        if prefer_ranked:
            ordered = photos
        else:
            seed = sum(ord(ch) for ch in (seed_key or query))
            offset = seed % len(photos)
            ordered = photos[offset:] + photos[:offset]
        for photo in ordered:
            photo_id = int(photo.get("id") or 0)
            if photo_id and photo_id not in USED_PEXELS_PHOTO_IDS:
                USED_PEXELS_PHOTO_IDS.add(photo_id)
                return photo

        # If every result has already been used, prefer a deterministic result
        # rather than failing the build.
        photo = ordered[0]
        photo_id = int(photo.get("id") or 0)
        if photo_id:
            USED_PEXELS_PHOTO_IDS.add(photo_id)
        return photo


def pexels_photo_by_id(photo_id: str, api_key: str) -> dict[str, Any]:
    with httpx.Client(timeout=30, follow_redirects=True) as client:
        response = client.get(
            f"https://api.pexels.com/v1/photos/{photo_id}",
            headers={"Authorization": api_key},
        )
        response.raise_for_status()
        return response.json()


def download(url: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with httpx.Client(
        timeout=60,
        follow_redirects=True,
        headers={
            "User-Agent": "CompoundIE-Editorial/1.0 (https://compound.ie; contact via https://compound.ie/contact/)",
            "Accept": "image/jpeg,image/png,image/*;q=0.8",
        },
    ) as client:
        response = client.get(url)
        response.raise_for_status()
        destination.write_bytes(response.content)


def hero_image_crop_y(meta: dict[str, Any]) -> float | None:
    """Validate an optional vertical crop position, preserving zero versus absence."""
    if "hero_image_crop_y" not in meta:
        return None
    value = meta["hero_image_crop_y"]
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not 0 <= value <= 1 or not math.isfinite(value)):
        raise ValueError("hero_image_crop_y must be a finite number between 0 and 1")
    return float(value)


def wrap(text: str, width: int = 33, max_lines: int = 4) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        test = (current + " " + word).strip()
        if len(test) <= width or not current:
            current = test
        else:
            lines.append(current)
            current = word
        if len(lines) == max_lines - 1:
            break
    if current and len(lines) < max_lines:
        remaining_index = sum(len(x.split()) for x in lines)
        remaining = " ".join(words[remaining_index:])
        if len(remaining) > width * 2:
            remaining = remaining[: width * 2 - 1].rstrip() + "…"
        lines.append(remaining)
    return lines[:max_lines]


def _fallback_font(size: int, bold: bool = False):
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)
    except OSError:
        try:
            return ImageFont.load_default(size=size)
        except TypeError:
            return ImageFont.load_default()


def _local_photo_for(meta: dict[str, Any]) -> dict[str, str]:
    pillar = str(meta.get("pillar") or "happiness")
    pool = LOCAL_PHOTOS.get(pillar) or LOCAL_PHOTOS["happiness"]
    haystack = " ".join([
        str(meta.get("slug") or ""),
        str(meta.get("title") or ""),
        " ".join(str(x) for x in meta.get("tags") or []),
    ]).lower()

    # Planning/property guidance must never fall back to the generic Wealth
    # kitchen photograph. If Pexels is unavailable or rate-limited, use the
    # paperwork image instead so the cover still reads as permits/documents.
    planning_keywords = ("planning", "planning-permission", "permission", "retention", "section-5", "section 5", "planning-appeal", "planning application")
    if any(k in haystack for k in planning_keywords):
        for item in pool:
            if item["file"] == "tax-paperwork.jpg":
                selected = dict(item)
                selected["alt"] = "Illustrative planning paperwork and documents photograph"
                return selected

    # Never treat the auxiliary verb "will" ("Will Tesla and SpaceX Merge?")
    # as estate planning; only use estate-specific, word-bounded expressions.
    estate_expression = r"\b(?:wills|probate|executor|intestate|inheritance|estate[- ]planning|succession|(?:make|write|writing)[- ]a[- ]will|last[- ]will)\b"
    if re.search(estate_expression, haystack):
        for item in pool:
            if item["file"] == "tax-paperwork.jpg":
                selected = dict(item)
                selected["alt"] = "Illustrative legal and estate-planning paperwork photograph"
                return selected

    keyword_preferences = [
        (("sleep", "bedtime"), "adult-sleep.jpg"),
        (("protein", "nutrition", "vitamin", "food", "macro", "creatine"), "nutrition.jpg"),
        (("ozempic", "wegovy", "mounjaro", "glp", "retatrutide", "semaglutide", "tirzepatide"), "glp1-injector.jpg"),
        (("stress", "burnout", "therapy", "mental", "loneliness", "worry", "self-esteem"), "mindful.jpg"),
        (("pension", "retire"), "retirement-walk.jpg"),
        (("tax", "salary", "income", "rent", "credit", "pay", "wage", "public-sector", "public sector"), "tax-paperwork.jpg"),
        (("budget", "dublin", "government", "exchequer"), "budget-dublin.jpg"),
        (("home", "house", "mortgage", "property", "energy", "electricity", "solar", "battery", "fuel", "petrol", "diesel", "car", "ev"), "wealth.jpg"),
        (("hobby", "fun", "creative"), "hobby-painting.jpg"),
    ]
    slug = str(meta.get("slug") or "")
    for keywords, filename in keyword_preferences:
        if any(k in haystack for k in keywords):
            # Keep the dedicated GLP injector for the core GLP evidence page only.
            # Other GLP/medicine stories should get their own Pexels result, and if
            # stock lookup fails they fall through to a different generic health photo.
            if filename == "glp1-injector.jpg" and slug != "glp1-medicines-ireland-rise-evidence":
                continue
            for item in pool:
                if item["file"] == filename:
                    return item

    # Stable distribution across the remaining pool so adjacent cards do not all
    # show the same source photograph.
    generic_pool = [item for item in pool if not (pillar == "health" and item["file"] == "glp1-injector.jpg")]
    if not generic_pool:
        generic_pool = pool
    seed = sum(ord(ch) for ch in str(meta.get("slug") or meta.get("title") or "compound"))
    return generic_pool[seed % len(generic_pool)]


def fallback_image(meta: dict[str, Any], destination: Path) -> dict[str, str]:
    photo = _local_photo_for(meta)
    source = STATIC / "images" / photo["file"]
    if not source.is_file():
        raise FileNotFoundError(f"Local fallback photograph missing: {source}")

    with Image.open(source) as raw:
        image = ImageOps.exif_transpose(raw).convert("RGB")
        slug = str(meta.get("slug") or meta.get("title") or "compound")
        seed = sum(ord(ch) for ch in slug)
        x = 0.38 + ((seed % 25) / 100)
        y = 0.42 + (((seed // 7) % 17) / 100)
        image = ImageOps.fit(image, (1200, 660), method=Image.Resampling.LANCZOS, centering=(min(x, .72), min(y, .68)))

    destination.parent.mkdir(parents=True, exist_ok=True)
    image.save(destination, "JPEG", quality=88, optimize=True, progressive=True)
    return photo

def yaml_line(key: str, value: str) -> str:
    return f"{key}: {json.dumps(value, ensure_ascii=False)}\n"


def inject_fields(path: Path, raw: str, match: re.Match[str], fields: dict[str, str]) -> None:
    # Parse YAML rather than replacing a single line: scalars may be wrapped,
    # quoted or block-style. Preserve the article body byte-for-byte.
    meta = yaml.safe_load(match.group(1)) or {}
    meta.update(fields)
    block = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=10000)
    path.write_text("---\n" + block + "---\n" + raw[match.end():], encoding="utf-8")


def process(path: Path, api_key: str, force: bool = False) -> str:
    meta, raw, match = parse(path)
    slug = str(meta.get("slug") or path.stem)

    # Compound Earnings reports are deliberately text-only. This must run
    # before pinned-image and evergreen/news fallback handling, including --force.
    if "automated-earnings" in {str(tag).lower() for tag in meta.get("tags") or []}:
        return "skip:automated-earnings-text-only"

    # The Mag 7 research series uses documentary photography only. A generic
    # generated, rendered or illustrative cover is a hard publishing error.
    if "mag7-research" in {str(tag).lower() for tag in meta.get("tags") or []} and is_published(meta):
        credit = str(meta.get("hero_image_credit") or meta.get("image_credit") or "").strip()
        source = str(meta.get("hero_image_source") or meta.get("image_source") or "").strip()
        alt = str(meta.get("hero_image_alt") or meta.get("image_alt") or "").strip()
        description = f"{credit} {alt}".lower()
        prohibited = ("ai-generated", "ai generated", "synthetic", "illustration",
                      "computer generated", "cgi", "rendered", "concept art")
        if any(term in description for term in prohibited):
            raise ValueError(f"Mag 7 article {slug} must use an authentic photograph, not synthetic imagery")
        if not credit or not source.startswith("https://") or not alt:
            raise ValueError(f"Mag 7 article {slug} lacks photographic credit, source or factual alt text")
        if not (meta.get("hero_image_url") or meta.get("pexels_photo_id") or image_exists(meta)):
            raise ValueError(f"Mag 7 article {slug} requires a specifically approved real photograph")

    # Locally produced, editorially approved covers are immutable. A missing
    # file is a publication error, never a reason to search for generic imagery.
    if meta.get("require_pinned_hero") and not meta.get("hero_image_url") and not meta.get("pexels_photo_id"):
        if not is_published(meta):
            return "skip:draft-pinned-local-hero"
        if not image_exists(meta) or is_fallback(meta):
            raise ValueError(
                f"Published article {slug} requires its approved local hero image; "
                "refusing a generic finance/photo fallback"
            )
        if not all(str(meta.get(k) or "").strip() for k in ("image_alt", "image_credit", "image_source")):
            raise ValueError(f"Approved local hero {slug} is missing credit, source or alt text")
        return "skip:approved-custom-editorial-hero"

    # Editorially approved stock images can be pinned by their public image URL.
    # This path bypasses search ranking and API-rate limits entirely, while still
    # downloading the asset locally so the site never hotlinks the publisher.
    pinned_image_url = str(meta.get("hero_image_url") or "").strip()
    if pinned_image_url:
        crop_y = hero_image_crop_y(meta)
        if image_exists(meta) and not force:
            return "skip:has-pinned-url-image"
        try:
            hero_rel = f"/static/images/evergreen/{slug}.jpg"
            download(pinned_image_url, STATIC / hero_rel.removeprefix("/static/"))
            if "mag7-research" in {str(tag).lower() for tag in meta.get("tags") or []}:
                with Image.open(STATIC / hero_rel.removeprefix("/static/")) as photo:
                    if photo.width < 1000 or photo.height < 600:
                        raise ValueError("Mag 7 approved photo is too small for a quality hero")
                    photo.verify()
            if crop_y is not None:
                hero_path = STATIC / hero_rel.removeprefix("/static/")
                with Image.open(hero_path) as photo:
                    cropped = ImageOps.fit(
                        ImageOps.exif_transpose(photo).convert("RGB"),
                        (1600, 900), method=Image.Resampling.LANCZOS,
                        centering=(0.5, crop_y),
                    )
                cropped.save(hero_path, format="JPEG", quality=91, optimize=True)
            fields = {
                "image": hero_rel,
                "image_alt": str(meta.get("hero_image_alt") or f"Illustrative photo for {meta.get('title', 'Compound')}"),
                "image_credit": str(meta.get("hero_image_credit") or ""),
                "image_source": str(meta.get("hero_image_source") or pinned_image_url),
                "social_image": hero_rel,
            }
            inject_fields(path, raw, match, fields)
            return "pinned-url"
        except Exception as exc:
            print(f"Pinned image URL failed for {path.name}: {exc}")
            if is_published(meta) and (is_stock_editorial(meta) or meta.get("require_pinned_hero")):
                raise RuntimeError(
                    f"Published article {slug} requires its pinned, topic-relevant hero image to be downloadable"
                ) from exc
            if image_exists(meta):
                return "skip:pinned-url-fetch-failed-existing"
            return "skip:pinned-url-fetch-failed-no-image"

    # Evergreen articles can pin a specific Pexels photo by ID. This keeps the
    # selected cover stable while reusing the same attribution/download pipeline.
    pinned_pexels_id = str(meta.get("pexels_photo_id") or "").strip()
    if pinned_pexels_id:
        # Pinned evergreen covers are stable assets. Do not hit Pexels on every
        # build once the image already exists; that only burns API quota.
        if image_exists(meta) and not force:
            return "skip:has-pinned-image"

        try:
            if not api_key:
                raise RuntimeError(f"PEXELS_API_KEY is required for pinned cover on {slug}")
            photo = pexels_photo_by_id(pinned_pexels_id, api_key)
            hero_rel = f"/static/images/evergreen/{slug}.jpg"
            download(photo["src"]["landscape"], STATIC / hero_rel.removeprefix("/static/"))
            fields = {
                "image": hero_rel,
                "image_alt": str(photo.get("alt") or f"Illustrative photo for {meta.get('title', 'Compound')}"),
                "image_credit": f"{photo.get('photographer', 'Pexels photographer')} on Pexels",
                "image_source": str(photo.get("url") or "https://www.pexels.com"),
            }
            inject_fields(path, raw, match, fields)
            return f"pexels-pinned:{pinned_pexels_id}"
        except Exception as exc:
            # API requests have much tighter rate limits than Pexels' public
            # image CDN. Recover the SAME editorially pinned photo by its ID,
            # rather than substituting a random search or unrelated fallback.
            print(f"Pexels pinned lookup failed for {path.name}: {exc}")
            if image_exists(meta):
                return "skip:pinned-fetch-failed-existing"
            if re.fullmatch(r"[0-9]{4,15}", pinned_pexels_id):
                try:
                    direct_url = (
                        f"https://images.pexels.com/photos/{pinned_pexels_id}/"
                        f"pexels-photo-{pinned_pexels_id}.jpeg"
                        "?auto=compress&cs=tinysrgb&w=1600"
                    )
                    hero_rel = f"/static/images/evergreen/{slug}.jpg"
                    download(direct_url, STATIC / hero_rel.removeprefix("/static/"))
                    fields = {
                        "image": hero_rel,
                        "image_alt": str(
                            meta.get("image_alt")
                            or meta.get("hero_image_alt")
                            or f"Editorial photograph illustrating {meta.get('title', 'Compound')}"
                        ),
                        "image_credit": str(meta.get("image_credit") or "Pexels"),
                        "image_source": str(
                            meta.get("image_source")
                            or f"https://www.pexels.com/photo/{pinned_pexels_id}/"
                        ),
                        "social_image": hero_rel,
                    }
                    inject_fields(path, raw, match, fields)
                    return f"pexels-pinned-direct:{pinned_pexels_id}"
                except Exception as direct_exc:
                    print(f"Pexels pinned CDN fetch failed for {path.name}: {direct_exc}")

            # Never swap an editorially pinned image for an unrelated generic
            # fallback. An unavailable source is surfaced for review instead.
            if is_published(meta) and is_stock_editorial(meta):
                raise RuntimeError(
                    f"Published stock article {slug} needs its approved company-specific photo"
                )
            return "skip:pinned-fetch-failed-no-image"

    if not is_published(meta):
        return "skip:not-published"

    # Fail closed: published stock editorial cannot inherit the generic wealth
    # photographs or a loosely matched Pexels search result. The editor must
    # approve an actual company photo via hero_image_url/pexels_photo_id, or
    # supply a previously reviewed, local, non-fallback photo with attribution.
    if is_stock_editorial(meta):
        if image_exists(meta) and not is_fallback(meta) and not force:
            if all(str(meta.get(k) or "").strip() for k in ("image_alt", "image_credit", "image_source")):
                return "skip:has-approved-stock-image"
        raise ValueError(
            f"Published stock article {slug} needs an approved company-specific photograph "
            "(hero_image_url or pexels_photo_id) with accurate credit/alt text; "
            "generic finance and fallback images are forbidden"
        )

    if not is_published_news(meta):
        existing = image_exists(meta)
        if existing and not force and not (api_key and is_fallback(meta)):
            return "skip:has-image"

        query = default_query(meta)
        explicit_query = bool(str(meta.get("news_image_query") or "").strip())
        if api_key:
            try:
                photo = pexels_photo(query, api_key, slug, prefer_ranked=explicit_query)
                if photo:
                    hero_rel = f"/static/images/evergreen/{slug}.jpg"
                    download(photo["src"]["landscape"], STATIC / hero_rel.removeprefix("/static/"))
                    fields = {
                        "image": hero_rel,
                        "image_alt": str(photo.get("alt") or f"Illustrative photo for {meta.get('title', 'Compound')}"),
                        "image_credit": f"{photo.get('photographer', 'Pexels photographer')} on Pexels",
                        "image_source": str(photo.get("url") or "https://www.pexels.com"),
                        "social_image": hero_rel,
                        "news_image_query": query,
                    }
                    inject_fields(path, raw, match, fields)
                    return f"pexels-evergreen:{photo.get('id')}:{query}"
            except Exception as exc:
                print(f"Pexels evergreen lookup failed for {path.name}: {exc}")

        # An explicit editorial query means the article has a real visual subject.
        # Do not substitute a generic pillar image if that topical lookup fails;
        # a missing hero is preferable to a misleading one.
        if explicit_query:
            return f"skip:evergreen-topic-image-unavailable:{query}"

        fallback_rel = f"/static/images/evergreen/{slug}.jpg"
        photo = fallback_image(meta, STATIC / fallback_rel.removeprefix("/static/"))
        fields = {
            "image": fallback_rel,
            "image_alt": photo["alt"],
            "image_credit": photo["credit"],
            "image_source": photo["url"],
            "social_image": fallback_rel,
            "news_image_query": query,
        }
        inject_fields(path, raw, match, fields)
        return f"photo-fallback:evergreen:{query}"

    existing = image_exists(meta)
    if existing and not force and not (api_key and is_fallback(meta)):
        return "skip:has-image"

    query = default_query(meta)
    NEWS_IMAGES.mkdir(parents=True, exist_ok=True)

    if api_key:
        try:
            photo = pexels_photo(query, api_key, prefer_ranked=bool(str(meta.get("news_image_query") or "").strip()))
            if photo:
                hero_rel = f"/static/images/news/{slug}.jpg"
                social_rel = f"/static/images/news/{slug}-portrait.jpg"
                download(photo["src"]["landscape"], STATIC / hero_rel.removeprefix("/static/"))
                portrait_url = photo.get("src", {}).get("portrait") or photo["src"]["landscape"]
                download(portrait_url, STATIC / social_rel.removeprefix("/static/"))
                fields = {
                    "image": hero_rel,
                    "image_alt": str(photo.get("alt") or f"Illustrative photo for {meta.get('title', 'Compound News')}"),
                    "image_credit": f"{photo.get('photographer', 'Pexels photographer')} on Pexels",
                    "image_source": str(photo.get("url") or "https://www.pexels.com"),
                    "social_image": social_rel,
                    "news_image_query": query,
                }
                inject_fields(path, raw, match, fields)
                old = str(meta.get("image") or "")
                if old.endswith(".svg") and old.startswith("/static/images/news/"):
                    old_path = STATIC / old.removeprefix("/static/")
                    if old_path.exists():
                        old_path.unlink()
                return f"pexels:{photo.get('id')}:{query}"
        except Exception as exc:
            print(f"Pexels lookup failed for {path.name}: {exc}")

    fallback_rel = f"/static/images/news/{slug}.jpg"
    photo = fallback_image(meta, STATIC / fallback_rel.removeprefix("/static/"))
    fields = {
        "image": fallback_rel,
        "image_alt": photo["alt"],
        "image_credit": photo["credit"],
        "image_source": photo["url"],
        "social_image": fallback_rel,
        "news_image_query": query,
    }
    inject_fields(path, raw, match, fields)
    return f"photo-fallback:{query}"



def cached_image_needs_copy(destination: Path, verified: bytes, asset: dict) -> bool:
    if not destination.exists():
        return True
    local = destination.read_bytes()
    if local == verified:
        return False
    # A fresh checkout can contain the smaller input that the approved pin replaced.
    if asset.get("pinned_input_sha256") == hashlib.sha256(local).hexdigest():
        return True
    raise ValueError("Local image changed")


def restore_pinned_photo_from_cache(path: Path, cache_dir: Path) -> bool:
    """Recover exact approved image bytes across article-text edits, never search for a substitute.

    The ordinary content hash includes the article body, so a copy edit must not
    discard a photo previously verified with the same exact URL and provenance.
    A cache entry is trusted only when its processed metadata and image digest
    both match; missing, corrupt or different assets still fail closed.
    """
    meta, raw, match = parse(path)
    slug = str(meta.get("slug") or path.stem)
    url = str(meta.get("hero_image_url") or "").strip()
    tags = {str(tag).lower() for tag in meta.get("tags") or []}
    if not url or "automated-earnings" in tags:
        return False
    mag7 = "mag7-research" in tags
    crop_y = hero_image_crop_y(meta)
    expected = f"images/evergreen/{slug}.jpg"
    for record in cache_dir.glob("*.json"):
        try:
            saved = json.loads(record.read_text(encoding="utf-8"))
            processed_match = FRONT.match(saved["processed"])
            if not processed_match:
                continue
            previous = yaml.safe_load(processed_match.group(1)) or {}
            if hero_image_crop_y(previous) != crop_y:
                continue
            if (str(previous.get("slug") or slug) != slug
                    or previous.get("hero_image_url") != url
                    or previous.get("image") != f"/static/{expected}"):
                continue
            previous_tags = {str(tag).lower() for tag in previous.get("tags") or []}
            if "automated-earnings" in previous_tags or mag7 != ("mag7-research" in previous_tags):
                continue
            if mag7 and is_published(meta) and not is_published(previous):
                continue
            if any(
                str(meta.get(source_key) or "") != str(previous.get(source_key) or "")
                for source_key in ("hero_image_credit", "hero_image_source", "hero_image_alt")
            ):
                continue
            if previous.get("image_source") != (meta.get("hero_image_source") or url):
                continue
            if previous.get("image_credit") != (meta.get("hero_image_credit") or ""):
                continue
            if previous.get("image_alt") != (
                meta.get("hero_image_alt") or f"Illustrative photo for {meta.get('title', 'Compound')}"
            ):
                continue
            asset = next((item for item in saved["assets"] if item.get("path") == expected), None)
            if not asset or not re.fullmatch(r"[0-9a-f]{64}", str(asset.get("sha") or "")):
                continue
            blob = cache_dir / asset["sha"]
            data = blob.read_bytes()
            if hashlib.sha256(data).hexdigest() != asset["sha"]:
                continue
            with Image.open(blob) as photo:
                photo.verify()
            destination = (STATIC / expected).resolve()
            if not destination.is_relative_to((STATIC / "images").resolve()):
                continue
            if cached_image_needs_copy(destination, data, asset):
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(blob, destination)
            inject_fields(path, raw, match, {
                key: str(previous[key])
                for key in ("image", "image_alt", "image_credit", "image_source", "social_image")
                if previous.get(key)
            })
            return True
        except (KeyError, OSError, ValueError, TypeError, yaml.YAMLError):
            continue
    return False


def process_cached(path: Path, api_key: str, cache_dir: Path, force: bool = False) -> str:
    """Reuse output only for identical source and processor, with verified assets.

    Cache contains generated bytes, never a copy of the repository. Changes to
    text, photograph URL, attribution or this processor invalidate an entry.
    """
    original = path.read_text(encoding="utf-8")
    processor = Path(__file__).read_bytes()
    key = hashlib.sha256(processor + original.encode()).hexdigest()
    entry = cache_dir / (key + ".json")
    if not force and entry.is_file():
        try:
            saved = json.loads(entry.read_text())
            targets = []
            for asset in saved["assets"]:
                rel = Path(asset["path"])
                target = (STATIC / rel).resolve()
                if not target.is_relative_to(STATIC.resolve() / "images"):
                    raise ValueError("Unsafe cached image path")
                blob = cache_dir / asset["sha"]
                data = blob.read_bytes()
                if hashlib.sha256(data).hexdigest() != asset["sha"]:
                    raise ValueError("Corrupt cached image")
                with Image.open(blob) as image:
                    image.verify()
                if cached_image_needs_copy(target, data, asset):
                    targets.append((blob, target))
            if not FRONT.match(saved["processed"]):
                raise ValueError("Invalid cached article")
            yaml.safe_load(FRONT.match(saved["processed"]).group(1))
            for blob, target in targets:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(blob, target)
            path.write_text(saved["processed"], encoding="utf-8")
            return "skip:cached-images"
        except (OSError, ValueError, KeyError, yaml.YAMLError):
            pass
    # Refresh pinned URLs on misses: an existing slug may reference a new photo.
    # Preserve approved local covers and existing non-pinned selections.
    source, _, _ = parse(path)
    has_pin = bool(source.get("hero_image_url"))
    pinned_target = None
    input_sha = None
    if has_pin:
        slug = str(source.get("slug") or path.stem)
        pinned_target = (STATIC / "images" / "evergreen" / f"{slug}.jpg").resolve()
        if pinned_target.is_relative_to((STATIC / "images").resolve()) and pinned_target.is_file():
            input_sha = hashlib.sha256(pinned_target.read_bytes()).hexdigest()
    restored = not force and restore_pinned_photo_from_cache(path, cache_dir)
    result = "skip:restored-approved-pinned-image" if restored else process(
        path, api_key, force=force or has_pin
    )
    meta, processed, _ = parse(path)
    assets = []
    for url in set(str(meta.get(k) or "") for k in ("image", "social_image")):
        if not url.startswith("/static/images/"):
            continue
        target = (STATIC / url.removeprefix("/static/")).resolve()
        if not target.is_relative_to(STATIC.resolve() / "images") or not target.is_file():
            continue
        with Image.open(target) as image:
            image.verify()
        data = target.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        cache_dir.mkdir(parents=True, exist_ok=True)
        (cache_dir / digest).write_bytes(data)
        asset = {"path": str(target.relative_to(STATIC.resolve())), "sha": digest}
        if target == pinned_target and input_sha and input_sha != digest and (restored or result == "pinned-url"):
            asset["pinned_input_sha256"] = input_sha
        assets.append(asset)
    # Don't cache unavailable/failed lookups: allow them to recover next build.
    if assets and not any(word in result for word in ("failed", "unavailable", "fallback")):
        entry.write_text(json.dumps({"processed": processed, "assets": assets}))
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="Replace existing news images too")
    parser.add_argument("--cache-dir", type=Path, default=ROOT / ".cache" / "news-images")
    args = parser.parse_args()

    api_key = os.getenv("PEXELS_API_KEY", "").strip()
    changed = 0
    for pillar in ("health", "wealth", "happiness", "sport"):
        directory = CONTENT / pillar
        if not directory.exists():
            continue
        for path in sorted(directory.glob("*.md")):
            result = process_cached(path, api_key, args.cache_dir, args.force)
            if not result.startswith("skip:"):
                changed += 1
                print(f"{path}: {result}")
    print(f"News image pipeline changed {changed} article(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
