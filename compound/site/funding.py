"""Irish research funding hub: loads content/funding/data.json into hub and browse pages.

The data file is generated from official open datasets by scripts/build_funding_data.py.
Nothing here estimates a figure: unknown amounts stay unknown and are counted separately.
"""
from __future__ import annotations

import json
from datetime import date
from html import escape

HUB_URL = "/funding/"
EU_URL = "/funding/eu-research-funding/"
RI_URL = "/funding/research-ireland-awards/"
INST_URL = "/funding/institutions/"
FW_KEYS = ("fp7", "h2020", "he")
SHORT = {"ucd": "UCD", "tcd": "TCD", "ucc": "UCC", "ul": "UL", "dcu": "DCU", "mtu": "MTU", "tus": "TUS", "atu": "ATU",
         "setu": "SETU", "dkit": "DkIT", "mic": "MIC", "dias": "DIAS"}
ORDINALS = {1: "largest", 2: "second largest", 3: "third largest", 4: "fourth largest", 5: "fifth largest",
            6: "sixth largest", 7: "seventh largest", 8: "eighth largest", 9: "ninth largest", 10: "tenth largest"}


def _ordinal(n: int) -> str:
    if n in ORDINALS:
        return ORDINALS[n]
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix} largest"


def _slug(name: str) -> str:
    import re
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def institution_faqs(i: dict, checked: str) -> list[tuple[str, str]]:
    name = i["name"]
    faqs = []
    if i["eu_total"]:
        faqs.append((f"How much EU research funding has {name} received?",
                     f"At least {i['money']} since 2007 across FP7, Horizon 2020 and Horizon Europe, from {i['n']} project participations. "
                     + (f"That makes it the {i['rank_text']} Irish recipient in the CORDIS data." if i["rank_text"] else "")))
        best = max(i["parts"], key=lambda p: p["eur"])
        faqs.append((f"Which EU programme has given {name} the most?",
                     f"{best['label']}, with {best['money']}. Horizon Europe runs to 2027, so its total is still rising."))
    if i["ri"]:
        faqs.append((f"How much has Research Ireland committed to {name}?",
                     f"{i['ri']['money']} across {i['ri']['awards']} awards published since Research Ireland was founded in 2024. "
                     "These are commitments over the life of each award, not payments made."))
    if i["top_projects"]:
        t = i["top_projects"][0]
        faqs.append((f"What is {name}'s largest EU research grant?",
                     f"{t['acronym']} ({t['programme']}), where its own EU contribution is {t['money']}. "
                     "That is the institution's share, not the whole project budget."))
    faqs.append(("Where do these figures come from?",
                 "From official open data published by CORDIS (the EU's research database), Research Ireland and the Department of "
                 f"Agriculture, Food and the Marine, reused under CC BY 4.0. Last checked {checked}."))
    return faqs


def hub_faqs(hub: dict) -> list[tuple[str, str]]:
    eu, ri = hub["eu"], hub["ri"]
    top, second = eu["institutions"][0], eu["institutions"][1]
    he = eu["frameworks"][2]
    return [
        ("Which Irish university gets the most research funding from the EU?",
         f"{top['name']}, with at least {top['money']} since 2007, followed by {second['name']} with {second['money']}."),
        ("How much EU research funding does Ireland get?",
         f"Irish organisations have been awarded at least {eu['money']} since 2007. Under Horizon Europe so far it is {he['money']}, "
         f"which is {he['ie_share_pct']}% of all participant funding in the CORDIS data."),
        ("How much does Research Ireland give out?",
         f"Research Ireland has published {len(ri['awards']):,} awards worth {ri['money']} in commitments since it was founded in 2024. "
         f"The median award is {ri['median']}."),
        ("How much is a Research Ireland PhD scholarship worth?",
         "The published award is the total commitment over the life of the scholarship, including fees and research costs as well as the stipend. "
         "It is not the amount the student receives. Each award is listed on the Research Ireland awards page."),
        ("Is this money that has been paid?",
         "Not necessarily. EU figures are each participant's EU contribution as published by CORDIS, and Research Ireland figures are commitments. "
         "Neither is a record of payments made."),
    ]


