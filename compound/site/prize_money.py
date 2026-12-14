"""Prize money database: loads content/prize-money/*.yml into hub, sport and event pages."""
from __future__ import annotations

from urllib.parse import urlsplit

import re

import yaml
from pathlib import Path

HUB_URL = "/sport/prize-money/"
SYMBOLS = {"GBP": "£", "USD": "$", "AUD": "A$", "EUR": "€"}


def money(amount: float, currency: str) -> str:
    return f"{SYMBOLS[currency]}{amount:,.0f}"


def compact(amount: float, currency: str) -> str:
    sym = SYMBOLS[currency]
    if amount >= 1_000_000:
        return f"{sym}{amount / 1_000_000:,.3f}".rstrip("0").rstrip(".") + "m"
    return f"{sym}{amount:,.0f}"


def euro(amount: float, currency: str, rates: dict) -> str:
    value = amount / rates[currency]["rate"]
    return f"€{value / 1_000_000:,.2f}m" if value >= 1_000_000 else f"€{value:,.0f}"


def _check_source(item: dict, where: str) -> None:
    if urlsplit(item.get("url", "")).scheme != "https" or not item.get("title"):
        raise ValueError(f"Prize money source needs a title and https URL: {where}")


def _cover(content, article_slug: str, where: str) -> dict:
    """Reuse the checked-in, credited cover photo of an existing article."""
    text = (content / "sport" / f"{article_slug}.md").read_text(encoding="utf-8")
    meta = yaml.safe_load(re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.DOTALL).group(1))
    image = str(meta.get("image") or "")
    site_dir = Path(__file__).parent
    if not image.startswith("/static/images/") or not (site_dir / image.lstrip("/")).is_file():
        raise ValueError(f"Prize money cover must be a local image: {where}")
    return {"cover": image, "cover_alt": meta.get("image_alt", ""), "cover_credit": meta.get("image_credit", "")}


def load_prize_money(content, article_urls):
    folder = content / "prize-money"
    config_path = folder / "_config.yml"
    if not config_path.is_file():
        return None
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    rates = config["rates"]
    sports = []
    events = []
    for slug, meta in config["sports"].items():
        data_path = folder / f"{slug}.yml"
        if not data_path.is_file():
            continue
        sport = {"slug": slug, **meta, "url": f"{HUB_URL}{slug}/", "events": []}
        for raw in yaml.safe_load(data_path.read_text(encoding="utf-8")) or []:
            where = f"{slug}/{raw.get('slug')}"
            for key in ("slug", "name", "edition", "currency", "summary", "context", "rows", "sources", "checked"):
                if not raw.get(key):
                    raise ValueError(f"Prize money event missing {key}: {where}")
            if raw["currency"] not in rates:
                raise ValueError(f"No exchange rate for {raw['currency']}: {where}")
            for src in raw["sources"]:
                _check_source(src, where)
            for rel in raw.get("related") or []:
                if rel["url"] not in article_urls:
                    raise ValueError(f"Unknown related article for {where}: {rel['url']}")
            cur = raw["currency"]
            rows = []
            for row in raw["rows"]:
                if not isinstance(row.get("amount"), (int, float)) or row["amount"] <= 0:
                    raise ValueError(f"Bad amount in {where}: {row}")
                rows.append({**row, "money": money(row["amount"], cur), "euro": euro(row["amount"], cur, rates),
                             "loser_money": money(row["loser"], cur) if row.get("loser") else "",
                             "loser_euro": euro(row["loser"], cur, rates) if row.get("loser") else ""})
            top_row = max(rows, key=lambda r: r["amount"])
            top = top_row["amount"]
            event = {
                **raw, "sport": slug, "sport_label": meta["label"], "rows": rows,
                "url": f"{HUB_URL}{slug}/{raw['slug']}/", "sport_url": sport["url"],
                "title": f"{raw['name']} prize money {raw['edition']}",
                "top_money": money(top, cur), "top_euro": euro(top, cur, rates), "top_label": top_row["label"],
                "total_money": money(raw["total"], cur) if raw.get("total") else "",
                "total_compact": compact(raw["total"], cur) if raw.get("total") else "",
                "total_euro": euro(raw["total"], cur, rates) if raw.get("total") else "",
                "rate": rates[cur], "checked": raw["checked"].isoformat(),
                "history": [{**h, "money": money(h["total"], cur) if h.get("total") else "",
                             "euro": euro(h["total"], cur, rates) if h.get("total") else "",
                             "winner_money": money(h["winner"], cur) if h.get("winner") else "",
                             "total_short": compact(h["total"], cur) if h.get("total") else "",
                             "winner_short": compact(h["winner"], cur) if h.get("winner") else "",
                             "champion_lines": [c.strip() for c in (h.get("champion") or "").split(" / ") if c.strip()],
                             "basis": h.get("basis", "official")}
                            for h in raw.get("history") or []],
                "history_sources": raw.get("history_sources") or [],
                "has_reported": any(h.get("basis") == "reported" for h in raw.get("history") or []),
                "has_loser": "loser" in (raw.get("columns") or []),
            }
            if event["has_loser"] is False and any(r["loser_money"] for r in rows):
                event["has_loser"] = True
            if raw.get("total") and top_row.get("count") == 1:
                event["winner_share"] = f"{top / raw['total'] * 100:.0f}%"
            if raw.get("cover_from"):
                event.update(_cover(content, raw["cover_from"], where))
            hist = event["history"]
            if len(hist) >= 2 and hist[-2].get("total") and hist[-1].get("total"):
                prev, last = hist[-2], hist[-1]
                event["change"] = {"pct": f"{(last['total'] / prev['total'] - 1) * 100:+.1f}%".replace("+", "up ").replace("-", "down "),
                                   "prev_year": prev["year"], "prev_money": prev["money"], "up": last["total"] >= prev["total"]}
            event["chart"] = bar_chart(event)
            for r in rows:
                r["pct"] = round(r["amount"] / top * 100, 1)
            sport["events"].append(event)
            events.append(event)
        if sport["events"]:
            lead = next((e for e in sport["events"] if e.get("cover")), None)
            sport["cover"] = lead["cover"] if lead else ""
            sport["growth"] = growth_series(sport["events"])
            sport["chart"] = growth_chart(sport["growth"], f'{meta["label"]} prize money growth, first year = 100')
            sports.append(sport)
    seen = set()
    for e in events:
        if e["url"] in seen:
            raise ValueError(f"Duplicate prize money page: {e['url']}")
        seen.add(e["url"])
    return {"sports": sports, "events": events, "checked": config["checked"].isoformat(),
            "rates": rates, "rate_source": config["rate_source"], "url": HUB_URL}


