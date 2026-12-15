"""CEO pay pages: loads content/people/ into a hub and one page per chief executive.

The figures come from each company's own proxy statement (SEC form DEF 14A) and are collected and
checked by scripts/build_people_data.py. Nothing here estimates a figure: a page shows only the
years that were verified against the filing, and says so.
"""
from __future__ import annotations

import json
from datetime import date
from html import escape

import yaml

HUB_URL = "/people/"
PROFILE_PREFIX = "/stocks/profile/"
SEC_PVP = "https://www.sec.gov/rules-regulations/2022/08/s7-2015-02"
SECTIONS = (("salary", "Salary"), ("bonus", "Bonus"), ("stock", "Stock awards"), ("option", "Option awards"),
            ("incentive", "Cash incentive"), ("pension", "Pension and deferred pay"), ("other", "Other pay"))


def usd(v: float) -> str:
    return f"{'-' if v < 0 else ''}${abs(v):,.0f}"


def usd_m(v: float) -> str:
    """$36.3 million, or the full amount below $1 million."""
    a = abs(v)
    if a >= 1_000_000_000:
        return f"${a / 1_000_000_000:.2f} billion"
    if a >= 1_000_000:
        return f"${a / 1_000_000:.1f} million"
    return usd(v)


def usd_short(v: float) -> str:
    a = abs(v)
    if a >= 1_000_000_000:
        return f"${a / 1_000_000_000:.1f}bn"
    if a >= 1_000_000:
        return f"${a / 1_000_000:.1f}m"
    return f"${a / 1_000:.0f}k"


def fy_label(d: str) -> str:
    y, m, day = (int(x) for x in d.split("-"))
    return f"{day} {date(y, m, day):%b} {y}"


def _nice_step(raw: float) -> float:
    mag = 10 ** (len(str(int(max(raw, 1)))) - 1)
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag:
            return m * mag
    return 10 * mag


def bar_chart(years: list[dict], title: str, uid: str) -> str:
    """Server-rendered SVG bars of total pay by fiscal year. Readable without JavaScript."""
    w, h, left, right, top, bottom = 720, 320, 62, 20, 28, 44
    peak = max(y["total"] for y in years)
    step = _nice_step(peak / 4)
    mx = step * (int(peak / step) + 1)
    iw, ih, n = w - left - right, h - top - bottom, len(years)
    slot = iw / n
    bw = min(72, slot * 0.6)
    y_of = lambda v: top + ih * (1 - v / mx)
    out = [f'<svg class="pp-bars" viewBox="0 0 {w} {h}" role="img" aria-labelledby="{uid}-t {uid}-d">',
           f'<title id="{uid}-t">{escape(title)}</title>',
           f'<desc id="{uid}-d">' + "; ".join(f'Year ended {fy_label(y["fy_end"])}: {usd_m(y["total"])}' for y in years) + ".</desc>"]
    for k in range(int(mx / step) + 1):
        tv = step * k
        out.append(f'<line x1="{left}" x2="{w - right}" y1="{y_of(tv):.1f}" y2="{y_of(tv):.1f}" class="pp-grid"/>'
                   f'<text x="{left - 8}" y="{y_of(tv) + 4:.1f}" text-anchor="end" class="pp-axis">{"$0" if not tv else usd_short(tv)}</text>')
    for i, y in enumerate(years):
        cx = left + slot * (i + 0.5)
        out.append(f'<rect x="{cx - bw / 2:.1f}" y="{y_of(y["total"]):.1f}" width="{bw:.1f}" height="{top + ih - y_of(y["total"]):.1f}" rx="3" class="pp-bar">'
                   f'<title>Year ended {fy_label(y["fy_end"])}: {usd(y["total"])}</title></rect>'
                   f'<text x="{cx:.1f}" y="{y_of(y["total"]) - 8:.1f}" text-anchor="middle" class="pp-value">{usd_short(y["total"])}</text>'
                   f'<text x="{cx:.1f}" y="{h - 22}" text-anchor="middle" class="pp-axis">{y["fy_end"][:4]}</text>'
                   f'<text x="{cx:.1f}" y="{h - 8}" text-anchor="middle" class="pp-axis pp-axis-sub">year to {date.fromisoformat(y["fy_end"]):%b}</text>')
    out.append("</svg>")
    return "".join(out)


def _pct(a: float, b: float) -> int:
    return round(100 * a / b)


