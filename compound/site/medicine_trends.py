"""Static, no-JS charts of Irish prescribing trends for the medicines hub and guides.

Data: HSE Primary Care Reimbursement Service (PCRS) Pharmacy Reports. Each month and
scheme lists only its top 100 products, so a medicine can be missing for a month. Gaps are
shown as gaps: nothing is filled in or estimated. Built by scripts/build_medicine_trends.py.
"""
import csv
import json
import re
from html import escape
from pathlib import Path

SCHEMES = {
    "GMS": ("Medical card (GMS)", "#365e4f"),
    "DPS": ("Drugs Payment Scheme", "#a8682f"),
    "LTI": ("Long Term Illness scheme", "#715e88"),
}
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
W, H, PAD_L, PAD_R, PAD_T, PAD_B = 720, 280, 54, 16, 14, 30
BREAK_AFTER_MONTHS = 6


def month_label(ym: str) -> str:
    return f"{MONTHS[int(ym[4:]) - 1]} {ym[:4]}"


def _idx(ym: str) -> int:
    return int(ym[:4]) * 12 + int(ym[4:]) - 1


def _short(n: float, euro: bool = False) -> str:
    prefix = "€" if euro else ""
    if n >= 1_000_000:
        return f"{prefix}{n / 1_000_000:.1f}".rstrip("0").rstrip(".") + "m"
    if n >= 1_000:
        return f"{prefix}{n / 1_000:.0f}k"
    return f"{prefix}{n:.0f}"


def fmt_int(n: float) -> str:
    return f"{round(n):,}"


def fmt_eur(n: float) -> str:
    return f"€{round(n):,}"


def load_trends(content_dir: Path) -> dict | None:
    path = Path(content_dir) / "medicine-trends.json"
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def load_rows(data_dir: Path) -> list[dict]:
    path = Path(data_dir) / "pcrs-top100-monthly.csv"
    if not path.is_file():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return [{"scheme": r["scheme"], "month": r["month"], "product": r["product"],
                 "items": int(r["items"]), "cost": int(float(r["ingredient_cost_eur"]))}
                for r in csv.DictReader(handle)]


