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
PROJECT_URL = "/funding/projects/"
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


COUNTRY_NAMES = {"IE": "Ireland", "DE": "Germany", "FR": "France", "ES": "Spain", "IT": "Italy", "NL": "Netherlands", "BE": "Belgium",
                 "EL": "Greece", "SE": "Sweden", "AT": "Austria", "DK": "Denmark", "FI": "Finland", "NO": "Norway", "PT": "Portugal",
                 "UK": "United Kingdom", "CH": "Switzerland", "IL": "Israel", "PL": "Poland", "CZ": "Czechia", "SI": "Slovenia",
                 "CY": "Cyprus", "TR": "Türkiye", "RO": "Romania", "HU": "Hungary", "EE": "Estonia", "LU": "Luxembourg", "HR": "Croatia",
                 "BG": "Bulgaria", "LT": "Lithuania", "LV": "Latvia", "SK": "Slovakia", "RS": "Serbia", "IS": "Iceland", "MT": "Malta",
                 "US": "United States", "CA": "Canada", "AU": "Australia", "JP": "Japan", "KR": "South Korea", "CN": "China", "IN": "India",
                 "BR": "Brazil", "ZA": "South Africa", "UA": "Ukraine", "NZ": "New Zealand", "SG": "Singapore", "MX": "Mexico",
                 "AR": "Argentina", "CL": "Chile", "KE": "Kenya", "NG": "Nigeria", "EG": "Egypt", "MA": "Morocco", "TN": "Tunisia",
                 "AL": "Albania", "MK": "North Macedonia", "BA": "Bosnia and Herzegovina", "ME": "Montenegro", "MD": "Moldova",
                 "GE": "Georgia", "AM": "Armenia", "XK": "Kosovo", "UG": "Uganda", "TZ": "Tanzania", "GH": "Ghana", "ET": "Ethiopia",
                 "SN": "Senegal", "RW": "Rwanda", "TH": "Thailand", "VN": "Vietnam", "ID": "Indonesia", "PK": "Pakistan"}


def _span(start: date, end: date) -> str:
    months = max(1, round((end - start).days / 30.44))
    years, rest = divmod(months, 12)
    parts = ([f"{years} year{'s' if years != 1 else ''}"] if years else []) + ([f"{rest} month{'s' if rest != 1 else ''}"] if rest else [])
    return " ".join(parts)


def _median(values: list[float]) -> float:
    v = sorted(values)
    mid = len(v) // 2
    return v[mid] if len(v) % 2 else (v[mid - 1] + v[mid]) / 2


def eu_project_pages(raw: dict, institution_pages: list[dict]) -> dict:
    """One page per EU project shown on an institution page. Money is only ever each partner's own published contribution."""
    inst_url = {p["name"]: p["url"] for p in institution_pages}
    pages = {}
    for key, p in raw.items():
        slug = _slug(f'{p["id"]}-{p["acronym"]}') if p["acronym"] else p["id"]
        partners = []
        for r in p["partners"]:
            partners.append({**r, "country_name": COUNTRY_NAMES.get(r["country"], r["country"]),
                             "money": eur_full(r["eur"]) if r["eur"] is not None else "Not published",
                             "ie": r["country"] == "IE", "url": inst_url.get(r["name"], "")})
        ie = [r for r in partners if r["ie"]]
        by_country: dict = {}
        for r in partners:
            row = by_country.setdefault(r["country"], {"code": r["country"], "name": r["country_name"], "eur": 0, "n": 0})
            row["eur"] += r["eur"] or 0
            row["n"] += 1
        countries = sorted(by_country.values(), key=lambda c: -c["eur"])
        top = max((c["eur"] for c in countries), default=0) or 1
        for c in countries:
            c["money"] = eur(c["eur"]) if c["eur"] else "Not published"
            c["pct"] = round(c["eur"] / top * 100, 2)
        start, end = date.fromisoformat(p["start"]), date.fromisoformat(p["end"])
        ie_sum = sum(r["eur"] or 0 for r in ie)
        coord = next((r for r in partners if r["role"] == "coordinator"), partners[0])
        page = {**p, "key": key, "slug": slug, "url": f"{PROJECT_URL}eu/{slug}/",
                "start_date": start, "end_date": end, "duration": _span(start, end),
                "signed_date": date.fromisoformat(p["signed"]) if p["signed"] else None,
                "cost_money": eur_full(p["total_cost"]) if p["total_cost"] is not None else "Not published",
                "ec_money": eur_full(p["ec_max"]) if p["ec_max"] is not None else "Not published",
                "eu_share": f'{p["ec_max"] / p["total_cost"] * 100:.0f}%' if p["total_cost"] and p["ec_max"] else "",
                "partners": partners, "ie_partners": ie, "n_partners": len(partners), "n_countries": len(by_country),
                "countries": countries[:10], "countries_more": max(0, len(countries) - 10), "coordinator": coord,
                "ie_sum": ie_sum, "ie_money": eur_full(ie_sum), "ie_unknown": sum(1 for r in ie if r["eur"] is None),
                "ie_pct": f"{ie_sum / p['ec_max'] * 100:.0f}%" if p["ec_max"] else "",
                "scheme_text": p["scheme"] or p["scheme_code"],
                "institutions": [{"name": r["name"], "url": r["url"]} for r in ie if r["url"]],
                "cordis_url": f"https://cordis.europa.eu/project/id/{p['id']}"}
        page["faqs"] = eu_project_faqs(page)
        pages[(p["programme"], p["id"])] = page
    return pages


