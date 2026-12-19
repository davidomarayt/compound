"""Sideways-scrolling tables and charts must be reachable by keyboard (18 Dec 2026 overnight fix).

axe-core (rule scrollable-region-focusable, WCAG 2.1.1) flagged the CEO pay tables on
/people/<name>/ pages and the scenario chart on calculator pages at phone width: the
wrappers scroll horizontally but could not receive focus, so keyboard users could not
scroll to the hidden columns. Each wrapper is now a named, focusable region, matching
the existing earnings/stocks directory pattern.

19 Dec 2026 overnight follow-up: the /funding/ tracker templates use the same
.fd-table-wrap wrapper and axe flagged it on /funding/, /funding/research-ireland-awards/
and institution pages at phone width, so they are covered here too.
"""
import re
from datetime import date
from pathlib import Path

from compound.config import load_settings
from compound.site import build
from compound.site.funding import eu_project_answer, funding_schema, institution_answer, load_funding, ri_award_answer
from compound.site.people import load_people, people_schema

WRAP = re.compile(r'<div class="(fd-table-wrap|tool-chart-scroll)"([^>]*)>')


def _assert_focusable(html, where):
    found = WRAP.findall(html)
    assert found, where
    for cls, attrs in found:
        assert 'tabindex="0"' in attrs, (where, cls)
        assert 'role="region"' in attrs, (where, cls)
        label = re.search(r'aria-label="([^"]+)"', attrs)
        assert label and label.group(1).strip(), (where, cls)
    labels = [re.search(r'aria-label="([^"]+)"', a).group(1) for _, a in found]
    assert len(labels) == len(set(labels)), (where, labels)


def _people_env():
    settings = load_settings()
    hub = load_people(settings.content_dir, [], set(), set())
    hub["checked_date"] = date.fromisoformat(hub["checked"])
    env = build._env(settings)
    env.filters.update(usd=build.people_usd, usd_m=build.people_usd_m, shares=build.people_shares,
                       pct=build.people_pct, fy_label=build.people_fy_label)
    return settings, hub, env


def test_people_tables_are_focusable_named_regions():
    settings, hub, env = _people_env()
    html = env.get_template("people_hub.html").render(title="x", pillar="wealth", hub=hub,
        schema=people_schema(hub, settings.site_base_url, "/people/", "x", hub["faqs"]))
    _assert_focusable(html, "people_hub")
    pvp = hub["pvp"]
    html = env.get_template("people_pvp.html").render(title="x", pillar="wealth", hub=hub,
        schema=people_schema(hub, settings.site_base_url, pvp["url"], "x", pvp["faqs"]))
    _assert_focusable(html, "people_pvp")
    for p in hub["people"]:
        page = env.get_template("people_person.html").render(title=p["title"], pillar="wealth", hub=hub, person=p,
            schema=people_schema(hub, settings.site_base_url, p["url"], p["title"], p["faqs"], p))
        _assert_focusable(page, p["slug"])
        assert "pay by year table" in page, p["slug"]


def test_tool_chart_scroll_is_focusable_named_region():
    settings = load_settings()
    env = build._env(settings)
    template = env.get_template("tool.html")
    tools = [t for t in build.load_tools(settings.content_dir) if t["slug"] != "debt-repayment-calculator"]
    assert len(tools) > 10
    for tool in tools:
        html = template.render(title=tool["title"], tool=tool, related_tools=[], related_articles=[],
                               tool_jsonld="{}", pillar="wealth", tools_page=True)
        if "tool-chart-scroll" in html:
            _assert_focusable(html, tool["slug"])


def test_funding_tables_are_focusable_named_regions():
    settings = load_settings()
    hub = load_funding(settings.content_dir)
    env = build._env(settings)
    base = settings.site_base_url
    for tpl in ("funding_hub.html", "funding_eu.html", "funding_ri.html"):
        html = env.get_template(tpl).render(title="x", pillar="wealth", hub=hub, funding_articles=[],
                                            schema=funding_schema(hub, base, "/funding/", "x"))
        _assert_focusable(html, tpl)
    for inst in hub["institution_pages"]:
        html = env.get_template("funding_institution.html").render(
            title="x", pillar="wealth", hub=hub, inst=inst, answer=institution_answer(inst),
            description=institution_answer(inst, short=True), schema=funding_schema(hub, base, inst["url"], "x", inst["faqs"]))
        _assert_focusable(html, inst["url"])
    for kind, tpl, answer in (("eu_projects", "funding_project_eu.html", eu_project_answer),
                              ("ri_awards", "funding_project_ri.html", ri_award_answer)):
        for proj in hub[kind].values():
            html = env.get_template(tpl).render(
                title=proj["title"], pillar="wealth", hub=hub, proj=proj, answer=answer(proj),
                description=answer(proj, short=True), schema=funding_schema(hub, base, proj["url"], "x", proj["faqs"], dataset=False))
            _assert_focusable(html, proj["url"])


def test_focus_is_visible_on_scroll_regions():
    root = Path(build.__file__).resolve().parent / "static"
    assert ".fd-table-wrap:focus-visible{" in (root / "people.css").read_text()
    assert ".fd-table-wrap:focus-visible{" in (root / "funding.css").read_text()
    assert ".tool-chart-scroll:focus-visible{" in (root / "tools.css").read_text()
