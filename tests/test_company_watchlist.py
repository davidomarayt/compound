"""Global stocks and private research watchlist: page types, links and SEO."""
import json
import re
from pathlib import Path
import pytest

from compound.site.build import build_site
from compound.site.tradingview import render_tradingview_panel


def _breadcrumb_items(html):
    """Extract and parse the JSON-LD BreadcrumbList from built production-style HTML."""
    scripts = re.findall(
        r'<script type="application/ld[+]json">(.*?)</script>', html, flags=re.DOTALL
    )
    matches = [json.loads(script) for script in scripts if '"BreadcrumbList"' in script]
    assert len(matches) == 1, "Exactly one BreadcrumbList is required per directory/profile"
    assert matches[0]["@context"] == "https://schema.org"
    assert matches[0]["@type"] == "BreadcrumbList"
    return matches[0]["itemListElement"]


def test_watchlist_registry_covers_requested_companies():
    root = Path(__file__).parents[1]
    data = json.loads((root / "content" / "company-watchlist.json").read_text())
    assert len(data["listed"]) == 11
    assert len(data["private"]) == 12
    assert {c["slug"] for c in data["listed"]} == {
        "spcx", "ant", "tsm", "asml", "005930-ks", "tm", "0700-hk",
        "1211-hk", "7974-t", "nvo", "mc-pa"
    }
    assert {c["slug"] for c in data["private"]} == {
        "openai", "bytedance", "databricks", "stripe",
        "revolut", "blue-origin", "anduril", "neuralink", "epic-games",
        "valve", "canva", "lego"
    }


