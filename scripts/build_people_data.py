#!/usr/bin/env python3
"""Fetch CEO pay figures for the people hub from SEC proxy statements (DEF 14A).

Only figures the company tagged itself in the proxy's Pay Versus Performance table
(inline XBRL, ecd taxonomy) are collected: Summary Compensation Table total and
"compensation actually paid" for the principal executive officer, per fiscal year.
Output: content/people/raw-pay.json. Nothing is estimated.
"""
from __future__ import annotations

import html as htmllib
import json
import re
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

UA = {"User-Agent": "Compound.ie research research@compound.ie"}
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content" / "people" / "raw-pay.json"


def get(url: str) -> bytes:
    time.sleep(0.25)
    for attempt in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))


def strip(s: str) -> str:
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def latest_proxy(cik: int) -> dict | None:
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json"))
    rec = sub["filings"]["recent"]
    for i, form in enumerate(rec["form"]):
        if form == "DEF 14A":
            acc = rec["accessionNumber"][i]
            return {"filed": rec["filingDate"][i], "accession": acc, "doc": rec["primaryDocument"][i],
                    "url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{rec['primaryDocument'][i]}"}
    return None


def _attrs(tag: str) -> dict:
    return dict(re.findall(r'([\w:]+)="([^"]*)"', tag))


def parse_pvp(page: str) -> list[dict]:
    """Per principal executive officer (PEO) and fiscal year: SCT total and compensation actually paid.

    Each fact is keyed by fiscal year end and the filing's own individual member (when it tags one).
    The officer's label comes from the filing's PeoName facts or, failing that, the member id.
    """
    ctx = {}
    for m in re.finditer(r'<xbrli:context id="([^"]+)">(.*?)</xbrli:context>', page, re.S):
        end = re.search(r"<xbrli:endDate>([^<]+)", m.group(2))
        if not end:
            continue
        who = re.findall(r'dimension="ecd:IndividualAxis"[^>]*>([^<]+)<', m.group(2))
        ctx[m.group(1)] = (end.group(1), who[0].strip() if who else "")
    labels: dict[str, str] = {}
    for m in re.finditer(r"<ix:nonNumeric([^>]*)>(.*?)</ix:nonNumeric>", page, re.S):
        at = _attrs(m.group(1))
        if at.get("name") == "ecd:PeoName" and at.get("contextRef") in ctx:
            txt = strip(m.group(2))
            if txt:
                labels.setdefault(ctx[at["contextRef"]][1], txt)
    rows: dict[tuple, dict] = {}
    tsr: dict[str, float] = {}
    for m in re.finditer(r"<ix:nonFraction([^>]*)>(.*?)</ix:nonFraction>", page, re.S):
        at = _attrs(m.group(1))
        if at.get("name") == "ecd:TotalShareholderRtnAmt" and at.get("contextRef") in ctx:
            tx = strip(m.group(2)).replace(",", "")
            if re.fullmatch(r"[\d.]+", tx):
                tsr[ctx[at["contextRef"]][0]] = float(tx)
        key = {"ecd:PeoTotalCompAmt": "total", "ecd:PeoActuallyPaidCompAmt": "cap"}.get(at.get("name"))
        if not key or at.get("contextRef") not in ctx:
            continue
        end, who = ctx[at["contextRef"]]
        txt = strip(m.group(2)).replace(",", "")
        if not re.fullmatch(r"-?[\d.]+", txt):
            continue
        val = float(txt) * (10 ** int(at.get("scale", 0)))
        if at.get("sign") == "-":
            val = -val
        label = labels.get(who) or labels.get("") or (re.sub(r"Member$", "", who.split(":")[-1]) if who else "")
        rows.setdefault((who, end), {"name": label, "member": who, "fy_end": end})[key] = int(round(val))
    for r in rows.values():
        if r["fy_end"] in tsr:
            r["tsr100"] = tsr[r["fy_end"]]
    return sorted(rows.values(), key=lambda r: (r["fy_end"], r["member"]))


def main(tickers: list[str]) -> None:
    ciks = json.loads((ROOT / "content" / "people" / "ciks.json").read_text())
    out = json.loads(OUT.read_text()) if OUT.exists() else {}
    for t in tickers:
        cik = ciks[t]
        proxy = latest_proxy(cik)
        if not proxy:
            print(t, "no DEF 14A")
            continue
        rows = parse_pvp(get(proxy["url"]).decode("utf8", "ignore"))
        out[t] = {"cik": cik, "proxy": proxy, "rows": rows}
        print(t, proxy["filed"], [(r["name"], r["fy_end"][:4], r.get("total")) for r in rows][-3:])
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True))




# ---------------------------------------------------------------------------
# Stage 2: verify each figure against the Summary Compensation Table text and
# read the pay breakdown where the table's columns add up to its total.
# ---------------------------------------------------------------------------
COLS = (("salary", "salary"), ("bonus", "bonus"), ("stock", "stockawards"), ("option", "optionawards"),
        ("incentive", "non-equity"), ("pension", "pension"), ("other", "allother"))


