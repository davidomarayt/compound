#!/usr/bin/env python3
"""Branded data cover (headline + one key figure) for when no good, recent photo exists.

  python scripts/graphic_cover.py <slug> --figure "€160" --label "a year, TV licence" \
      --headline "Who pays and who gets it free" [--kicker "IRELAND 2027"]

Writes compound/site/static/images/covers/<slug>.jpg (1600x900) and prints the front
matter. Typographic only: no drawn people, no AI art. The figure MUST be sourced in the
article. Photos are still preferred (scripts/cover_photo.py).
"""
import argparse, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "compound" / "site" / "static" / "images" / "covers"
W, H = 1600, 900


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for p in (f"/usr/share/fonts/truetype/dejavu/{name}", name):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug"); ap.add_argument("--figure", required=True)
    ap.add_argument("--label", required=True); ap.add_argument("--headline", required=True)
    ap.add_argument("--kicker", default="COMPOUND.IE EXPLAINER")
    ap.add_argument("--alt")
    a = ap.parse_args()
    im = Image.new("RGB", (W, H), "#0c2133")
    d = ImageDraw.Draw(im)
    d.ellipse((-340, -430, 630, 390), fill="#14394b")
    d.ellipse((1100, 380, 2050, 1250), fill="#122e40")
    d.rounded_rectangle((60, 48, 1540, 850), radius=38, outline="#416070", width=2)
    d.text((110, 110), a.kicker.upper(), font=font(30, True), fill="#cfe9df")
    size = 300 if len(a.figure) <= 6 else 220 if len(a.figure) <= 9 else 150
    d.text((105, 230), a.figure, font=font(size, True), fill="#ffffff")
    d.text((115, 230 + int(size * 1.2)), a.label, font=font(42), fill="#b3cdd3")
    y = 700
    for line in textwrap.wrap(a.headline, 48)[:2]:
        d.text((115, y), line, font=font(40, True), fill="#e2eceb"); y += 54
    d.text((1490, 110), "COMPOUND.IE", font=font(29, True), fill="#e2eceb", anchor="ra")
    OUT.mkdir(parents=True, exist_ok=True)
    im.save(OUT / f"{a.slug}.jpg", "JPEG", quality=88)
    rel = f"/static/images/covers/{a.slug}.jpg"
    alt = (a.alt or f"Compound.ie graphic: {a.figure} {a.label}").replace('"', "'")
    print(f'''image: {rel}
social_image: {rel}
image_alt: "{alt}"
image_credit: "Graphic: Compound.ie"
image_source: "https://compound.ie"
require_pinned_hero: true''')


if __name__ == "__main__":
    main()
