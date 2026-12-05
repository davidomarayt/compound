"""Tag links must use normalised URL slugs (no spaces, lower-case) and merge variants."""
from compound.site.build import build_site, tag_slug


def test_tag_slug_normalises_spaces_and_case():
    assert tag_slug("house deposit") == "house-deposit"
    assert tag_slug("Budget 2027") == "budget-2027"
    assert tag_slug("  pension   access ") == "pension-access"
    assert tag_slug("mog.a") == "mog.a"
    assert tag_slug("first-time-buyer") == "first-time-buyer"


def test_article_tag_links_have_no_spaces_and_variants_share_one_page(settings):
    wealth = settings.content_dir / "wealth"
    wealth.mkdir(parents=True)
    (wealth / "one.md").write_text("""---
title: First deposit guide
slug: one
pillar: wealth
date: 2026-10-10
summary: One.
tags: [house deposit, Ireland]
---
Body one.
""", encoding="utf-8")
    (wealth / "two.md").write_text("""---
title: Second deposit guide
slug: two
pillar: wealth
date: 2026-10-11
summary: Two.
tags: [house-deposit, ireland]
---
Body two.
""", encoding="utf-8")
    build_site(settings)
    public = settings.public_dir
    article = (public / "wealth" / "one" / "index.html").read_text(encoding="utf-8")
    assert 'href="/tag/house-deposit/"' in article
    assert 'href="/tag/ireland/"' in article
    assert 'href="/tag/house deposit/"' not in article
    merged = (public / "tag" / "house-deposit" / "index.html").read_text(encoding="utf-8")
    assert "First deposit guide" in merged and "Second deposit guide" in merged
    legacy = (public / "tag" / "house deposit" / "index.html").read_text(encoding="utf-8")
    assert 'url=/tag/house-deposit/' in legacy and "noindex" in legacy
