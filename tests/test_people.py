"""CEO pay pages: data integrity and rendering."""
import json
import re
from datetime import date, timedelta
from types import SimpleNamespace

from compound.config import load_settings
from compound.site import build
from compound.site.people import load_people, people_schema


def _hub():
    settings = load_settings()
    return settings, load_people(settings.content_dir, [], set(), set())


def test_breakdowns_add_up_and_years_are_unique():
    settings, hub = _hub()
    assert hub["count"] >= 30
    for p in hub["people"]:
        ends = [y["fy_end"] for y in p["years"]]
        assert len(ends) == len(set(ends))
        for y in p["years"]:
            assert y["total"] >= 100_000
            if y["sct"]:
                assert abs(sum(y["sct"].values()) - y["total"]) <= 2, p["slug"]
        assert p["proxy"]["url"].startswith("https://www.sec.gov/Archives/")


def test_pages_render_with_structured_data():
    settings, hub = _hub()
    hub["checked_date"] = date.fromisoformat(hub["checked"])
    env = build._env(settings)
    env.filters.update(usd=build.people_usd, usd_m=build.people_usd_m, shares=build.people_shares, pct=build.people_pct, fy_label=build.people_fy_label)
    html = env.get_template("people_hub.html").render(title="x", pillar="wealth", hub=hub,
        schema=people_schema(hub, settings.site_base_url, "/people/", "x", hub["faqs"]))
    assert html.count("<h1>") == 1 and hub["people"][0]["name"] in html
    for p in hub["people"]:
        page = env.get_template("people_person.html").render(title=p["title"], pillar="wealth", hub=hub, person=p,
            schema=people_schema(hub, settings.site_base_url, p["url"], p["title"], p["faqs"], p))
        assert page.count("<h1>") == 1 and "FAQPage" in page and p["proxy"]["url"] in page
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
            json.loads(block)


def test_insider_data_is_traceable_and_consistent():
    settings, hub = _hub()
    withs = [p for p in hub["people"] if p["insider"]]
    assert len(withs) >= 30
    for p in withs:
        ins = p["insider"]
        for h in ins["holdings"]:
            assert h["shares"] > 0 and h["url"].startswith("https://www.sec.gov/Archives/")
        for r in ins["sales"]:
            assert r["shares"] > 0 and r["price"] > 0 and r["url"].startswith("https://www.sec.gov/Archives/")
        assert abs(ins["sold_shares"] - sum(r["shares"] for r in ins["sales"])) < 1e-6


def test_pay_vs_performance_page():
    settings, hub = _hub()
    hub["checked_date"] = date.fromisoformat(hub["checked"])
    pvp = hub["pvp"]
    assert pvp["count"] >= 30 and "<svg" in pvp["chart"]
    assert all(p["pay_change"] > 0 > p["tsr1y"] for p in pvp["pay_up_shares_down"])
    env = build._env(settings)
    env.filters.update(usd=build.people_usd, usd_m=build.people_usd_m, shares=build.people_shares, pct=build.people_pct, fy_label=build.people_fy_label)
    html = env.get_template("people_pvp.html").render(title="x", pillar="wealth", hub=hub,
        schema=people_schema(hub, settings.site_base_url, pvp["url"], "x", pvp["faqs"]))
    assert html.count("<h1>") == 1 and "FAQPage" in html
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        json.loads(block)
