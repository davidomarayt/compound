"""Research funding tracker: data integrity and page rendering."""
import json
import re

from compound.config import load_settings
from compound.site import build
from compound.site.funding import EU_URL, HUB_URL, RI_URL, eur, funding_schema, institution_answer, load_funding


def _hub():
    settings = load_settings()
    return settings, load_funding(settings.content_dir)


def test_totals_reconcile_with_rows():
    _, hub = _hub()
    eu, ri = hub["eu"], hub["ri"]
    assert eu["total_eur"] == sum(f["ie_eur"] for f in eu["frameworks"])
    # Organisation rows are rounded individually, so allow a euro of rounding per row.
    assert abs(sum(o["total"] for o in eu["organisations"]) - eu["total_eur"]) <= len(eu["organisations"])
    assert abs(sum(a["eur"] for a in ri["awards"]) - ri["total_eur"]) <= 1
    assert all(a["eur"] >= 0 for a in ri["awards"]) and all(n["eur"] < 0 for n in ri["negatives"])
    assert len({a["id"] for a in ri["awards"]}) == len(ri["awards"])
    names = [i["name"] for i in eu["institutions"]]
    assert len(names) == len(set(names))


def test_no_personal_names_or_unsourced_data():
    settings, hub = _hub()
    raw = json.loads((settings.content_dir / "funding" / "data.json").read_text(encoding="utf-8"))
    assert set(raw["research_ireland"]["awards"][0]) == {"id", "programme", "body", "title", "start", "end", "eur"}
    assert all(s["url"].startswith("https://") and s["licence"] == "CC BY 4.0" for s in hub["sources"])


def test_money_format():
    assert eur(3_093_736_335) == "€3.09bn" and eur(377_704_601) == "€377.7m" and eur(-8_455_549) == "-€8.5m"


def test_pages_render_with_structured_data():
    settings, hub = _hub()
    env = build._env(settings)
    for url, template in ((HUB_URL, "funding_hub.html"), (EU_URL, "funding_eu.html"), (RI_URL, "funding_ri.html")):
        html = env.get_template(template).render(
            title="x", pillar="wealth", hub=hub, schema=funding_schema(hub, settings.site_base_url, url, "x"))
        assert html.count("<h1>") == 1 and f'href="{settings.site_base_url}{url}"' in html
        assert "Sources and method" in html and "CC BY 4.0" in html
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
            json.loads(block)
    hub_html = env.get_template("funding_hub.html").render(title="x", pillar="wealth", hub=hub, schema={})
    assert hub["eu"]["money"] in hub_html and "<svg" in hub_html


def test_institution_pages_render_and_reconcile():
    settings, hub = _hub()
    env = build._env(settings)
    pages = hub["institution_pages"]
    assert len(pages) >= 15 and len({p["url"] for p in pages}) == len(pages)
    for inst in pages:
        assert inst["eu_total"] == inst["fp7"] + inst["h2020"] + inst["he"] or abs(inst["eu_total"] - inst["fp7"] - inst["h2020"] - inst["he"]) <= 2
        assert all(t["eur"] <= inst["eu_total"] for t in inst["top_projects"])
        if inst["ri"]:
            assert inst["ri"]["awards"] == inst["ri_award_count"]
        html = env.get_template("funding_institution.html").render(
            title="x", pillar="wealth", hub=hub, inst=inst, answer=institution_answer(inst),
            description=institution_answer(inst, short=True),
            schema=funding_schema(hub, settings.site_base_url, inst["url"], "x", inst["faqs"]))
        assert html.count("<h1>") == 1 and "FAQPage" in html and f'{settings.site_base_url}{inst["url"]}' in html
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
            json.loads(block)
