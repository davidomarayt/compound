"""Build content/funding/data.json from official open datasets.

Usage:
    python scripts/build_funding_data.py <source_dir> <checked YYYY-MM-DD>

<source_dir> must hold these files, downloaded unchanged from the publishers:
    fp7projects.zip      https://cordis.europa.eu/data/cordis-fp7projects-csv.zip
    h2020projects.zip    https://cordis.europa.eu/data/cordis-h2020projects-csv.zip
    HORIZONprojects.zip  https://cordis.europa.eu/data/cordis-HORIZONprojects-csv.zip
    research-ireland.csv Research Ireland grant commitments CSV (Open Data page)
    dafm-national.csv    DAFM National Project Funding Awards CSV (data.gov.ie)

Rules: blank amounts stay unknown (never zero); a consortium budget is never split or
attributed to an Irish participant; only each participant's own published EU contribution
is summed. Individuals' names are not written to the output.
"""
from __future__ import annotations

import collections
import csv
import io
import json
import re
import sys
import zipfile
from pathlib import Path

csv.field_size_limit(10**8)

FRAMEWORKS = [("fp7", "FP7", "2007–2013", "fp7projects.zip"),
              ("h2020", "Horizon 2020", "2014–2020", "h2020projects.zip"),
              ("he", "Horizon Europe", "2021–2027", "HORIZONprojects.zip")]

# Canonical institution -> pattern over the published legal name. Predecessor institutes
# are grouped under the technological university they legally merged into.
INSTITUTIONS = [
    ("University College Dublin", "ucd", r"UNIVERSITY COLLEGE DUBLIN"),
    ("Trinity College Dublin", "tcd", r"TRINITY COLLEGE|PROVOST, FELLOWS"),
    ("University College Cork", "ucc", r"UNIVERSITY COLLEGE CORK"),
    ("University of Galway", "galway", r"UNIVERSITY OF GALWAY|NATIONAL UNIVERSITY OF IRELAND,? GALWAY"),
    ("University of Limerick", "ul", r"UNIVERSITY OF LIMERICK"),
    ("Dublin City University", "dcu", r"DUBLIN CITY UNIVERSITY"),
    ("Maynooth University", "maynooth", r"MAYNOOTH"),
    ("RCSI", "rcsi", r"ROYAL COLLEGE OF SURGEONS|\bRCSI\b"),
    ("TU Dublin", "tud", r"TECHNOLOGICAL UNIVERSITY DUBLIN|DUBLIN INSTITUTE OF TECHNOLOGY|TU DUBLIN|"
                         r"INSTITIUID TEICNEOLAIOCHTA BHAILE ATHA CLIATH|INSTITUTE OF TECHNOLOGY,? TALLAGHT|"
                         r"INSTITUTE OF TECHNOLOGY,? BLANCHARDSTOWN"),
    ("Munster Technological University", "mtu", r"MUNSTER TECHNOLOGICAL|CORK INSTITUTE OF TECHNOLOGY|INSTITUTE OF TECHNOLOGY,? TRALEE"),
    ("Technological University of the Shannon", "tus",
     r"TECHNOLOGICAL UNIVERSITY OF THE SHANNON|ATHLONE INSTITUTE OF TECH|LIMERICK INSTITUTE OF TECH"),
    ("Atlantic Technological University", "atu",
     r"ATLANTIC TECHNOLOGICAL|GALWAY.MAYO INSTITUTE|LETTERKENNY INSTITUTE|INSTITUTE OF TECHNOLOGY,? SLIGO|SLIGO INSTITUTE"),
    ("South East Technological University", "setu",
     r"SOUTH EAST TECHNOLOGICAL|WATERFORD INSTITUTE OF TECH|INSTITUTE OF TECHNOLOGY,? CARLOW"),
    ("Tyndall National Institute", "tyndall", r"TYNDALL"),
    ("Teagasc", "teagasc", r"TEAGASC"),
    ("Marine Institute", "marine-institute", r"^MARINE INSTITUTE"),
    ("Dundalk Institute of Technology", "dkit", r"DUNDALK INSTITUTE"),
    ("Mary Immaculate College", "mic", r"MARY IMMACULATE"),
    ("Dublin Institute for Advanced Studies", "dias", r"DUBLIN INSTITUTE FOR ADVANCED"),
]
NUTS3 = {"IE041": "Border", "IE042": "West", "IE051": "Mid-West", "IE052": "South-East",
         "IE053": "South-West", "IE061": "Dublin", "IE062": "Mid-East", "IE063": "Midland"}
