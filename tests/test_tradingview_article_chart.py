from compound.site.tradingview import insert_mid_article, render_tradingview_panel


def test_article_chart_has_disclosed_affiliate_button_and_organic_widget_links():
    html = render_tradingview_panel("NVDA", "Nvidia", "compact", "article")
    assert "Nvidia share price" in html and "SEC" not in html
    assert 'class="compound-tv-affiliate-button" href="https://www.tradingview.com/symbols/NVDA/?aff_id=1177835"' in html
    assert 'rel="sponsored noopener"' in html and "may earn a commission" in html
    # Partner rule 1.11: no referral link inside the widget container itself.
    widget = html.split('<div class="tradingview-widget-container">')[1].split("</div></div>")[0]
    assert "aff_id" not in widget


def test_chart_goes_mid_article_and_skips_short_pieces():
    body = "".join(f"<p>{'word ' * 40}{i}</p>" for i in range(10))
    out = insert_mid_article(body, "<section>CHART</section>")
    assert out.count("CHART") == 1
    assert out.index("CHART") > out.index("2</p>") and out.index("CHART") < out.index("7</p>")
    assert insert_mid_article("<p>a</p><p>b</p>", "<section>X</section>") == "<p>a</p><p>b</p>"


def test_article_chart_heading_stays_out_of_table_of_contents():
    html = render_tradingview_panel("NVDA", "Nvidia", "compact", "article")
    assert "<h2" not in html and "compound-tv-in-article" in html


def test_editorial_chart_symbol_title_and_range():
    from compound.site.tradingview import render_tradingview_panel
    html = render_tradingview_panel(
        "ECONOMICS:EUINTR", "ECB main refinancing rate", "compact", "article",
        title="ECB main refinancing rate", time_range="60m",
    )
    assert 'data-tv-symbol="ECONOMICS:EUINTR"' in html
    assert 'data-tv-range="60m"' in html
    assert "ECB main refinancing rate" in html
    assert "ECONOMICS-EUINTR" in html


def test_editorial_chart_rejects_bad_range_and_symbol():
    from compound.site.tradingview import render_tradingview_panel
    assert 'data-tv-range' not in render_tradingview_panel("AAPL", "Apple", "compact", "article", time_range="1y;alert(1)")
    assert render_tradingview_panel("<script>", "x", "compact", "article") == ""
