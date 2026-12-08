"""Company research without a stock profile must keep an indexable inbound link."""
import json

from compound.site.build import build_site


def _article(path, slug, title, tags, day="2026-10-01", extra=""):
    path.write_text(f"""---
title: {title}
slug: {slug}
{extra}pillar: wealth
date: {day}
summary: Research summary for {title}.
tags: {json.dumps(tags)}
---

Independent analysis with company-specific source references.
""", encoding="utf-8")


def test_stocks_hub_lists_company_research_without_a_profile(settings):
    registry = {
        "source": "https://example.test/company-register",
        "checked": "2026-10-10", "company_count": 1, "security_count": 1,
        "members": [
            {"cik": 320193, "name": "Apple Inc.", "sector": "Information Technology",
             "symbol": "AAPL", "symbols": ["AAPL"], "active": True},
        ],
    }
    (settings.content_dir / "earnings-sp500.json").write_text(json.dumps(registry), encoding="utf-8")
    wealth = settings.content_dir / "wealth"
    wealth.mkdir(parents=True, exist_ok=True)
    _article(wealth / "apple-note.md", "apple-note", "Apple profiled research note",
             ["wealth", "company-research", "aapl"])
    _article(wealth / "tanker-note.md", "tanker-note", "Tanker unprofiled research note",
             ["wealth", "stocks", "company-research", "stock-fro"], "2026-10-05")
    _article(wealth / "older-note.md", "older-note", "Older unprofiled research note",
             ["wealth", "company-research", "shop"], "2026-09-20")
    _article(wealth / "pat-example.md", "pat-example", "Who is Pat Example",
             ["wealth", "company-research", "ceo-profile"],
             extra="canonical_path: /stocks/profile/pat-example/\n")
    _article(wealth / "plain-guide.md", "plain-guide", "Plain investing guide",
             ["wealth", "stocks", "investing"])

    build_site(settings)
    directory = (settings.public_dir / "stocks/index.html").read_text(encoding="utf-8")

    assert 'id="sr-more-research"' in directory
    assert 'href="#sr-more-research"' in directory
    section = directory.split('id="sr-more-research"', 1)[1].split("</section>", 1)[0]
    assert 'href="/wealth/tanker-note/"' in section
    assert 'href="/wealth/older-note/"' in section
    # Newest first.
    assert section.index("tanker-note") < section.index("older-note")
    # Profiled research is reached from its stock page; guides are not research.
    assert "apple-note" not in section
    assert "plain-guide" not in section
    assert "pat-example" not in section
    assert 'name="robots" content="noindex' not in directory


def test_stocks_hub_omits_section_when_all_research_is_profiled(settings):
    build_site(settings)
    directory = (settings.public_dir / "stocks/index.html").read_text(encoding="utf-8")
    assert 'id="sr-more-research"' not in directory
    assert 'href="#sr-more-research"' not in directory
