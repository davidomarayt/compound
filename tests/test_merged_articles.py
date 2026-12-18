"""Duplicate articles are retired with a redirect, not left as twin pages.

14 Dec 2026 cleanup: two pairs of same-day duplicates (UFC 335 payouts, Irish
Q3 wages vs inflation) were folded into one surviving article each.
"""
from pathlib import Path

import pytest

from compound.site.build import build_site, load_articles, load_merged_redirects

CONTENT = Path(__file__).parents[1] / "content"


def _write(settings, name, extra=""):
    wealth = settings.content_dir / "wealth"
    wealth.mkdir(parents=True, exist_ok=True)
    (wealth / f"{name}.md").write_text(f"""---
title: {name}
pillar: wealth
date: 2026-12-09
summary: Summary for {name}.
tags: [wages]
{extra}---
Body.
""", encoding="utf-8")


def test_merged_article_redirects_and_leaves_listings(settings):
    _write(settings, "survivor")
    _write(settings, "duplicate", 'publication_status: merged\nmerged_into: "/wealth/survivor/"\n')
    build_site(settings)
    stub = (settings.public_dir / "wealth/duplicate/index.html").read_text(encoding="utf-8")
    assert 'name="robots" content="noindex,follow"' in stub
    assert '<link rel="canonical" href="https://example.test/wealth/survivor/">' in stub
    sitemap = (settings.public_dir / "sitemap.xml").read_text(encoding="utf-8")
    assert "/wealth/survivor/" in sitemap
    assert "/wealth/duplicate/" not in sitemap


def test_merged_article_must_point_at_a_published_article(settings):
    _write(settings, "duplicate", 'publication_status: merged\nmerged_into: "/wealth/missing/"\n')
    with pytest.raises(ValueError, match="merged_into target"):
        build_site(settings)


def test_live_merges_point_at_published_articles():
    urls = {a.url for a in load_articles(CONTENT)}
    redirects = dict(load_merged_redirects(CONTENT))
    assert redirects["/sport/mma/ufc-335-total-fighter-earnings-bonuses/"] == "/sport/mma/ufc-335-fighter-payouts-oliveira-lopes/"
    assert redirects["/news/irish-wages-inflation-q3-2026/"] == "/news/ireland-pay-rise-vs-inflation-q3-2026/"
    # 18 Dec 2026: two same-day ECB rate-rise articles (news scanner + Irish money desk).
    assert redirects["/news/ecb-raises-interest-rates-december-2026/"] == "/news/ecb-raises-rates-december-2026-tracker-mortgages/"
    for old, target in redirects.items():
        assert old not in urls
        assert target in urls