def event_faqs(e: dict) -> list[tuple[str, str]]:
    rate = e["rate"]
    name = e["name"][4:] if e["name"].startswith("The ") else e["name"]
    faqs = [(f"How much does the {name} winner get in {e['edition']}?",
             f"{e['top_label']}: {e['top_money']} (about {e['top_euro']}), according to the published schedule.")]
    if e["total_money"]:
        faqs.append((f"What is the total prize money at the {name}?",
                     f"The {e['edition']} total is {e['total_money']} (about {e['total_euro']})."))
    faqs.append(("Where do these figures come from?",
                 "From " + "; ".join(s["title"] for s in e["sources"]) + f". Last checked {e['checked']}."))
    faqs.append(("How are the euro amounts worked out?",
                 f"We divide the {e['currency']} amount by the ECB reference rate of {rate['rate']} on {rate['date'].isoformat()}. "
                 "They are approximate and not the amounts players receive."))
    return faqs


PALETTE = ["#214b38", "#9a4f37", "#755436", "#715e88", "#2f6a50", "#b08a2e", "#3b6a8f", "#8a3b5c"]


MIN_CHART_YEARS = 4


def _nice_step(raw: float) -> float:
    import math
    mag = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag:
            return m * mag
    return 10 * mag


def bar_chart(event: dict) -> str:
    """Server-rendered SVG line chart: a point for every verified year (total, plus winner's prize when verified).

    Needs at least MIN_CHART_YEARS verified years; otherwise the table is shown on its own.
    """
    hist = event["history"]
    n_total = sum(1 for h in hist if h.get("total"))
    n_winner = sum(1 for h in hist if h.get("winner"))
    key = "total" if n_total >= MIN_CHART_YEARS else "winner"
    pts = [dict(h, total=h[key]) if key == "winner" else h for h in hist if h.get(key)]
    if len(pts) < MIN_CHART_YEARS:
        return ""
    event["chart_key"] = key
    cur = event["currency"]
    w, h, left, right, top, bottom = 480, 300, 52, 16, 28, 40
    raw_max = max(p["total"] for p in pts)
    step = _nice_step(raw_max / 4)
    mx = step * (int(raw_max / step) + 1)
    ticks = [step * k for k in range(int(mx / step) + 1)]
    iw, ih = w - left - right, h - top - bottom
    n = len(pts)
    xs = [left + iw * (i / (n - 1)) for i in range(n)]
    yv = lambda v: top + ih * (1 - v / mx)
    short = n > 6
    sym0 = SYMBOLS[cur] + "0"
    out = [f'<svg class="pm-chart" viewBox="0 0 {w} {h}" role="img" aria-labelledby="pmc-t pmc-d" preserveAspectRatio="xMidYMid meet">',
           f'<title id="pmc-t">{event["name"]} prize money by year</title>',
           f'<desc id="pmc-d">Total prize money in {cur}: ' + "; ".join(f'{p["year"]} {p["money"]}' for p in pts) + ".</desc>"]
    for tv in ticks:
        y = top + ih * (1 - tv / mx)
        out.append(f'<line x1="{left}" x2="{w - right}" y1="{y:.1f}" y2="{y:.1f}" class="pm-grid-line"/>'
                   f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" class="pm-axis">{compact(tv, cur) if tv else sym0}</text>')
    line = " ".join(f"{x:.1f},{yv(p['total']):.1f}" for x, p in zip(xs, pts))
    out.append(f'<polygon points="{xs[0]:.1f},{top + ih:.1f} {line} {xs[-1]:.1f},{top + ih:.1f}" class="pm-area"/>')
    out.append(f'<polyline points="{line}" class="pm-line-total"/>')
    win = [(x, p) for x, p in zip(xs, pts) if p.get("winner")] if key == "total" else []
    if len(win) >= 2:
        out.append('<polyline points="' + " ".join(f"{x:.1f},{yv(p['winner']):.1f}" for x, p in win) + '" class="pm-line-winner"/>')
    top_i = max(range(n), key=lambda i: pts[i]["total"])
    for i, (x, p) in enumerate(zip(xs, pts)):
        rep = p.get("basis") == "reported"
        out.append(f'<circle cx="{x:.1f}" cy="{yv(p["total"]):.1f}" r="4.5" class="pm-dot{" pm-dot-rep" if rep else ""}"><title>{p["year"]}{": " + p["champion"] if p.get("champion") else ""}, {"total " + p["money"] if key == "total" else "winner prize " + money(p["total"], cur)} ({"reported" if rep else "organiser"})</title></circle>')
        if key == "total" and p.get("winner") and len(win) >= 2:
            out.append(f'<circle cx="{x:.1f}" cy="{yv(p["winner"]):.1f}" r="3.5" class="pm-dot-w"><title>{p["year"]} winner: {p["winner_money"]}</title></circle>')
        if i in (0, n - 1, top_i):
            anchor = "start" if i == 0 else ("end" if i == n - 1 else "middle")
            out.append(f'<text x="{x:.1f}" y="{yv(p["total"]) - 10:.1f}" text-anchor="{anchor}" class="pm-val">{compact(p["total"], cur)}</text>')
        if not short or i % 2 == (n - 1) % 2:
            label = f"\u2019{str(p['year'])[2:4]}" if short else str(p["year"])
            anchor = "end" if (i == n - 1 and len(label) > 4) else ("start" if (i == 0 and len(label) > 4) else "middle")
            out.append(f'<text x="{x:.1f}" y="{h - 14}" text-anchor="{anchor}" class="pm-axis">{label}</text>')
    out.append("</svg>")
    return "".join(out)


def growth_chart(series: list[dict], title: str) -> str:
    """Server-rendered SVG lines of growth (year-one total = 100). series: [{name, color, points:[(year,total)]}]."""
    series = [s for s in series if len(s["points"]) >= MIN_CHART_YEARS]
    if not series:
        return ""
    years = sorted({int(str(y)[:4]) for s in series for y, _ in s["points"]})
    w, h, left, bottom, top, right = 640, 320, 44, 30, 16, 12
    vals = [t / s["points"][0][1] * 100 for s in series for _, t in s["points"]]
    lo, hi = 100, max(vals) * 1.05
    x_of = lambda yr: left + (w - left - right) * ((yr - years[0]) / max(1, years[-1] - years[0]))
    y_of = lambda v: top + (h - top - bottom) * (1 - (v - lo) / (hi - lo))
    out = [f'<svg class="pm-chart" viewBox="0 0 {w} {h}" role="img" aria-label="{title}" preserveAspectRatio="xMidYMid meet"><title>{title}</title>']
    for v in (lo, (lo + hi) / 2, hi):
        out.append(f'<line x1="{left}" x2="{w - right}" y1="{y_of(v):.1f}" y2="{y_of(v):.1f}" class="pm-grid-line"/>'
                   f'<text x="{left - 6}" y="{y_of(v) + 4:.1f}" text-anchor="end" class="pm-axis">{v:.0f}</text>')
    for yr in years:
        out.append(f'<text x="{x_of(yr):.1f}" y="{h - 8}" text-anchor="middle" class="pm-axis">{yr}</text>')
    for s in series:
        base = s["points"][0][1]
        pts = " ".join(f'{x_of(int(str(y)[:4])):.1f},{y_of(t / base * 100):.1f}' for y, t in s["points"])
        out.append(f'<polyline points="{pts}" fill="none" stroke="{s["color"]}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')
        ly, lt = s["points"][-1]
        out.append(f'<circle cx="{x_of(int(str(ly)[:4])):.1f}" cy="{y_of(lt / base * 100):.1f}" r="3.5" fill="{s["color"]}"/>')
    out.append("</svg>")
    return "".join(out)


def growth_series(events: list[dict], start: int = 0) -> list[dict]:
    out = []
    for i, e in enumerate(events):
        pts = [(int(str(h["year"])[:4]), h["total"]) for h in e["history"] if h.get("total")]
        if len(pts) >= MIN_CHART_YEARS:
            out.append({"name": e["name"], "url": e["url"], "color": PALETTE[(start + i) % len(PALETTE)], "points": pts,
                        "growth": f'{(pts[-1][1] / pts[0][1] - 1) * 100:+.0f}%', "span": f"{pts[0][0]}–{pts[-1][0]}"})
    return out
