"""Sport is a finance category, not a duplicate news archive."""
import json
from datetime import date

from compound.site.build import Article, build_site, load_articles, select_sport_articles
from compound.site.sport import SPORT_CATEGORIES, sport_article_url


def test_sport_selection_preserves_canonicals():
    def article(slug, pillar, day, tags=(), canonical_path=""):
        return Article(title=slug, slug=slug, pillar=pillar, date=date(2026, 12, day),
                       summary="Example", body_html="<p>Example</p>", tags=list(tags),
                       canonical_path=canonical_path)

    older = article("club-accounts", "wealth", 1, ("news", "football-finance"),
                    "/news/club-accounts/")
    newer = article("club-funding", "sport", 3)
    unrelated = article("sport-rules", "happiness", 4, ("sport",))
    other_news = article("other-news", "wealth", 5, ("news",))
    assert select_sport_articles([older, unrelated, other_news, newer]) == [newer, older]
    assert newer.url == "/sport/club-funding/"
    assert newer.pillar_label == "Sport"
    assert older.url == "/news/club-accounts/"


def test_sport_hub_build_navigation_sitemap_and_search(settings):
    sport = settings.content_dir / "sport"
    sport.mkdir()
    (sport / "club-funding.md").write_text(
        "---\ntitle: Club Funding Guide\npillar: sport\ndate: 2026-12-01\n"
        "summary: Example financial guide.\nsport_category: gaa\ntags: [sport-finance, gaa]\n---\n"
        "How club funding works.\n", encoding="utf-8")
    wealth = settings.content_dir / "wealth"
    wealth.mkdir(exist_ok=True)
    (wealth / "club-accounts.md").write_text(
        "---\ntitle: Club Accounts Report\npillar: wealth\ndate: 2026-12-02\n"
        "canonical_path: /news/club-accounts/\nsummary: Example report.\n"
        "tags: [news, football-finance]\nimage: /static/images/home-wealth.webp\nimage_alt: Example football finance test cover.\n"
        "---\nExample accounts.\n", encoding="utf-8")
    assert len(select_sport_articles(load_articles(settings.content_dir))) == 2

    build_site(settings)
    out = settings.public_dir
    hub = (out / "sport/index.html").read_text(encoding="utf-8")
    assert '<link rel="canonical" href="https://example.test/sport/">' in hub
    assert 'href="/sport/" class="nav-wealth" aria-current="page"' in hub
    assert 'href="/sport/gaa/club-funding/"' in hub
    assert 'href="/news/club-accounts/"' in hub
    assert "CollectionPage" in hub and "BreadcrumbList" in hub
    assert hub.count("<h1>") == 1
    # Visual layout: photo-led lead story and sport tiles, with a large social image.
    assert 'class="sport-lead"' in hub and hub.count('<a class="sport-tile') == len(SPORT_CATEGORIES)
    assert '<meta property="og:image" content="https://example.test/static/images/home-wealth.webp">' in hub
    gaa = (out / "sport/gaa/index.html").read_text(encoding="utf-8")
    assert 'class="sport-lead"' not in gaa and 'sport-tile-grid-compact' in gaa
    assert '<meta name="twitter:card" content="summary">' in gaa
    assert (out / "sport/gaa/club-funding/index.html").is_file()
    assert (out / "news/club-accounts/index.html").is_file()
    assert not (out / "sport/club-accounts/index.html").exists()
    assert 'href="/sport/"' in (out / "index.html").read_text(encoding="utf-8")
    sitemap = (out / "sitemap.xml").read_text(encoding="utf-8")
    assert sitemap.count("<loc>https://example.test/sport/</loc>") == 1
    assert "<loc>https://example.test/sport/gaa/club-funding/</loc>" in sitemap
    search = json.loads((out / "search.json").read_text(encoding="utf-8"))
    assert any(row["url"] == "/sport/" and row["pillar"] == "Sport" for row in search)
    assert any(row["url"] == "/sport/gaa/club-funding/" for row in search)

    for category in SPORT_CATEGORIES:
        route = f'/sport/{category["slug"]}/'
        page = (out / route.strip("/") / "index.html").read_text(encoding="utf-8")
        assert f'href="{route}"' in hub
        assert f'<link rel="canonical" href="https://example.test{route}">' in page
        assert category["headline"] in page
        assert f'<h1>{category["title"]}</h1>' in page
        assert not category["title"].lower().endswith(" finance")
        assert f'<strong>{category["title"]}</strong>' in hub
        assert f'href="{route}" aria-current="page"' in page
        assert "CollectionPage" in page and "BreadcrumbList" in page
        assert page.count("<h1>") == 1
        assert any(row["url"] == route for row in search)
        if category["slug"] in ("football", "gaa"):
            assert f"<loc>https://example.test{route}</loc>" in sitemap
            assert 'content="noindex,follow"' not in page
        else:
            assert f"<loc>https://example.test{route}</loc>" not in sitemap
            assert 'content="noindex,follow"' in page
    football = (out / "sport/football/index.html").read_text(encoding="utf-8")
    gaa = (out / "sport/gaa/index.html").read_text(encoding="utf-8")
    assert 'href="/news/club-accounts/"' in football
    assert 'href="/sport/gaa/club-funding/"' in gaa
    assert 'href="/news/club-accounts/"' not in gaa
    assert 'href="/sport/gaa/club-funding/"' not in football
    article = (out / "sport/gaa/club-funding/index.html").read_text(encoding="utf-8")
    assert 'href="/sport/gaa/"' in article
    assert 'https://example.test/sport/gaa/' in article


def test_nested_routes_preserve_explicit_and_legacy_canonicals():
    import pytest
    assert sport_article_url("sport", "old-guide") == "/sport/old-guide/"
    assert sport_article_url("sport", "new-guide", sport_category="football") == "/sport/football/new-guide/"
    assert sport_article_url("wealth", "old-news", "/news/old-news/", "football") == "/news/old-news/"
    with pytest.raises(ValueError):
        sport_article_url("sport", "bad", sport_category="invalid")
