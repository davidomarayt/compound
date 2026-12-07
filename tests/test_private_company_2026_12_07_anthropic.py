"""Source/metadata regression for the 7 December ANT Nasdaq-100 article."""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_anthropic_nasdaq_100_article():
    source = (ROOT / "content/wealth/anthropic-nasdaq-100-inclusion-float-cap.md").read_text()
    _, front, body = source.split("---", 2)
    meta = yaml.safe_load(front)
    assert meta["canonical_path"] == "/news/anthropic-nasdaq-100-inclusion-float-cap/"
    assert {"stock-ant", "company-anthropic"} <= set(meta["tags"])
    assert meta["require_pinned_hero"] is True
    assert meta["hero_image_source"] == "https://commons.wikimedia.org/wiki/File:Nasdaq_Tower_May_2026.jpg"
    assert "12 May 2026" in meta["hero_image_alt"]
    assert meta["editorial_review_status"] == "pending"
    assert meta["social"]["enabled"] is False
    assert "/stocks/ant/" in body
    assert "privately held" not in body.lower()
    listed = 7_730_103_996
    assert round(1_127_000_000 / listed * 100, 1) == 14.6
    assert round(1_442_000_000 / listed * 100, 1) == 18.7
    assert round(3 * 1_442_000_000 / listed * 100, 1) == 56.0
    assert round(listed / 3 / 1e9, 3) == 2.577
