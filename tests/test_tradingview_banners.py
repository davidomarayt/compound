from compound.site.tradingview import (
    banner_eligible, insert_mid_banner, render_tradingview_banner,
)


def test_banner_is_labelled_sponsored_and_links_with_sponsored_rel():
    html = render_tradingview_banner("mid", "NVDA")
    assert "Sponsored" in html and 'rel="sponsored noopener nofollow"' in html
    assert "aff_id=1177835" in html and "/symbols/NVDA/" in html
    assert "Compound.ie may earn a commission" in html


def test_end_banner_serves_leaderboard_on_wide_screens_and_square_on_phones():
    html = render_tradingview_banner("end")
    assert "tradingview-728x90.jpg" in html and "tradingview-300x250.jpg" in html
    assert "https://www.tradingview.com/?aff_id=1177835" in html


def test_invalid_position_renders_nothing():
    assert render_tradingview_banner("top") == ""


def test_only_investing_and_company_articles_qualify():
    assert banner_eligible(["stocks", "ireland"])
    assert not banner_eligible(["tax", "ireland"])
    assert not banner_eligible(["stocks"], automated_earnings=True)
    assert not banner_eligible(["company-research"], private_company=True)


def test_mid_banner_goes_between_paragraphs_and_skips_short_pieces():
    body = "".join(f"<p>{'word ' * 40}{i}</p>" for i in range(10))
    out = insert_mid_banner(body, "<aside>AD</aside>")
    assert out.count("<aside>AD</aside>") == 1
    assert out.index("<aside>AD</aside>") > out.index("<p>" + "word " * 40 + "2</p>")
    assert insert_mid_banner("<p>a</p><p>b</p>", "<aside>AD</aside>") == "<p>a</p><p>b</p>"