SOURCES = [
    {"key": "cordis", "title": "CORDIS EU research projects: FP7, Horizon 2020 and Horizon Europe datasets",
     "publisher": "Publications Office of the European Union", "url": "https://cordis.europa.eu/projects",
     "licence": "CC BY 4.0", "licence_url": "https://cordis.europa.eu/about/legal",
     "note": "Bulk CSV files. Source files last updated by CORDIS on 4 December 2026."},
    {"key": "ri", "title": "Research Ireland grant commitments to January 2026",
     "publisher": "Research Ireland", "url": "https://www.researchireland.ie/about-us/governance-policies/open-data/",
     "licence": "CC BY 4.0", "licence_url": "https://www.researchireland.ie/about-us/governance-policies/open-data/",
     "note": "Open Data file published 9 April 2026. Covers awards since Research Ireland was founded in 2024."},
    {"key": "dafm", "title": "Department of Agriculture, Food and the Marine National Project Funding Awards",
     "publisher": "Department of Agriculture, Food and the Marine",
     "url": "https://data.gov.ie/dataset/department-of-agriculture-food-and-the-marine-national-project-funding-awards",
     "licence": "CC BY 4.0", "licence_url": "https://data.gov.ie/dataset/department-of-agriculture-food-and-the-marine-national-project-funding-awards",
     "note": "File dated 19 May 2022. Covers call years 2010 to 2019."},
]


def eur(value: float) -> str:
    """Compact euro amount: €3.09bn, €377.7m, €645,734."""
    sign = "-" if value < 0 else ""
    v = abs(value)
    if v >= 1_000_000_000:
        return f"{sign}€{v / 1_000_000_000:.2f}bn"
    if v >= 1_000_000:
        return f"{sign}€{v / 1_000_000:.1f}m"
    return f"{sign}€{v:,.0f}"


def eur_full(value: float) -> str:
    return ("-" if value < 0 else "") + f"€{abs(value):,.0f}"


def _nice_step(raw: float) -> float:
    mag = 10 ** (len(str(int(raw))) - 1)
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag:
            return m * mag
    return 10 * mag


def line_chart(points: list[dict], title: str, uid: str) -> str:
    """Server-rendered SVG line chart of euro amounts by year. Works without JavaScript."""
    w, h, left, right, top, bottom = 720, 320, 58, 22, 26, 38
    step = _nice_step(max(p["eur"] for p in points) / 4)
    mx = step * (int(max(p["eur"] for p in points) / step) + 1)
    iw, ih, n = w - left - right, h - top - bottom, len(points)
    xs = [left + iw * i / (n - 1) for i in range(n)]
    y = lambda v: top + ih * (1 - v / mx)
    out = [f'<svg class="fd-line" viewBox="0 0 {w} {h}" role="img" aria-labelledby="{uid}-t {uid}-d">',
           f'<title id="{uid}-t">{escape(title)}</title>',
           f'<desc id="{uid}-d">' + "; ".join(f'{p["year"]}: {eur(p["eur"])}' for p in points) + ".</desc>"]
    for k in range(int(mx / step) + 1):
        tv = step * k
        out.append(f'<line x1="{left}" x2="{w - right}" y1="{y(tv):.1f}" y2="{y(tv):.1f}" class="fd-grid"/>'
                   f'<text x="{left - 8}" y="{y(tv) + 4:.1f}" text-anchor="end" class="fd-axis">{"€0" if not tv else eur(tv).replace(".0m", "m")}</text>')
    pts = " ".join(f"{x:.1f},{y(p['eur']):.1f}" for x, p in zip(xs, points))
    out.append(f'<polygon points="{xs[0]:.1f},{top + ih:.1f} {pts} {xs[-1]:.1f},{top + ih:.1f}" class="fd-area"/>')
    out.append(f'<polyline points="{pts}" class="fd-stroke"/>')
    peak = max(range(n), key=lambda i: points[i]["eur"])
    for i, (x, p) in enumerate(zip(xs, points)):
        out.append(f'<circle cx="{x:.1f}" cy="{y(p["eur"]):.1f}" r="4" class="fd-dot"><title>{p["year"]}: {eur(p["eur"])}</title></circle>')
        if i % 2 == 0 or i == n - 1:
            out.append(f'<text x="{x:.1f}" y="{h - 12}" text-anchor="middle" class="fd-axis">{p["year"]}</text>')
        if i in {0, peak, n - 1}:
            anchor = "start" if i == 0 else "end" if i == n - 1 else "middle"
            out.append(f'<text x="{x:.1f}" y="{y(p["eur"]) - 10:.1f}" text-anchor="{anchor}" class="fd-point-label">{eur(p["eur"])}</text>')
    out.append("</svg>")
    return "".join(out)