def eu_project_faqs(p: dict) -> list[tuple[str, str]]:
    name = p["acronym"] or p["title"]
    ie_names = ", ".join(dict.fromkeys(r["name"] for r in p["ie_partners"]))
    faqs = [(f"How much EU funding does {name} receive?",
             f"The EU's maximum contribution to the whole {name} project is {p['ec_money']}, shared between {p['n_partners']} participant{'s' if p['n_partners'] != 1 else ''} in {p['n_countries']} countr{'ies' if p['n_countries'] != 1 else 'y'}."
             if p["ec_max"] is not None else "The EU contribution to this project is not published in the CORDIS data.")]
    if p["ie_partners"]:
        faqs.append((f"How much of {name}'s funding goes to Ireland?",
                     f"{ie_names} receive{'s' if len(set(r['name'] for r in p['ie_partners'])) == 1 else ''} {p['ie_money']} of the EU contribution"
                     + (f", about {p['ie_pct']} of the project total" if p["ie_pct"] else "") + ". "
                     + (f"{p['ie_unknown']} Irish participant has no published amount, so this is a minimum. " if p["ie_unknown"] else "")
                     + "This is the Irish participants' own published share, not the project's whole budget."))
    faqs.append((f"When does {name} run?",
                 f"From {p['start_date'].day} {p['start_date']:%B %Y} to {p['end_date'].day} {p['end_date']:%B %Y} ({p['duration']}). Its status in CORDIS is {p['status'].lower()}."))
    faqs.append(("Where does this information come from?",
                 "From the CORDIS database of EU-funded research projects, published as open data under CC BY 4.0. "
                 "The project's full description is on its CORDIS record, which this page links to."))
    return faqs


def ri_award_pages(ri: dict, institution_pages: list[dict]) -> dict:
    """One page per Research Ireland award shown on an institution page. Only fields in the published file are used."""
    inst_url = {p["name"]: p["url"] for p in institution_pages}
    by_programme: dict = {}
    for a in ri["awards"]:
        by_programme.setdefault(a["programme"], []).append(a)
    related: dict = {}
    for n in ri["negatives"]:
        related.setdefault(n["id"].split("(N)")[0].strip(), []).append(n)
    selected = {}
    for inst in institution_pages:
        for a in inst["ri_awards"]:
            selected[a["id"]] = a
    for a in sorted(ri["awards"], key=lambda x: -x["eur"])[:10]:
        selected.setdefault(a["id"], a)
    pages = {}
    for aid, a in selected.items():
        siblings = by_programme[a["programme"]]
        amounts = [x["eur"] for x in siblings]
        start, end = date.fromisoformat(a["start"]), date.fromisoformat(a["end"])
        years = (end - start).days / 365.25
        same = sorted((x for x in siblings if x["body"] == a["body"]), key=lambda x: -x["eur"])
        slug = _slug(aid)
        negs = [{"body": n["body"], "money": n["money"], "id": n["id"]} for n in related.get(aid, [])]
        page = {**a, "slug": slug, "url": f"{PROJECT_URL}research-ireland/{slug}/", "body_url": inst_url.get(a["body"], ""),
                "start_date": start, "end_date": end, "duration": _span(start, end),
                "per_year": eur_full(a["eur"] / years) if years >= 1 else "",
                "rank": 1 + sum(1 for v in amounts if v > a["eur"]), "rank_text": "", "prog_count": len(amounts),
                "prog_median": eur_full(_median(amounts)), "prog_total": eur(sum(amounts)),
                "body_prog_count": len(same), "body_prog_total": eur(sum(x["eur"] for x in same)),
                "others": [x for x in same if x["id"] != aid][:8], "negatives": negs}
        page["rank_text"] = _ordinal(page["rank"])
        page["faqs"] = ri_award_faqs(page)
        pages[aid] = page
        a["url"] = page["url"]
    for page in pages.values():
        for x in page["others"]:
            x["url"] = pages[x["id"]]["url"] if x["id"] in pages else ""
    return pages