def test_global_listed_and_private_pages_are_correctly_linked_and_gated(settings):
    listed = {
        "slug": "spcx", "name": "SpaceX", "ticker": "SPCX", "exchange": "Nasdaq",
        "market": "United States", "sector": "Aerospace",
        "summary": "Space launch and satellite connectivity.",
        "source": "https://example.test/spcx-listing",
        "tv_symbol": "NASDAQ:SPCX"
    }
    korean = {
        "slug": "005930-ks", "name": "Samsung Electronics",
        "ticker": "005930", "exchange": "KRX", "market": "South Korea",
        "sector": "Semiconductors", "summary": "Chips and phones.",
        "source": "https://example.test/krx",
        "tv_symbol": "KRX:005930"
    }
    private = {
        "slug": "openai", "name": "OpenAI", "sector": "AI",
        "summary": "AI research and products.", "website": "https://openai.com/"
    }
    private2 = {
        "slug": "canva", "name": "Canva", "sector": "Design software",
        "summary": "Visual design tools.", "website": "https://www.canva.com/"
    }
    (settings.content_dir / "company-watchlist.json").write_text(json.dumps({
        "checked": "2026-10-10", "listed": [listed, korean],
        "private": [private, private2]
    }), encoding="utf-8")
    wealth = settings.content_dir / "wealth"
    wealth.mkdir(parents=True, exist_ok=True)
    (wealth / "space-analysis.md").write_text("""---
title: SpaceX original research
slug: space-analysis
pillar: wealth
date: 2026-10-10
summary: Original notes about SpaceX.
tags: [stock-spcx, company-research]
---
Primary-source analysis of SpaceX.
""", encoding="utf-8")
    (wealth / "spcx-earnings-fy2026-q3.md").write_text("""---
title: SpaceX filing-backed SEC report
slug: spcx-earnings-fy2026-q3
pillar: wealth
canonical_path: /wealth/earnings/spcx-earnings-fy2026-q3/
date: 2026-10-10
tags: [earnings, automated-earnings, spcx]
summary: Verified financial statement from a hypothetical test fixture.
sources:
  - title: SEC test filing
    url: https://www.sec.gov/Archives/edgar/data/123/000000000126000123/form10q.htm
---
SEC filing report test content.
""", encoding="utf-8")
    (wealth / "openai-analysis.md").write_text("""---
title: OpenAI original research
slug: openai-analysis
pillar: wealth
date: 2026-10-10
summary: Original notes about OpenAI.
tags: [company-openai, company-research]
---
Primary-source analysis of OpenAI.
""", encoding="utf-8")
    # Test publisher advertising for covered profiles independently of editorial review.
    (settings.content_dir / "site.yml").write_text(
        "adsense:\n  client: ca-pub-1234567890123456\n", encoding="utf-8"
    )
    build_site(settings)
    root = settings.public_dir
    stocks = (root / "stocks/index.html").read_text(encoding="utf-8")
    companies = (root / "companies/index.html").read_text(encoding="utf-8")
    spcx = (root / "stocks/spcx/index.html").read_text(encoding="utf-8")
    samsung = (root / "stocks/005930-ks/index.html").read_text(encoding="utf-8")
    openai = (root / "companies/openai/index.html").read_text(encoding="utf-8")
    canva = (root / "companies/canva/index.html").read_text(encoding="utf-8")
    stock_article = (root / "wealth/space-analysis/index.html").read_text(encoding="utf-8")
    private_article = (root / "wealth/openai-analysis/index.html").read_text(encoding="utf-8")
    sitemap = (root / "sitemap.xml").read_text(encoding="utf-8")
    search = json.loads((root / "search.json").read_text(encoding="utf-8"))

    assert "Global companies to watch" not in stocks
    assert "S&amp;P 500" not in stocks
    assert "Showing 2 of 2 companies" in stocks
    assert stocks.count("data-earnings-row") == 2
    assert stocks.index('href="/stocks/005930-ks/"') < stocks.index('href="/stocks/spcx/"')
    assert 'data-sector="Semiconductors"' in stocks
    assert '<option value="Semiconductors">' in stocks
    assert 'href="/stocks/spcx/"' in stocks
    assert 'href="/stocks/005930-ks/"' in stocks
    assert 'href="/companies/"' in stocks
    assert 'href="/companies/openai/"' in companies
    # Private-company hub should have shareable metadata and an accessible breadcrumb.
    assert '<link rel="canonical" href="https://example.test/companies/">' in companies
    assert '<meta property="og:type" content="website">' in companies
    assert '<meta property="og:title" content="Private Companies — Research Directory | Compound">' in companies
    assert '<meta property="og:url" content="https://example.test/companies/">' in companies
    assert 'property="og:description"' in companies
    assert '<nav class="earnings-crumb" aria-label="Breadcrumb">' in companies
    assert '<span aria-current="page">Private companies</span>' in companies
    assert _breadcrumb_items(companies) == [
        {"@type": "ListItem", "position": 1, "name": "Compound", "item": "https://example.test/"},
        {"@type": "ListItem", "position": 2, "name": "Stocks", "item": "https://example.test/stocks/"},
        {"@type": "ListItem", "position": 3, "name": "Private companies", "item": "https://example.test/companies/"},
    ]
    assert 'href="/companies/canva/"' in companies
    assert 'data-tv-symbol="NASDAQ:SPCX"' in spcx
    assert "SpaceX original research" in spcx
    # An unverified legacy fixture must not be shown as a new earnings article.
    assert "SpaceX filing-backed SEC report" not in spcx
    assert "Awaiting a verified filing" in spcx
    legacy=(root / "wealth/earnings/spcx-earnings-fy2026-q3/index.html").read_text()
    assert 'http-equiv="refresh"' in legacy
    assert 'https://example.test/stocks/spcx/' in legacy
    assert 'name="robots" content="noindex,follow"' not in spcx
    assert 'data-tv-symbol="KRX:005930"' in samsung
    assert 'name="robots" content="noindex,follow"' not in samsung
    assert "OpenAI original research" in openai
    assert "Privately held" in openai
    assert "tradingview-widget" not in openai
    # Profile-level metadata matches each canonical URL and the profile's own summary.
    for slug, html, name, summary in (
        ("openai", openai, "OpenAI", "AI research and products."),
        ("canva", canva, "Canva", "Visual design tools."),
    ):
        assert f'<link rel="canonical" href="https://example.test/companies/{slug}/">' in html
        assert '<meta property="og:type" content="website">' in html
        assert f'<meta property="og:title" content="{name} — Private Company Research | Compound">' in html
        assert f'<meta property="og:description" content="{summary}">' in html
        assert f'<meta property="og:url" content="https://example.test/companies/{slug}/">' in html
        assert '<nav class="earnings-crumb" aria-label="Breadcrumb">' in html
        assert f'<span aria-current="page">{name}</span>' in html
        assert _breadcrumb_items(html) == [
            {"@type": "ListItem", "position": 1, "name": "Compound", "item": "https://example.test/"},
            {"@type": "ListItem", "position": 2, "name": "Private companies", "item": "https://example.test/companies/"},
            {"@type": "ListItem", "position": 3, "name": name, "item": f"https://example.test/companies/{slug}/"},
        ]
    # Existing indexed/unindexed status and standard ads are controlled by genuine coverage,
    # not a fabricated human-review flag. These are rendered HTML assertions.
    assert 'name="robots" content="noindex,follow"' not in openai
    assert "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1234567890123456" in openai
    assert 'name="robots" content="noindex,follow"' in canva
    assert "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1234567890123456" not in canva
    assert 'href="/stocks/spcx/"' in stock_article
    assert 'href="/companies/openai/"' in private_article
    assert "OpenAI company news and research" in private_article
    assert '<loc>https://example.test/stocks/spcx/</loc>' in sitemap
    assert '<loc>https://example.test/companies/openai/</loc>' in sitemap
    assert '<loc>https://example.test/companies/</loc>' in sitemap
    assert '<loc>https://example.test/stocks/005930-ks/</loc>' in sitemap
    assert '<loc>https://example.test/companies/canva/</loc>' not in sitemap
    assert any(x["url"] == "/companies/" for x in search)
    assert any(x["url"] == "/stocks/spcx/" for x in search)
    assert all(x["url"] != "/stocks/005930-ks/" for x in search)
    assert all(x["url"] != "/companies/canva/" for x in search)