ORG_TYPES = {"HES": "Higher education", "PRC": "Private companies", "PUB": "Public bodies",
             "REC": "Research organisations", "OTH": "Other"}
COUNTRIES = {"DE": "Germany", "FR": "France", "ES": "Spain", "IT": "Italy", "NL": "Netherlands", "BE": "Belgium",
             "EL": "Greece", "SE": "Sweden", "AT": "Austria", "DK": "Denmark", "FI": "Finland", "NO": "Norway",
             "PT": "Portugal", "IE": "Ireland", "UK": "United Kingdom", "CH": "Switzerland", "IL": "Israel",
             "PL": "Poland", "CZ": "Czechia", "SI": "Slovenia", "CY": "Cyprus", "TR": "Türkiye", "RO": "Romania",
             "HU": "Hungary", "EE": "Estonia", "LU": "Luxembourg", "HR": "Croatia", "BG": "Bulgaria",
             "LT": "Lithuania", "LV": "Latvia", "SK": "Slovakia", "RS": "Serbia", "IS": "Iceland", "MT": "Malta"}


def num(value):
    value = (value or "").strip().replace(",", ".")
    try:
        return float(value)
    except ValueError:
        return None


def canon(name):
    upper = name.upper()
    for label, slug, pattern in INSTITUTIONS:
        if re.search(pattern, upper):
            return label, slug
    return None, None


def tidy(name):
    """Readable form of an upper-case legal name; the original stays in the source file."""
    if name != name.upper():
        return name.strip()
    small = {"OF", "AND", "THE", "FOR", "IN", "AN", "UM", "NA"}
    keep = {"IBM", "EMC", "DAC", "CLG", "LBG", "PLC", "ESB", "IES", "R&D", "UCD", "UETP", "TT", "F6S", "EU", "ICT", "NUI", "3D", "AI"}
    words = []
    for i, w in enumerate(name.strip().split()):
        bare = w.strip(",.()")
        if bare in keep:
            words.append(w)
        elif bare in small and i:
            words.append(w.lower())
        else:
            words.append(w.capitalize() if "'" not in w else w[0] + w[1:].lower())
    return " ".join(words)


def read_csv(zf, name):
    return csv.DictReader(io.StringIO(zf.read(name).decode("utf-8")), delimiter=";")