def person_faqs(p: dict, checked: str) -> list[tuple[str, str]]:
    name, co, latest, first = p["name"], p["company"], p["latest"], p["years"][0]
    when = fy_label(latest["fy_end"])
    out = []
    sct = latest["sct"]
    ans = (f"{co}'s proxy statement reports total compensation of {usd(latest['total'])} ({usd_m(latest['total'])}) for {name} "
           f"for the fiscal year ended {when}.")
    if sct and sct.get("stock"):
        ans += f" About {_pct(sct['stock'], latest['total'])}% of that total was stock awards, valued when they were granted."
    out.append((f"How much does {name} earn as {co}'s chief executive?", ans))
    if sct and sct.get("salary") is not None:
        out.append((f"What is {name}'s salary at {co}?",
                    f"Base salary was {usd(sct['salary'])} in the year ended {when}, which is {_pct(sct['salary'], latest['total'])}% of the "
                    f"{usd_m(latest['total'])} total. The rest was bonus, stock and other pay."))
    if latest.get("cap") is not None:
        out.append((f"Is that what {name} actually took home?",
                    f"Not exactly. The {usd_m(latest['total'])} total counts stock awards at their value on the grant date. "
                    f"The SEC also requires \"compensation actually paid\", which re-values stock held by the executive as the share price moves. "
                    f"For the same year, {co} reports {usd_m(latest['cap'])} on that measure. It is an accounting figure, not a pay cheque."))
    if len(p["years"]) > 1:
        a, b = first, latest
        change = round(100 * (b["total"] - a["total"]) / a["total"])
        direction = "rose" if change > 0 else "fell"
        out.append((f"How has {name}'s pay changed?",
                    f"Total reported pay {direction} from {usd_m(a['total'])} in the year ended {fy_label(a['fy_end'])} to {usd_m(b['total'])} "
                    f"in the year ended {when}, a change of {abs(change)}%. Large swings usually come from the timing of stock awards, not from changes in salary."))
    out.append((f"Is this {name}'s net worth?",
                f"No. This page shows pay from {co}'s proxy statement and, where available, shares and sales from SEC Form 4 filings. "
                f"It does not estimate net worth: that needs the value of every asset, which filings do not give."))
    out.append((f"Where do these figures come from?",
                f"From {co}'s proxy statement filed with the US Securities and Exchange Commission on {fy_label(p['proxy']['filed'])}. "
                f"Each figure was checked against the filing. Last checked {fy_label(checked)}."))
    return out


def shares(v: float) -> str:
    return f"{v:,.0f}"


def insider_summary(raw: dict) -> dict | None:
    """Totals and sorted rows from the Form 4 data. Everything is a sum or product of filed numbers."""
    if not raw or not raw.get("filings_read"):
        return None
    sales = sorted(raw["sales"], key=lambda r: r["date"], reverse=True)
    for r in sales:
        r["value"] = r["shares"] * r["price"]
    holdings = [h for h in raw["holdings"] if h["shares"] > 0]
    by_sec: dict[str, float] = {}
    for h in holdings:
        by_sec[h["security"]] = by_sec.get(h["security"], 0) + h["shares"]
    return {"window_start": raw["window_start"], "filings_read": raw["filings_read"], "holdings": holdings,
            "totals": sorted(by_sec.items(), key=lambda kv: -kv[1]), "sales": sales,
            "sold_shares": sum(r["shares"] for r in sales), "sold_value": sum(r["value"] for r in sales),
            "plan_sales": sum(1 for r in sales if r["plan_10b5_1"]),
            "as_of": max((h["filed"] for h in raw["holdings"]), default=None)}


def insider_faqs(p: dict) -> list[tuple[str, str]]:
    ins, name, co = p["insider"], p["name"], p["company"]
    out = []
    if ins["totals"]:
        sec, n = ins["totals"][0]
        out.append((f"How many {co} shares does {name} own?",
                    f"{co}'s Form 4 filings to the SEC show {shares(n)} shares of {sec.lower()} across the holdings listed on this page, "
                    f"including shares held through trusts and other entities. This adds up only the holdings that appear in filings since {fy_label(ins['window_start'])}, "
                    f"so it can leave out a holding that has not changed in that time."))
    if ins["sales"]:
        out.append((f"Has {name} sold {co} shares?",
                    f"Yes. Filings since {fy_label(ins['window_start'])} show {len(ins['sales'])} open-market sales totalling {shares(ins['sold_shares'])} shares, "
                    f"worth about {usd_m(ins['sold_value'])} at the prices reported ({ins['plan_sales']} of them under a pre-arranged 10b5-1 trading plan)."))
    else:
        out.append((f"Has {name} sold {co} shares?",
                    f"No open-market sales appear in the {ins['filings_read']} Form 4 filings read since {fy_label(ins['window_start'])}. "
                    f"Shares given away, transferred between trusts or withheld for tax are not sales and are not counted."))
    return out


def hub_faqs(hub: dict) -> list[tuple[str, str]]:
    top = hub["people"][0]
    lo = hub["people"][-1]
    return [
        ("Which chief executive is paid the most?",
         f"In this list, {top['name']} of {top['company']}, with {usd_m(top['latest']['total'])} reported for the year ended {fy_label(top['latest']['fy_end'])}. "
         "Pay in a single year can be dominated by one large stock award, so the ranking changes from year to year."),
        ("How is CEO pay reported?",
         "US-listed companies must publish the total pay of their chief executive in the annual proxy statement. The headline figure is the "
         "Summary Compensation Table total: salary, bonus, the grant-date value of stock and option awards, cash incentives and other pay."),
        ("What is the difference between reported pay and compensation actually paid?",
         "Reported pay values stock awards on the day they are granted. \"Compensation actually paid\" re-values stock the executive holds as the "
         "share price changes, so it can be far higher or lower. Both are accounting measures and neither is take-home pay."),
        ("Where do these figures come from?",
         f"From each company's proxy statement filed with the SEC. Every figure was checked against the filing. Last checked {fy_label(hub['checked'])}."),
    ]