def _nice_max(value: float) -> float:
    if value <= 0:
        return 1
    magnitude = 10 ** (len(str(int(value))) - 1)
    for step in (1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        if value <= step * magnitude:
            return step * magnitude
    return 10 * magnitude


def line_chart(series: dict, field: int, title: str, euro: bool, unit: str) -> str:
    """series: {scheme: [[month, items, cost], ...]}; field 1 = items, 2 = cost."""
    points = {s: [(_idx(r[0]), r[field], r[0]) for r in rows] for s, rows in series.items() if rows}
    if not points:
        return ""
    lo = min(p[0][0] for p in points.values())
    hi = max(p[-1][0] for p in points.values())
    lo = (lo // 12) * 12  # start on 1 January
    top = _nice_max(max(v for pts in points.values() for _, v, _ in pts))
    plot_w, plot_h = W - PAD_L - PAD_R, H - PAD_T - PAD_B

    def x(i):
        return PAD_L + (i - lo) / max(hi - lo, 1) * plot_w

    def y(v):
        return PAD_T + plot_h - v / top * plot_h

    parts = [f'<svg class="mt-chart" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}" focusable="false">',
             f"<title>{escape(title)}</title>"]
    for k in range(5):
        v = top * k / 4
        parts.append(f'<line class="mt-grid" x1="{PAD_L}" x2="{W - PAD_R}" y1="{y(v):.1f}" y2="{y(v):.1f}"/>')
        parts.append(f'<text class="mt-axis" x="{PAD_L - 8}" y="{y(v) + 4:.1f}" text-anchor="end">{_short(v, euro)}</text>')
    year = lo // 12
    while year * 12 <= hi:
        gx = x(year * 12)
        if gx <= W - PAD_R + 1:
            parts.append(f'<text class="mt-axis" x="{gx:.1f}" y="{H - 8}" text-anchor="middle">{year}</text>')
            parts.append(f'<line class="mt-tick" x1="{gx:.1f}" x2="{gx:.1f}" y1="{PAD_T + plot_h}" y2="{PAD_T + plot_h + 4}"/>')
        year += 1 if hi - lo < 90 else 2
    for scheme, pts in points.items():
        color = SCHEMES[scheme][1]
        segment, segments = [], []
        for pt in pts:
            if segment and pt[0] - segment[-1][0] > BREAK_AFTER_MONTHS:
                segments.append(segment)
                segment = []
            segment.append(pt)
        segments.append(segment)
        for seg in segments:
            if len(seg) == 1:
                parts.append(f'<circle cx="{x(seg[0][0]):.1f}" cy="{y(seg[0][1]):.1f}" r="2.5" fill="{color}"/>')
            else:
                coords = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v, _ in seg)
                parts.append(f'<polyline class="mt-line" fill="none" stroke="{color}" points="{coords}"/>')
        li, lv, lm = pts[-1]
        parts.append(f'<circle cx="{x(li):.1f}" cy="{y(lv):.1f}" r="3.6" fill="{color}"/>')
    parts.append("</svg>")
    legend = "".join(f'<span><i style="background:{SCHEMES[s][1]}"></i>{SCHEMES[s][0]}</span>' for s in points)
    return (f'<figure class="mt-figure"><figcaption>{escape(title)} <small>{escape(unit)}</small></figcaption>'
            f'{"".join(parts)}<div class="mt-legend">{legend}</div></figure>')


def _year_ago(rows: list, ym: str):
    target = _idx(ym) - 12
    for r in rows:
        if abs(_idx(r[0]) - target) <= 1:
            return r
    return None


def stat_cards(series: dict) -> str:
    cards = []
    for scheme, rows in series.items():
        if not rows:
            continue
        month, items, cost = rows[-1]
        prior = _year_ago(rows, month)
        change = ""
        if prior and prior[1]:
            pct = (items - prior[1]) / prior[1] * 100
            change = f'<span class="mt-delta">{pct:+.0f}% items vs {month_label(prior[0])}</span>'
        per_item = f"<span>{fmt_eur(cost / items)} ingredient cost per item</span>" if items else ""
        cards.append(
            f'<div class="mt-card" style="--mt-accent:{SCHEMES[scheme][1]}">'
            f"<h3>{SCHEMES[scheme][0]}</h3><p class=\"mt-big\">{fmt_int(items)}<small> items in {month_label(month)}</small></p>"
            f"<p>{fmt_eur(cost)} ingredient cost</p><p class=\"mt-sub\">{per_item}{change}</p></div>")
    return f'<div class="mt-cards">{"".join(cards)}</div>'


def headline(name: str, series: dict) -> str:
    bits = []
    for scheme in ("LTI", "GMS", "DPS"):
        rows = series.get(scheme)
        if rows:
            month, items, cost = rows[-1]
            bits.append((scheme, month, items, cost))
    if not bits:
        return ""
    scheme, month, items, cost = max(bits, key=lambda b: b[3])
    label = SCHEMES[scheme][0]
    return (f"In {month_label(month)}, {label} pharmacies claimed {fmt_int(items)} items of {name.lower()} "
            f"at an HSE ingredient cost of {fmt_eur(cost)}.")


def data_table(series: dict) -> str:
    months = sorted({r[0] for rows in series.values() for r in rows}, reverse=True)
    lookup = {s: {r[0]: r for r in rows} for s, rows in series.items()}
    head = "".join(f"<th scope=\"col\">{SCHEMES[s][0]} items</th><th scope=\"col\">{SCHEMES[s][0]} cost</th>" for s in series)
    body = []
    for m in months:
        cells = []
        for s in series:
            r = lookup[s].get(m)
            cells.append(f"<td>{fmt_int(r[1])}</td><td>{fmt_eur(r[2])}</td>" if r else "<td>–</td><td>–</td>")
        body.append(f"<tr><th scope=\"row\">{month_label(m)}</th>{''.join(cells)}</tr>")
    return (f'<details class="mt-table"><summary>See the monthly figures</summary><div class="mt-scroll"><table>'
            f'<thead><tr><th scope="col">Month</th>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div></details>')


NOTE = ("These are HSE Primary Care Reimbursement Service figures for prescriptions dispensed by pharmacies under three "
        "public schemes: medical card (GMS), Drugs Payment Scheme (DPS) and Long Term Illness (LTI). They do not include "
        "private prescriptions or medicines bought without a prescription. “Ingredient cost” is what the HSE reimburses for the "
        "medicine itself, before pharmacy fees. It is not the price a patient pays. The HSE lists each scheme’s top 100 products each "
        "month, so a gap means this medicine was outside the top 100 that month or the month was not published. We have not filled any gaps. "
        "May and June 2021 are left out of every chart: the HSE’s May 2021 figures are almost empty and June is unusually high, "
        "consistent with late claims.")


def medicine_block(slug: str, name: str, trends: dict) -> str:
    entry = trends["products"].get(slug)
    if not entry or not entry["series"]:
        return ""
    name = re.sub(r"\s*\(.*?\)", "", entry["product"]).replace(" Sodium", "")
    series = entry["series"]
    meta = trends["meta"]
    intro = headline(entry["product"], series)
    first = min(r[0] for rows in series.values() for r in rows)
    return (
        f'<section class="mt-block" id="money-behind-{escape(slug)}" aria-labelledby="mt-h-{escape(slug)}">'
        f'<p class="mt-kicker">The Money Behind The Medicines</p>'
        f'<h2 id="the-money-behind-{escape(slug)}">How much {escape(name.lower())} does Ireland use, and what does it cost?</h2>'
        f'<p class="mt-lede">{escape(intro)} The charts below go back to {month_label(first)}.</p>'
        f"{stat_cards(series)}"
        f'{line_chart(series, 1, f"{name}: prescription items per month", False, "items claimed by pharmacies")}'
        f'{line_chart(series, 2, f"{name}: HSE ingredient cost per month", True, "ingredient cost in euro")}'
        f"{data_table(series)}"
        f'<p class="mt-note">{escape(NOTE)} Source: <a href="{escape(meta["source_url"])}">HSE PCRS pharmacy reports</a>, '
        f'retrieved {escape(meta["retrieved"])}.</p></section>'
    )


NOT_MEDICINES = ("requisite", "needle", "syringe", "lancet", "diagnostic", "nutritional", "sensor", "monitoring",
                 "dressing", "appliance", "strip")


def is_medicine(product: str) -> bool:
    return not any(word in product.lower() for word in NOT_MEDICINES)


def hub_panels(trends: dict, rows: list[dict]) -> dict:
    """Aggregates for the hub, all computed from the HSE rows."""
    if not rows:
        return {}
    latest = trends["meta"]["latest_month"]
    cost_rows = []
    by_key = {}
    for r in rows:
        by_key[(r["scheme"], r["month"], r["product"])] = r
    for scheme in ("GMS", "LTI"):
        month = latest[scheme]
        top = sorted((r for r in rows if r["scheme"] == scheme and r["month"] == month and is_medicine(r["product"])), key=lambda r: -r["cost"])[:10]
        cost_rows.append({"scheme": scheme, "label": SCHEMES[scheme][0], "month": month_label(month),
                          "rows": [{"product": r["product"], "items": r["items"], "cost": r["cost"],
                                    "per_item": r["cost"] / r["items"] if r["items"] else 0} for r in top]})
    spotlight = {}
    sema = trends["products"].get("semaglutide", {}).get("series", {}).get("LTI")
    if sema:
        first, last = sema[0], sema[-1]
        spotlight = {
            "chart": line_chart({"LTI": sema}, 1, "Semaglutide: prescription items per month, Long Term Illness scheme", False,
                                "items claimed by pharmacies"),
            "first_month": month_label(first[0]), "first_items": fmt_int(first[1]),
            "last_month": month_label(last[0]), "last_items": fmt_int(last[1]), "last_cost": fmt_eur(last[2]),
            "multiple": round(last[1] / first[1]) if first[1] else None,
        }
    return {"top_cost": cost_rows, "spotlight": spotlight}
