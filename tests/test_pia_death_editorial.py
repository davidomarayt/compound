"""Editorial checks for the 30 November 2026 article on a PIA after a death.

The article explains proposed section 747Y (death of qualifying individual)
and the part-year rule in 747Q(2) of Finance (No. 2) Bill 2026 as passed by
the Dáil. It must not present them as enacted law.
"""
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = "/wealth/pia-death-inheritance-ireland/"
ARTICLE = ROOT / "content/wealth/pia-death-inheritance-ireland.md"


def charge(average):
    return round(0.01 * max(0, average - 50_000), 2)


def test_death_article_status_and_image_metadata_are_truthful():
    text = ARTICLE.read_text(encoding="utf-8")
    assert "slug: pia-death-inheritance-ireland" in text
    assert "research_review_pending: true" in text
    assert "require_pinned_hero: true" in text
    assert "hero_image_source: https://commons.wikimedia.org/wiki/File:" in text
    assert "CC BY-SA 2.0" in text
    assert "Archival photograph from 3 August 2018" in text
    assert "these are proposed rules" in text
    assert "The Seanad stages and signing into law are still to come" in text
    assert "ver_b/b98b26d.pdf" in text
    assert "Individual Investment Account" in text


def test_death_examples_follow_proposed_747y_and_747q():
    # Example 1: grant 2 October 2030; transition ends before first anniversary.
    start = date(2030, 10, 2)
    assert start.replace(year=2031) - timedelta(days=1) == date(2031, 10, 1)
    assert (date(2031, 1, 12) - date(2031, 1, 1)).days + 1 == 12
    assert charge(140_000) == 900
    assert charge(140_000) * 2 == 1_800
    # Example 2: grant within three years of a 1 June 2030 death.
    assert date(2032, 3, 1) < date(2033, 6, 1)
    assert charge(80_000) == 300 and charge(80_000) * 3 == 900
    # Example 3
    assert charge(30_000) == 0
    text = ARTICLE.read_text(encoding="utf-8")
    for phrase in ["**€900**", "**€1,800**", "**€300**", "**€0**", "**3 years after the death**",
                   "**one year**", "**The €50,000 deduction stays at €50,000.**", "747Y(8)", "747Q(2)"]:
        assert phrase in text


def test_death_article_is_linked_from_pia_pages():
    text = ARTICLE.read_text(encoding="utf-8")
    for destination in ["/pia-calculator/", "/wealth/personal-investment-account-ireland/",
                        "/pia/#pia-launch-tracker", "/pia/providers/", "/wealth/probate-ireland/"]:
        assert destination in text
    for path in [
        "compound/site/templates/pia_centre.html",
        "content/wealth/personal-investment-account-ireland.md",
        "content/tool-guides/pia-calculator.md",
    ]:
        assert URL in (ROOT / path).read_text(encoding="utf-8")