def load_people(content, articles, stock_urls: set[str], profile_urls: set[str]):
    folder = content / "people"
    pay_path, roster_path = folder / "pay.json", folder / "roster.yml"
    if not (pay_path.is_file() and roster_path.is_file()):
        return None
    pay = json.loads(pay_path.read_text(encoding="utf-8"))
    checked = pay["checked"]
    ins_path = folder / "insider.json"
    insider_raw = json.loads(ins_path.read_text(encoding="utf-8")) if ins_path.is_file() else {}
    roster = yaml.safe_load(roster_path.read_text(encoding="utf-8"))
    by_tag: dict[str, list] = {}
    for a in articles:
        if "ceo-profile" in a.tags:
            continue
        for t in a.tags:
            by_tag.setdefault(t, []).append(a)
    people = []
    for r in roster:
        rec = pay["people"].get(r["slug"])
        if not rec:
            continue
        years = sorted(rec["years"], key=lambda y: y["fy_end"])
        if any(not isinstance(y["total"], int) or y["total"] <= 0 for y in years):
            raise ValueError(f"People data has an invalid total: {r['slug']}")
        tick = r["ticker"].lower()
        p = {**r, "url": f"{HUB_URL}{r['slug']}/", "years": years, "latest": years[-1], "proxy": rec["proxy"], "cik": rec["cik"]}
        prof = f"{PROFILE_PREFIX}{r['slug']}/"
        p["profile_url"] = prof if prof in profile_urls else None
        p["stock_url"] = f"/stocks/{tick}/" if f"/stocks/{tick}/" in stock_urls else None
        p["related"] = sorted({a.url: a for a in by_tag.get(tick, []) if a.url != p["url"]}.values(), key=lambda a: a.date, reverse=True)[:4]
        # columns of the pay breakdown that exist for at least one verified year
        p["cols"] = [(k, label) for k, label in SECTIONS if any(y["sct"] and y["sct"].get(k) is not None for y in years)]
        p["chart"] = bar_chart(years, f"{r['name']} total reported pay by fiscal year", r["slug"]) if len(years) > 1 else ""
        p["insider"] = insider_summary(insider_raw.get(r["slug"]))
        p["faqs"] = person_faqs(p, checked)
        if p["insider"]:
            p["faqs"][-2:-2] = insider_faqs(p)
        lat = p["latest"]
        p["answer"] = (f"{r['name']}'s total pay as {r['company']}'s chief executive was {usd_m(lat['total'])} ({usd(lat['total'])}) "
                       f"in the fiscal year ended {fy_label(lat['fy_end'])}, according to {r['company']}'s proxy statement filed with the SEC on {fy_label(rec['proxy']['filed'])}.")
        p["title"] = f"{r['name']} salary and pay: {r['company']} CEO compensation"
        p["description"] = (f"{r['name']} was paid {usd_m(lat['total'])} in the year ended {fy_label(lat['fy_end'])}. "
                            f"{r['company']} CEO salary, bonus, stock awards and pay history, from the company's SEC filings.")
        people.append(p)
    if not people:
        return None
    ranked = sorted(people, key=lambda p: p["latest"]["total"], reverse=True)
    for i, p in enumerate(ranked, 1):
        p["rank"] = i
    hub = {"url": HUB_URL, "checked": checked, "people": ranked, "count": len(ranked)}
    hub["faqs"] = hub_faqs(hub)
    hub["by_company"] = sorted(ranked, key=lambda p: p["company"].casefold())
    hub["median"] = sorted(p["latest"]["total"] for p in ranked)[len(ranked) // 2]
    return hub


def people_schema(hub: dict, site_url: str, url: str, title: str, faqs=None, person: dict | None = None) -> dict:
    crumbs = [("Home", "/"), ("CEO pay", HUB_URL)] + ([(person["name"], url)] if person else [])
    graph = []
    if faqs:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]})
    graph.append({"@type": "WebPage" if person else "CollectionPage", "name": title, "url": site_url + url,
                  "inLanguage": "en-IE", "dateModified": hub["checked"]})
    if person:
        graph.append({"@type": "Person", "name": person["name"], "jobTitle": "Chief executive",
                      "worksFor": {"@type": "Organization", "name": person["company"]}})
    graph.append({"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": site_url + path} for i, (n, path) in enumerate(crumbs)]})
    return {"@context": "https://schema.org", "@graph": graph}
