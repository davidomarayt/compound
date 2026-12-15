#!/usr/bin/env python3
"""Collect CEO share holdings and sales from SEC Form 4 filings for the people hub.

For each person in content/people/roster.yml: find their SEC owner id from a Form 4 the company
filed naming them as chief executive, then read their own Form 4 filings for that company.
Only what the filings state is kept. Output: content/people/insider.json.
"""
from __future__ import annotations

import html
import json
import re
import sys
import time
import urllib.request
from datetime import date, timedelta
from pathlib import Path

import yaml

UA = {"User-Agent": "Compound.ie research research@compound.ie"}
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content" / "people" / "insider.json"
WINDOW_DAYS = 365
CEO_RE = re.compile(r"chief executive|\bceo\b", re.I)
_cache: dict[str, str] = {}


def get(url: str) -> str:
    if url in _cache:
        return _cache[url]
    time.sleep(0.15)
    for attempt in range(4):
        try:
            _cache[url] = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode("utf8", "ignore")
            return _cache[url]
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))


def prefetch(urls: list[str]) -> None:
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(get, urls))


def form4_url(cik: int, acc: str, doc: str) -> str:
    return f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{doc.split('/')[-1]}"


def val(block: str, tag: str):
    m = re.search(rf"<{tag}>\s*<value>([^<]*)</value>", block) or re.search(rf"<{tag}>([^<]*)</{tag}>", block)
    return html.unescape(m.group(1).strip()) if m else None


def find_owner(issuer_cik: int, surname: str, recent: dict) -> tuple[str, str] | None:
    idx = [i for i, f in enumerate(recent["form"]) if f == "4"][:400]
    for start in range(0, len(idx), 40):  # newest first, in batches, stop at the first match
        prefetch([form4_url(issuer_cik, recent["accessionNumber"][i], recent["primaryDocument"][i]) for i in idx[start:start + 40]])
        hit = _scan(issuer_cik, surname, recent, idx[start:start + 40])
        if hit:
            return hit
    return None


def _scan(issuer_cik, surname, recent, batch):
    for i in batch:
        x = get(form4_url(issuer_cik, recent["accessionNumber"][i], recent["primaryDocument"][i]))
        name = (re.search(r"<rptOwnerName>([^<]+)", x) or [None, ""])[1]
        title = html.unescape(" ".join(re.findall(r"<officerTitle>([^<]*)", x)))
        if surname.lower() in re.split(r"[\s,.]+", name.lower()) and CEO_RE.search(title):
            return re.search(r"<rptOwnerCik>([^<]+)", x).group(1), name
    return None


def parse_filing(x: str, filed: str, acc: str, url: str) -> tuple[list, list]:
    holdings, sales = [], []
    plan = bool(re.search(r"<aff10b5One>\s*(1|true)", x))
    for kind in ("nonDerivativeTransaction", "nonDerivativeHolding"):
        for blk in re.findall(rf"<{kind}>(.*?)</{kind}>", x, re.S):
            sec = val(blk, "securityTitle")
            post = val(blk, "sharesOwnedFollowingTransaction")
            nature = val(blk, "directOrIndirectOwnership")
            how = val(blk, "natureOfOwnership") or ""
            d = val(blk, "transactionDate") or filed
            if not sec or post is None:
                continue
            holdings.append({"security": sec, "held_how": "Direct" if nature == "D" else ("Indirect: " + html.unescape(how) if how else "Indirect"),
                             "shares": float(post), "date": d, "filed": filed, "accession": acc, "url": url})
            if kind == "nonDerivativeTransaction" and val(blk, "transactionCode") == "S" and val(blk, "transactionAcquiredDisposedCode") == "D":
                sh, pr = val(blk, "transactionShares"), val(blk, "transactionPricePerShare")
                if sh and pr:
                    sales.append({"security": sec, "date": d, "shares": float(sh), "price": float(pr), "plan_10b5_1": plan,
                                  "held_how": holdings[-1]["held_how"], "accession": acc, "url": url})
    return holdings, sales


def collect(issuer_cik: int, slug: str, owner_cik: str) -> dict:
    sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(owner_cik):010d}.json"))
    rec = sub["filings"]["recent"]
    start = (date.today() - timedelta(days=WINDOW_DAYS)).isoformat()
    holdings, sales, seen = {}, [], 0
    order = sorted((i for i, f in enumerate(rec["form"]) if f == "4" and rec["filingDate"][i] >= start),
                   key=lambda i: (rec["filingDate"][i], rec["accessionNumber"][i]))
    prefetch([form4_url(int(owner_cik), rec["accessionNumber"][i], rec["primaryDocument"][i]) for i in order])
    for i in order:
        url = form4_url(int(owner_cik), rec["accessionNumber"][i], rec["primaryDocument"][i])
        x = get(url)
        if f"<issuerCik>{issuer_cik:010d}</issuerCik>" not in x and f"<issuerCik>{issuer_cik}</issuerCik>" not in x:
            continue
        seen += 1
        h, s = parse_filing(x, rec["filingDate"][i], rec["accessionNumber"][i], url)
        for row in h:
            holdings[(row["security"], row["held_how"])] = row  # later filings and rows overwrite earlier ones
        sales.extend(s)
    return {"owner_cik": owner_cik, "window_start": start, "filings_read": seen,
            "holdings": sorted(holdings.values(), key=lambda r: -r["shares"]), "sales": sales}


def main(only: list[str]) -> None:
    roster = yaml.safe_load((ROOT / "content" / "people" / "roster.yml").read_text(encoding="utf-8"))
    ciks = json.loads((ROOT / "content" / "people" / "ciks.json").read_text())
    out = json.loads(OUT.read_text()) if OUT.exists() else {}
    for p in roster:
        if only and p["slug"] not in only:
            continue
        cik = ciks[p["ticker"]]
        sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json"))
        owner = find_owner(cik, p["slug"].split("-")[-1], sub["filings"]["recent"])
        if not owner:
            print(p["slug"], "owner not found")
            out.pop(p["slug"], None)
            continue
        rec = collect(cik, p["slug"], owner[0])
        rec["owner_name"] = owner[1]
        out[p["slug"]] = rec
        print(p["slug"], owner, rec["filings_read"], len(rec["holdings"]), len(rec["sales"]), flush=True)
    OUT.write_text(json.dumps({"checked": date.today().isoformat(), "people": out}, indent=1, sort_keys=True)) if False else None
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1:])