def cordis(src):
    frameworks, orgs, years = [], {}, collections.defaultdict(float)
    regions = collections.defaultdict(float)
    types = {}
    countries = {}
    region_unknown = 0.0
    detail = collections.defaultdict(lambda: {"years": collections.defaultdict(float), "projects": [], "coordinated": 0})
    for key, label, period, filename in FRAMEWORKS:
        zf = zipfile.ZipFile(src / filename)
        projects = {p["id"]: p for p in read_csv(zf, "project.csv")}
        by_country = collections.defaultdict(float)
        ie_rows = ie_missing = 0
        ie_projects = set()
        type_sum = collections.defaultdict(float)
        for o in read_csv(zf, "organization.csv"):
            ec = num(o["ecContribution"])
            if ec is not None:
                by_country[o["country"]] += ec
            if o["country"] != "IE":
                continue
            ie_rows += 1
            ie_projects.add(o["projectID"])
            rec = orgs.setdefault(o["organisationID"] or o["name"], {
                "names": collections.Counter(), "type": o["activityType"], "city": "",
                "fp7": 0.0, "h2020": 0.0, "he": 0.0, "n": 0, "unknown": 0})
            rec["names"][o["name"].strip()] += 1
            rec["type"] = o["activityType"] or rec["type"]
            rec["city"] = o["city"].strip().title() or rec["city"]
            rec["n"] += 1
            if ec is None:
                ie_missing += 1
                rec["unknown"] += 1
                continue
            rec[key] += ec
            type_sum[o["activityType"] or "OTH"] += ec
            project = projects.get(o["projectID"], {})
            start = (project.get("startDate") or "")[:4]
            if start:
                years[start] += ec
            inst_label, _ = canon(o["name"])
            if inst_label:
                d = detail[inst_label]
                if start:
                    d["years"][start] += ec
                d["coordinated"] += o["role"] == "coordinator"
                d["projects"].append({"id": o["projectID"], "acronym": o["projectAcronym"].strip(),
                                      "title": " ".join((project.get("title") or "").split()), "programme": label,
                                      "start": int(start) if start else None, "role": o["role"], "eur": round(ec)})
            if o["nutsCode"][:5] in NUTS3:
                regions[o["nutsCode"][:5]] += ec
            else:
                region_unknown += ec
        total = sum(by_country.values())
        ranked = sorted(by_country, key=by_country.get, reverse=True)
        frameworks.append({
            "key": key, "label": label, "period": period, "projects_total": len(projects),
            "ie_participations": ie_rows, "ie_projects": len(ie_projects), "ie_unknown": ie_missing,
            "ie_eur": round(by_country["IE"]), "ie_share_pct": round(100 * by_country["IE"] / total, 2),
            "ie_rank": ranked.index("IE") + 1})
        types[key] = {ORG_TYPES.get(t, "Other"): round(v) for t, v in type_sum.items()}
        if key == "he":
            countries = [{"code": c, "name": COUNTRIES.get(c, c), "eur": round(by_country[c])} for c in ranked[:20]]
    out_orgs, inst = [], collections.defaultdict(lambda: {"fp7": 0.0, "h2020": 0.0, "he": 0.0, "n": 0})
    for rec in orgs.values():
        name = rec["names"].most_common(1)[0][0]
        label, slug = canon(name)
        for alt in rec["names"]:
            if not label:
                label, slug = canon(alt)
        total = rec["fp7"] + rec["h2020"] + rec["he"]
        if label:
            for k in ("fp7", "h2020", "he", "n"):
                inst[(label, slug)][k] += rec[k]
        out_orgs.append({"name": label or tidy(name), "type": ORG_TYPES.get(rec["type"], "Other"), "city": rec["city"],
                         "fp7": round(rec["fp7"]), "h2020": round(rec["h2020"]), "he": round(rec["he"]),
                         "total": round(total), "n": rec["n"], "unknown": rec["unknown"]})
    merged = {}
    for o in out_orgs:  # one row per canonical institution; other organisations stay per registered entity
        m = merged.get(o["name"]) if canon(o["name"].upper())[0] else None
        if m:
            for k in ("fp7", "h2020", "he", "total", "n", "unknown"):
                m[k] += o[k]
        else:
            merged[o["name"] if canon(o["name"].upper())[0] else id(o)] = o
    out_orgs = sorted(merged.values(), key=lambda o: (-o["total"], o["name"]))
    institutions = [{"name": label, "slug": slug, "fp7": round(v["fp7"]), "h2020": round(v["h2020"]), "he": round(v["he"]),
                     "total": round(v["fp7"] + v["h2020"] + v["he"]), "n": v["n"]} for (label, slug), v in inst.items()]
    institutions.sort(key=lambda i: -i["total"])
    for i in institutions:
        d = detail[i["name"]]
        i["coordinated"] = d["coordinated"]
        i["years"] = [{"year": y, "eur": round(d["years"].get(str(y), 0))} for y in range(2008, 2025)]
        i["top_projects"] = sorted(d["projects"], key=lambda p: -p["eur"])[:10]
    return {
        "frameworks": frameworks, "institutions": institutions, "organisations": out_orgs,
        "years": [{"year": int(y), "eur": round(v)} for y, v in sorted(years.items()) if 2008 <= int(y) <= 2024],
        "regions": sorted(({"code": c, "name": NUTS3[c], "eur": round(v)} for c, v in regions.items()), key=lambda r: -r["eur"]),
        "region_unknown_eur": round(region_unknown), "types": types, "countries_he": countries,
        "total_eur": round(sum(f["ie_eur"] for f in frameworks)),
    }


