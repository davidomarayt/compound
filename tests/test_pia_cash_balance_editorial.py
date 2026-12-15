from pathlib import Path

ARTICLE = Path(__file__).resolve().parents[1] / "content/wealth/pia-cash-balance-interest-ireland.md"


def test_pia_cash_article_uses_current_bill_and_proposed_status():
    text = ARTICLE.read_text(encoding="utf-8")
    assert "No. 98b" in text
    assert "not enacted law" in text
    assert "no interest" in text.lower()
    assert "daily market value" in text
    assert "16 December" in text
    assert "https://data.oireachtas.ie/ie/oireachtas/bill/2026/98/eng/ver_b/b98b26d.pdf" in text
    assert "https://www.revenue.ie/ga/corporate/press-office/press-releases/2026/pr-100726-irish-investment-account.aspx" in text
    assert "Zurich's 7 October 2026 Budget 2027 guide" in text
    assert "https://www.zurich.ie/blog/a-guide-to-budget-2027/" in text


def test_pia_cash_daily_average_examples_are_arithmetically_correct():
    first = (60_000 * 90 + 45_000 * 275) / 365
    second = (60_000 * 275 + 45_000 * 90) / 365
    assert round(first, 2) == 48_698.63
    assert round(second, 2) == 56_301.37
    assert round((second - 50_000) * 0.01, 2) == 63.01
    assert round((60_000 - 50_000) * 0.01, 2) == 100.00


def test_pia_cash_article_has_pinned_licensed_image_and_internal_links():
    text = ARTICLE.read_text(encoding="utf-8")
    assert "require_pinned_hero: true" in text
    assert "CC BY-SA 4.0" in text
    assert "hero_image_source:" in text
    assert "image: https://thumb.wikimedia.org/wikipedia/commons/thumb/9/9d/Euro_coins_in_wallet.jpg/1280px-Euro_coins_in_wallet.jpg" in text
    assert "social_image: https://thumb.wikimedia.org/wikipedia/commons/thumb/9/9d/Euro_coins_in_wallet.jpg/1280px-Euro_coins_in_wallet.jpg" in text
    assert "/pia-calculator/" in text
    assert "/pia/daily-valuation/" in text
    assert "/wealth/personal-investment-account-ireland/" in text


def test_pia_vs_pension_canonical_uses_current_bill_version_and_stage():
    page = ARTICLE.parents[1] / "pages" / "pia-vs-pension.md"
    text = page.read_text(encoding="utf-8")
    assert "No. 98b" in text
    assert "section 31" in text
    assert "16 December" in text
    assert "No. 98a" not in text
    assert "section 27" not in text
    assert "/wealth/pia-cash-balance-interest-ireland/" in text


def test_pia_calculator_guidance_uses_current_bill_and_discloses_cash_model_limit():
    root = ARTICLE.parents[2]
    guide = (root / "content" / "tool-guides" / "pia-calculator.md").read_text(encoding="utf-8")
    tools = (root / "content" / "tools.yml").read_text(encoding="utf-8")
    assert "No. 98b" in guide
    assert "section 31" in guide
    assert "/wealth/pia-cash-balance-interest-ireland/" in guide
    assert "as introduced" not in guide
    entry = tools.split("slug: pia-calculator", 1)[1].split("\n  - slug:", 1)[0]
    assert "updated: 2026-12-15" in entry
    assert "Dáil-passed Bill No. 98b" in entry
    assert "separate idle-cash allocation" in entry


def test_pia_daily_valuation_canonical_uses_dail_passed_bill():
    page = ARTICLE.parents[1] / "pages" / "pia-daily-valuation.md"
    text = page.read_text(encoding="utf-8")
    assert "No. 98b" in text
    assert "section 31" in text
    assert "no interest may be paid or accrue on a cash balance" in text
    assert "Bill as introduced" not in text
    assert "section 26" not in text