def load_funding(content):
    path = content / "funding" / "data.json"
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    eu, ri, dafm = data["eu"], data["research_ireland"], data["dafm"]
    if len(eu["frameworks"]) != 3 or not ri["awards"] or not eu["organisations"]:
        raise ValueError("Funding data is incomplete")
    if eu["total_eur"] != sum(f["ie_eur"] for f in eu["frameworks"]):
        raise ValueError("Funding data: EU total does not match the framework totals")
    if any(a["eur"] < 0 for a in ri["awards"]) or any(n["eur"] >= 0 for n in ri["negatives"]):
        raise ValueError("Funding data: Research Ireland award rows are misfiled")
    if abs(sum(a["eur"] for a in ri["awards"]) - ri["total_eur"]) > 1:
        raise ValueError("Funding data: Research Ireland total does not match its rows")

    for f in eu["frameworks"]:
        f["money"] = eur(f["ie_eur"])
    institutions = [i for i in eu["institutions"] if i["total"] > 0]
    top_inst = institutions[:10]
    inst_max = top_inst[0]["total"]
    for i in eu["institutions"]:
        i["money"] = eur(i["total"])
        i["parts"] = [{"key": k, "money": eur(i[k]), "pct": round(i[k] / inst_max * 100, 2)} for k in FW_KEYS]
    for o in eu["organisations"]:
        o["money"] = eur_full(o["total"])
    companies = [o for o in eu["organisations"] if o["type"] == "Private companies"][:10]
    for group, key in ((eu["regions"], "eur"), (eu["countries_he"], "eur"), (ri["by_body"], "eur"),
                       (ri["by_programme"], "eur"), (dafm["by_body"], "eur"), (companies, "total")):
        top = max(r[key] for r in group)
        for r in group:
            r["money"] = eur(r[key])
            r["pct"] = round(r[key] / top * 100, 2)
    region_known = sum(r["eur"] for r in eu["regions"])
    for r in eu["regions"]:
        r["share"] = f'{r["eur"] / region_known * 100:.0f}%'
    types = []
    for f in eu["frameworks"]:
        row = eu["types"][f["key"]]
        total = sum(row.values())
        types.append({"label": f["label"], "shares": {k: f"{v / total * 100:.1f}%" for k, v in row.items()}})
    for a in ri["awards"] + ri["negatives"]:
        a["money"] = eur_full(a["eur"])
    ri_by_body = {b["name"]: b for b in ri["by_body"]}
    dafm_by_body = {b["name"]: b for b in dafm["by_body"]}
    org_rank = {o["name"]: n for n, o in enumerate(eu["organisations"], 1)}
    pages = []
    checked = date.fromisoformat(data["checked"])
    for i in eu["institutions"]:
        awards = [a for a in ri["awards"] if a["body"] == i["name"]]
        if not i["total"] and not awards:
            continue
        progs: dict = {}
        for a in awards:
            row = progs.setdefault(a["programme"], {"name": a["programme"], "eur": 0.0, "awards": 0})
            row["eur"] += a["eur"]
            row["awards"] += 1
        for t in i["top_projects"]:
            t["money"] = eur_full(t["eur"])
            t["url"] = f'https://cordis.europa.eu/project/id/{t["id"]}'
        for part, f in zip(i["parts"], eu["frameworks"]):
            part.update(label=f["label"], period=f["period"], eur=i[part["key"]])
        short = SHORT.get(i["slug"], "")
        rank = org_rank.get(i["name"])
        page = {**i, "eu_total": i["total"], "short": short, "url": f'{INST_URL}{i["slug"]}/',
                "display": f'{i["name"]} ({short})' if short else i["name"],
                "rank": rank, "rank_text": _ordinal(rank) if rank and rank <= 100 and i["total"] else "",
                "ri": ri_by_body.get(i["name"]), "ri_awards": awards[:10], "ri_award_count": len(awards),
                "ri_programmes": sorted(({**p, "money": eur(p["eur"])} for p in progs.values()), key=lambda p: -p["eur"]),
                "dafm": dafm_by_body.get(i["name"]),
                "year_chart": line_chart(i["years"], f'EU research funding to {i["name"]} by project start year', "fdi")
                if sum(1 for y in i["years"] if y["eur"]) >= 4 else ""}
        page["faqs"] = institution_faqs(page, f"{checked.day} {checked:%B %Y}")
        pages.append(page)
        i["url"] = page["url"]
    inst_urls = {p["name"]: p["url"] for p in pages}
    for group in (eu["organisations"], ri["by_body"], dafm["by_body"]):
        for row in group:
            row["url"] = inst_urls.get(row["name"], "")
    for a in ri["awards"]:
        a["body_url"] = inst_urls.get(a["body"], "")
    for y in ri["by_year"]:
        y["money"] = eur(y["eur"])
    ireland = next(c for c in eu["countries_he"] if c["code"] == "IE")
    hub = _hub(data, eu, ri, dafm, institutions, top_inst, companies, types, ireland)
    hub["institution_pages"] = pages
    hub["inst_url"] = INST_URL
    hub["faqs"] = hub_faqs(hub)
    return hub