def research_ireland(src):
    text = (src / "research-ireland.csv").read_bytes().decode("cp1252")
    awards, negatives = [], []
    for r in csv.DictReader(io.StringIO(text)):
        raw = r["Award Amount"].strip()
        amount = float(re.sub(r"[^\d.]", "", raw)) * (-1 if raw.startswith("-") else 1)
        label, _ = canon(r["Research Body"])
        body = label or re.sub(r"\s*\([^)]*\)\s*$", "", r["Research Body"]).strip()

        def iso(d):
            m, day, y = d.split("/")
            return f"{y}-{int(m):02d}-{int(day):02d}"
        row = {"id": r["Project ID"].strip(), "programme": r["Programme Name"].strip(), "body": body,
               "title": " ".join(r["Project title"].split()), "start": iso(r["Actual Start Date"]),
               "end": iso(r["Final End Date"]), "eur": round(amount, 2)}
        (negatives if amount < 0 else awards).append(row)

    def group(key):
        d = collections.defaultdict(lambda: [0.0, 0])
        for a in awards:
            d[a[key]][0] += a["eur"]
            d[a[key]][1] += 1
        return sorted(({"name": k, "eur": round(v[0]), "awards": v[1]} for k, v in d.items()), key=lambda x: -x["eur"])
    years = collections.defaultdict(lambda: [0.0, 0])
    for a in awards:
        years[a["start"][:4]][0] += a["eur"]
        years[a["start"][:4]][1] += 1
    amounts = sorted(a["eur"] for a in awards)
    mid = len(amounts) // 2
    median = amounts[mid] if len(amounts) % 2 else (amounts[mid - 1] + amounts[mid]) / 2
    return {
        "awards": sorted(awards, key=lambda a: -a["eur"]), "negatives": negatives,
        "total_eur": round(sum(amounts)), "negative_eur": round(sum(n["eur"] for n in negatives)),
        "median_eur": round(median), "million_plus": sum(1 for a in amounts if a >= 1_000_000),
        "by_body": group("body"), "by_programme": group("programme"),
        "by_year": [{"year": int(y), "eur": round(v[0]), "awards": v[1]} for y, v in sorted(years.items())],
    }


def dafm(src):
    text = (src / "dafm-national.csv").read_bytes().decode("utf-8-sig")
    rows = list(csv.DictReader(io.StringIO(text)))
    by_body = collections.defaultdict(lambda: [0.0, 0])
    by_programme = collections.defaultdict(lambda: [0.0, 0])
    for r in rows:
        if r["Unit"].strip() != "Euro":
            raise ValueError("Unexpected DAFM unit")
        amount = float(re.sub(r"[^\d.]", "", r["Amount Awarded"]))
        raw = r["Lead institution"].strip()
        label, _ = canon(raw)
        by_body[label or raw][0] += amount
        by_body[label or raw][1] += 1
        by_programme[r["Programme"].strip()][0] += amount
        by_programme[r["Programme"].strip()][1] += 1
    fmt = lambda d: sorted(({"name": k, "eur": round(v[0]), "awards": v[1]} for k, v in d.items()), key=lambda x: -x["eur"])
    return {"awards": len(rows), "total_eur": round(sum(v[0] for v in by_body.values())),
            "call_years": sorted({int(r["Call Year"]) for r in rows}), "by_body": fmt(by_body), "by_programme": fmt(by_programme)}


def main():
    src, checked = Path(sys.argv[1]), sys.argv[2]
    data = {"checked": checked, "eu": cordis(src), "research_ireland": research_ireland(src), "dafm": dafm(src)}
    out = Path(__file__).resolve().parents[1] / "content" / "funding" / "data.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(out, out.stat().st_size)


if __name__ == "__main__":
    main()