def ri_award_faqs(p: dict) -> list[tuple[str, str]]:
    faqs = [(f"How much is this award worth?",
             f"Research Ireland has committed {p['money']} to {p['body']} for this {p['programme']} award, over {p['duration']} "
             f"({p['start_date'].day} {p['start_date']:%B %Y} to {p['end_date'].day} {p['end_date']:%B %Y})."
             + (f" That is about {p['per_year']} a year." if p["per_year"] else ""))]
    faqs.append(("Is that the amount paid out?",
                 "No. It is the amount committed over the life of the award, as published by Research Ireland. It is not a record of payments, "
                 "and it covers every cost the award supports, not a single person's income."))
    faqs.append(("How does it compare with similar awards?",
                 f"It is the {_ordinal(p['rank'])} of {p['prog_count']} awards in the {p['programme']} programme in the file. "
                 f"The median award in that programme is {p['prog_median']}."))
    if p["negatives"]:
        n = p["negatives"][0]
        faqs.append(("Why does the source list a negative amount for this project?",
                     f"The file has a separate entry for the same project ID, attributed to {n['body']}, of {n['money']}. "
                     "The source does not say what it represents, so we show it as published and do not net it off this award."))
    faqs.append(("Where does this information come from?",
                 "From the Research Ireland grant commitments file to January 2026, published as open data under CC BY 4.0."))
    return faqs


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
    projects_path = content / "funding" / "projects.json"
    raw_projects = json.loads(projects_path.read_text(encoding="utf-8"))["eu"] if projects_path.is_file() else {}
    hub["eu_projects"] = eu_project_pages(raw_projects, pages)
    hub["ri_awards"] = ri_award_pages(ri, pages)
    for a in [*ri["awards"], *ri.get("largest", [])]:
        a["url"] = hub["ri_awards"][a["id"]]["url"] if a["id"] in hub["ri_awards"] else ""
    for inst in pages:
        for t in inst["top_projects"]:
            page = hub["eu_projects"].get((t["programme"], t["id"]))
            if not page:
                raise ValueError(f"No project data for {t['programme']} {t['id']}")
            t["page_url"] = page["url"]
    for page in hub["eu_projects"].values():
        page["related"] = [{"acronym": t["acronym"], "url": t["page_url"], "money": t["money"], "name": inst["name"]}
                           for inst in pages if inst["url"] in {i["url"] for i in page["institutions"]}
                           for t in inst["top_projects"] if t["page_url"] != page["url"]][:6]
    hub["project_url"] = PROJECT_URL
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


def funding_schema(hub: dict, site_url: str, url: str, title: str, faqs=None, crumbs_extra=None, dataset: bool = True) -> dict:
    crumbs = [("Home", "/"), ("Research funding", HUB_URL)] + (crumbs_extra or []) + ([(title, url)] if url != HUB_URL else [])
    faq_block = [{"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}] if faqs else []
    return {"@context": "https://schema.org", "@graph": faq_block + [
        {"@type": "CollectionPage", "name": title, "url": site_url + url, "inLanguage": "en-IE", "dateModified": hub["checked"]},
        *([] if dataset else [{"@type": "WebPage", "name": title, "url": site_url + url, "inLanguage": "en-IE", "dateModified": hub["checked"]}]),
        *([{"@type": "Dataset", "name": title,
         "description": "Research funding awarded to Irish organisations, compiled from official open data published by CORDIS, Research Ireland and the Department of Agriculture, Food and the Marine.",
         "url": site_url + url, "dateModified": hub["checked"], "isAccessibleForFree": True,
         "license": "https://creativecommons.org/licenses/by/4.0/",
         "creator": {"@type": "Organization", "name": "Compound", "url": site_url},
         "isBasedOn": [s["url"] for s in hub["sources"]]}] if dataset else []),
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


def eu_project_answer(p: dict, short: bool = False) -> str:
    scheme = f" ({p['scheme_text']})" if p["scheme_text"] else ""
    text = (f"{p['acronym'] or 'This project'} is a {p['programme']} research project{scheme} running for {p['duration']}, "
            f"from {p['start_date']:%B %Y} to {p['end_date']:%B %Y}.")
    if p["ec_max"] is not None:
        text += f" The EU's maximum contribution to the whole project is {p['ec_money']}, {'shared between ' + str(p['n_partners']) + ' participants in ' + str(p['n_countries']) + (' country' if p['n_countries'] == 1 else ' countries') if p['n_partners'] > 1 else 'received by its single participant'}."
    if p["ie_partners"] and p["ie_sum"]:
        text += f" Irish participants receive {p['ie_money']} of it."
    return text if short else text + " Figures come from CORDIS open data."


def ri_award_answer(p: dict, short: bool = False) -> str:
    text = (f"Research Ireland has committed {p['money']} to {p['body']} for this {p['programme']} award, "
            f"running {p['duration']} from {p['start_date']:%B %Y} to {p['end_date']:%B %Y}.")
    return text if short else text + " The figure is a commitment, not a payment."