def _hub(data, eu, ri, dafm, institutions, top_inst, companies, types, ireland):
    return {
        "url": HUB_URL, "eu_url": EU_URL, "ri_url": RI_URL, "checked": data["checked"], "checked_date": date.fromisoformat(data["checked"]), "sources": SOURCES,
        "eu": {**eu, "money": eur(eu["total_eur"]), "institutions": institutions, "top_institutions": top_inst,
               "companies": companies, "type_rows": types, "type_names": ["Higher education", "Private companies", "Public bodies", "Research organisations", "Other"],
               "region_unknown": eur(eu["region_unknown_eur"]), "ireland_he_rank": eu["countries_he"].index(ireland) + 1,
               "unknown_rows": sum(f["ie_unknown"] for f in eu["frameworks"]),
               "participations": sum(f["ie_participations"] for f in eu["frameworks"]),
               "year_chart": line_chart(eu["years"], "EU research funding to Irish participants by project start year", "fdy")},
        "ri": {**ri, "money": eur(ri["total_eur"]), "negative_money": eur(ri["negative_eur"]),
               "median": eur_full(ri["median_eur"]), "top_bodies": ri["by_body"][:10], "top_programmes": ri["by_programme"][:8],
               "largest": ri["awards"][:10], "programmes": sorted({a["programme"] for a in ri["awards"]})},
        "dafm": {**dafm, "money": eur(dafm["total_eur"]), "top_bodies": dafm["by_body"][:6],
                 "years": f'{dafm["call_years"][0]} to {dafm["call_years"][-1]}'},
    }


def funding_schema(hub: dict, site_url: str, url: str, title: str, faqs=None) -> dict:
    crumbs = [("Home", "/"), ("Research funding", HUB_URL)] + ([(title, url)] if url != HUB_URL else [])
    faq_block = [{"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}] if faqs else []
    return {"@context": "https://schema.org", "@graph": faq_block + [
        {"@type": "CollectionPage", "name": title, "url": site_url + url, "inLanguage": "en-IE", "dateModified": hub["checked"]},
        {"@type": "Dataset", "name": title,
         "description": "Research funding awarded to Irish organisations, compiled from official open data published by CORDIS, Research Ireland and the Department of Agriculture, Food and the Marine.",
         "url": site_url + url, "dateModified": hub["checked"], "isAccessibleForFree": True,
         "license": "https://creativecommons.org/licenses/by/4.0/",
         "creator": {"@type": "Organization", "name": "Compound", "url": site_url},
         "isBasedOn": [s["url"] for s in hub["sources"]]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": site_url + path} for i, (name, path) in enumerate(crumbs)]},
    ]}


def institution_answer(i: dict, short: bool = False) -> str:
    """Answer-first summary used as the page standfirst and, shortened, as the meta description."""
    parts = []
    if i["eu_total"]:
        parts.append(f"{i['name']} has been awarded at least {i['money']} in EU research funding since 2007"
                     + (f", the {i['rank_text']} total of any Irish organisation" if i["rank_text"] else ""))
    if i["ri"]:
        lead = "Research Ireland has also committed" if parts else f"Research Ireland has committed"
        tail = "" if parts else f" to {i['name']}"
        parts.append(f"{lead} {i['ri']['money']}{tail} across {i['ri']['awards']} awards since 2024")
    text = ". ".join(parts) + "."
    return text if short else text + " Every figure is calculated from official open data and dated."
