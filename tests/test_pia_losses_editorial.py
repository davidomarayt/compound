"""Editorial checks for the 1 December 2026 article on PIA losses.

The article explains proposed sections 747P(1)(b) (no loss relief) and
747Q(10)(b) (no set-off against investment account tax) of Finance (No. 2)
Bill 2026 as passed by the Dáil. It must not present them as enacted law.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = "/wealth/pia-losses-falling-markets-ireland/"
ARTICLE = ROOT / "content/wealth/pia-losses-falling-markets-ireland.md"


def charge(average):
    return round(0.01 * max(0, average - 50_000), 2)


def test_losses_article_status_and_image_metadata_are_truthful():
    text = ARTICLE.read_text(encoding="utf-8")
    assert "slug: pia-losses-falling-markets-ireland" in text
    assert "research_review_pending: true" in text
    assert "require_pinned_hero: true" in text
    assert "hero_image_source: https://commons.wikimedia.org/wiki/File:" in text
    assert "CC0 1.0" in text
    assert "Archival photograph from 23 April 2010" in text
    assert "these are proposed rules" in text
    assert "The Seanad stages and signing into law are still to come" in text
    assert "ver_b/b98b26d.pdf" in text
    for cite in ["747P(1)(b)", "747Q(10)(b)", "747N"]:
        assert cite in text


def test_losses_examples_arithmetic():
    # Example 1: steady fall 100,000 -> 80,000, average about 90,000.
    assert (100_000 + 80_000) / 2 == 90_000
    assert charge(90_000) == 400
    assert charge(100_000) - charge(90_000) == 100
    # Example 2: outside a PIA, 31% CGT after the €1,270 exemption.
    assert 20_000 - 8_000 == 12_000
    assert round(0.31 * (8_000 - 1_270), 2) == 2_086.30
    # Example 3
    assert charge(27_000) == 0
    text = ARTICLE.read_text(encoding="utf-8")
    for phrase in ["**€400**", "**€12,000**", "**€2,086.30**", "**€0**", "31% × €6,730"]:
        assert phrase in text


def test_losses_article_is_linked_from_pia_pages():
    text = ARTICLE.read_text(encoding="utf-8")
    for destination in ["/pia-calculator/", "/wealth/personal-investment-account-ireland/",
                        "/pia/#pia-launch-tracker", "/pia/providers/", "/pia/vs-ordinary-investing/"]:
        assert destination in text
    for path in [
        "compound/site/templates/pia_centre.html",
        "content/wealth/personal-investment-account-ireland.md",
        "content/tool-guides/pia-calculator.md",
    ]:
        assert URL in (ROOT / path).read_text(encoding="utf-8")