def test_tradingview_accepts_exchange_qualified_tickers_and_rejects_injection():
    assert 'data-tv-symbol="NASDAQ:SPCX"' in render_tradingview_panel("NASDAQ:SPCX")
    assert 'data-tv-symbol="KRX:005930"' in render_tradingview_panel("KRX:005930")
    assert 'https://www.tradingview.com/symbols/KRX-005930/' in render_tradingview_panel("KRX:005930")
    assert render_tradingview_panel('NYSE:TSM"><script>') == ""


def test_watchlist_rejects_collisions_with_sp500_tickers(settings):
    (settings.content_dir / "earnings-sp500.json").write_text(json.dumps({
        "members": [{"cik":320193,"name":"Apple","sector":"IT",
                     "symbol":"AAPL","symbols":["AAPL"],"active": True}],
        "company_count":1,"security_count":1,"checked":"2026-10-10","source":"https://example.test"
    }), encoding="utf-8")
    (settings.content_dir / "company-watchlist.json").write_text(json.dumps({
        "listed": [{"slug": "aapl", "name": "Another Apple"}], "private": []
    }), encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate company slug"):
        build_site(settings)

def test_anthropic_listing_preserves_legacy_company_route_and_research(settings):
    """An IPO must not strand canonical pre-IPO links or discard historical coverage."""
    listed = {
        "slug": "ant", "name": "Anthropic", "ticker": "ANT",
        "exchange": "Nasdaq", "market": "United States",
        "sector": "Artificial intelligence",
        "summary": "Nasdaq-listed since 19 November 2026.",
        "source": "https://www.nasdaq.com/newsroom/anthropic-marks-ipo-at-nasdaq",
        "tv_symbol": "NASDAQ:ANT", "historical_private_slug": "anthropic",
    }
    (settings.content_dir / "company-watchlist.json").write_text(
        json.dumps({"checked": "2026-11-20", "listed": [listed], "private": []}),
        encoding="utf-8",
    )
    wealth = settings.content_dir / "wealth"
    wealth.mkdir(parents=True, exist_ok=True)
    (wealth / "anthropic-legacy-analysis.md").write_text("""---
title: Anthropic before the IPO
slug: anthropic-legacy-analysis
pillar: wealth
date: 2026-10-10
summary: Original pre-IPO research.
tags: [company-anthropic, company-research]
---
Research based on pre-IPO disclosures.
""", encoding="utf-8")
    build_site(settings)
    stock = (settings.public_dir / "stocks/ant/index.html").read_text(encoding="utf-8")
    previous = (settings.public_dir / "companies/anthropic/index.html").read_text(encoding="utf-8")
    index = (settings.public_dir / "companies/index.html").read_text(encoding="utf-8")
    sitemap = (settings.public_dir / "sitemap.xml").read_text(encoding="utf-8")
    assert "Anthropic before the IPO" in stock
    assert 'href="/wealth/anthropic-legacy-analysis/"' in stock
    assert "Anthropic" not in index
    assert "http-equiv=\"refresh\"" in previous
    assert "https://example.test/stocks/ant/" in previous
    assert 'name="robots" content="noindex,follow"' in previous
    assert "<loc>https://example.test/stocks/ant/</loc>" in sitemap
    assert "<loc>https://example.test/companies/anthropic/</loc>" not in sitemap


def test_tradingview_affiliate_link_is_disclosed_and_widget_credit_stays_organic():
    html = render_tradingview_panel("AAPL", "Apple", "advanced")
    assert 'href="https://www.tradingview.com/symbols/AAPL/?aff_id=1177835"' in html
    assert 'rel="sponsored noopener"' in html
    assert "affiliate link" in html
    credit = html.split('tradingview-widget-copyright">', 1)[1].split("</div>", 1)[0]
    assert "aff_id" not in credit