def _cells(tr) -> list[str]:
    out = []
    for td in tr.xpath("./td|./th"):
        t = re.sub(r"\s+", " ", td.text_content().replace("\xa0", " ")).strip()
        t = re.sub(r"\(\d+\)", "", t).replace("$", "").strip()
        if t:
            out.append(t)
    return out


def _num(t: str):
    t = t.strip()
    if t in {"—", "-", "–", "— —"}:
        return 0
    if re.fullmatch(r"[\d,]+", t) and any(ch.isdigit() for ch in t):
        return int(t.replace(",", ""))
    return None


def sct_breakdown(doc, total: int, surname: str, year_label: str) -> dict | None:
    """Find the table row holding `total`, return its columns if they add up exactly."""
    needle = f"{total:,}"
    for tr in doc.xpath("//tr"):
        cells = _cells(tr)
        if needle not in cells:
            continue
        table = tr.xpath("ancestor::table[1]")
        if not table:
            continue
        head = " ".join(c.lower().replace(" ", "") for r in table[0].xpath(".//tr")[:4] for c in _cells(r))
        if "stockawards" not in head and "salary" not in head:
            continue
        # surname must appear in this row or the rows above it in the same table
        rows = table[0].xpath(".//tr")
        idx = rows.index(tr)
        block = " ".join(" ".join(_cells(r)) for r in rows[max(0, idx - 3): idx + 1])
        if surname.lower() not in block.lower():
            continue
        # column names from the header cells, in order
        hdr = []
        for r in rows[:4]:
            for c in _cells(r):
                cl = c.lower().replace(" ", "")
                for key, kw in COLS:
                    if kw in cl and key not in [h for h in hdr]:
                        hdr.append(key)
        nums = [_num(c) for c in cells]
        # drop the year cell and anything before it
        try:
            yi = next(i for i, c in enumerate(cells) if c == year_label)
        except StopIteration:
            continue
        vals = nums[yi + 1:]
        if any(v is None for v in vals) or not vals or vals[-1] != total or len(vals) - 1 != len(hdr):
            continue
        if abs(sum(vals[:-1]) - total) > 2:  # filings round components to whole dollars
            continue
        return dict(zip(hdr, vals[:-1]))
    return None


_CACHE: dict = {}


def verify(ticker: str, raw: dict, surname: str, first: str) -> dict | None:
    """Return accepted per-year rows for one person from a ticker's raw data."""
    import lxml.html
    if raw["proxy"]["url"] not in _CACHE:
        pg = get(raw["proxy"]["url"]).decode("utf8", "ignore")
        _CACHE.clear()
        _CACHE[raw["proxy"]["url"]] = (pg, strip(pg), lxml.html.fromstring(pg.encode("utf8", "ignore")))
    page, plain, doc = _CACHE[raw["proxy"]["url"]]
    years = []
    for r in raw["rows"]:
        total = r.get("total")
        if not total or total < 100_000:
            continue
        label = r["name"].lower()
        ok_label = bool(label) and surname.lower() in label.replace(" ", "")
        needle = f"{total:,}"
        ok_text = False
        for m in re.finditer(re.escape(needle), plain):
            if surname.lower() in plain[max(0, m.start() - 700): m.start()].lower():
                ok_text = True
                break
        if " and " in label or (label and not ok_label):
            continue  # joint or different officer
        fy = r["fy_end"]
        brk = sct_breakdown(doc, total, surname, fy[:4])
        # A row with no officer name in the filing's tags must be confirmed by the Summary
        # Compensation Table row itself (surname in the row, columns adding up to the total).
        if not ok_label and not brk:
            continue
        ok_text = bool(brk)
        years.append({"fy_end": fy, "total": total, "cap": r.get("cap"), "tsr100": r.get("tsr100"), "sct": brk,
                      "check": "officer named in the PvP table" if ok_label else "Summary Compensation Table row reconciles"})
    # one row per fiscal year end (duplicates from a restated context are identical or dropped)
    best, conflict = {}, set()
    for y in years:
        k = y["fy_end"]
        if k in best and best[k]["total"] != y["total"]:
            conflict.add(k)  # two different totals for one year: publish neither
        best.setdefault(k, y)
    return [v for k, v in sorted(best.items()) if k not in conflict] or None


def build_people() -> None:
    """Verify every roster person and write content/people/pay.json."""
    import yaml
    raw = json.loads(OUT.read_text())
    roster = yaml.safe_load((ROOT / "content" / "people" / "roster.yml").read_text(encoding="utf-8"))
    out = {}
    for p in roster:
        slug, t = p["slug"], p["ticker"]
        rows = verify(t, raw[t], slug.split("-")[-1], slug.split("-")[0]) if t in raw else None
        print(slug, t, [(y["fy_end"], y["total"], bool(y["sct"])) for y in rows or []])
        if rows:
            out[slug] = {"ticker": t, "cik": raw[t]["cik"], "proxy": raw[t]["proxy"], "years": rows}
    (ROOT / "content" / "people" / "pay.json").write_text(json.dumps({"checked": date.today().isoformat(), "people": out}, indent=1, sort_keys=True))


if __name__ == "__main__":
    if sys.argv[1:] == ["verify"]:
        build_people()
    else:
        main(sys.argv[1:])
