"""Sport is a finance category, not a duplicate news archive."""
import json
from datetime import date

from compound.site.build import Article, build_site, load_articles, select_sport_articles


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
        "summary: Example financial guide.\ntags: [sport-finance, gaa]\n---\n"
        "How club funding works.\n", encoding="utf-8")
    wealth = settings.content_dir / "wealth"
    wealth.mkdir(exist_ok=True)
    (wealth / "club-accounts.md").write_text(
        "---\ntitle: Club Accounts Report\npillar: wealth\ndate: 2026-12-02\n"
        "canonical_path: /news/club-accounts/\nsummary: Example report.\n"
        "tags: [news, football-finance]\nimage: /static/images/home-wealth.webp\n"
        "---\nExample accounts.\n", encoding="utf-8")
    assert len(select_sport_articles(load_articles(settings.content_dir))) == 2

    build_site(settings)
    out = settings.public_dir
    hub = (out / "sport/index.html").read_text(encoding="utf-8")
    assert '<link rel="canonical" href="https://example.test/sport/">' in hub
    assert 'href="/sport/" class="nav-wealth" aria-current="page"' in hub
    assert 'href="/sport/club-funding/"' in hub
    assert 'href="/news/club-accounts/"' in hub
    assert "CollectionPage" in hub and "BreadcrumbList" in hub
    assert hub.count("<h1>") == 1
    assert (out / "sport/club-funding/index.html").is_file()
    assert (out / "news/club-accounts/index.html").is_file()
    assert not (out / "sport/club-accounts/index.html").exists()
    assert 'href="/sport/"' in (out / "index.html").read_text(encoding="utf-8")
    sitemap = (out / "sitemap.xml").read_text(encoding="utf-8")
    assert sitemap.count("<loc>https://example.test/sport/</loc>") == 1
    assert "<loc>https://example.test/sport/club-funding/</loc>" in sitemap
    search = json.loads((out / "search.json").read_text(encoding="utf-8"))
    assert any(row["url"] == "/sport/" and row["pillar"] == "Sport" for row in search)
    assert any(row["url"] == "/sport/club-funding/" for row in search)
