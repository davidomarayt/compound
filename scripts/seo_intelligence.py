#!/usr/bin/env python3
"""Offline, private Search Console CSV opportunity register; never publishes data."""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

FILES = {"Chart.csv":"Date", "Pages.csv":"Top pages", "Queries.csv":"Top queries",
         "Countries.csv":"Country", "Devices.csv":"Device", "Search appearance.csv":"Search Appearance"}
RULES_PATH = Path(__file__).with_name("seo_intelligence_rules.tsv")


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def clean(rows, key):
    result = []
    for row in rows:
        label = row[key].strip()
        clicks, impressions = int(row["Clicks"]), int(row["Impressions"])
        if clicks < 0 or impressions < 0 or clicks > impressions:
            raise ValueError(f"Invalid clicks/impressions for {key}")
        position = float(row["Position"]) if row["Position"] else None
        if position is not None and position < 1:
            raise ValueError(f"Invalid average position for {key}")
        result.append(dict(label=label, clicks=clicks, impressions=impressions,
                           ctr=clicks/impressions if impressions else None, position=position))
    return result


def base_path(url):
    value = urlsplit(url)
    if value.scheme != "https" or value.netloc.lower() != "compound.ie" or value.query or value.fragment:
        return None
    return value.path or "/"


def planning_target(position):
    if position is None:
        return None
    if 1 <= position <= 3:
        return .025
    if 3 < position <= 10:
        return .015
    if 10 < position <= 20:
        return .0075
    return None


def page_action(path):
    if path.startswith(("/health/", "/health-")) or any(x in path for x in ("weight-loss", "pregnancy", "standard-drinks")):
        return "Verify query intent; source-reviewed direct answer, medical accuracy and appropriate safety context; improve snippet without health promises."
    if path.startswith("/news/"):
        return "Check whether story is still current; correct figures/status, add direct dated answer and relevant links; preserve URL and publication date."
    if "calculator" in path:
        return "Inspect page-filtered queries; verify calculator and inputs, improve title/direct answer, worked example and relevant tool/guide links."
    if path.startswith(("/wealth/", "/life/")):
        return "Inspect page-filtered queries; update evidence and dates, strengthen direct answer, comparison/example and relevant links."
    return "Review hub intent, descriptive heading, relevant landing links, indexability and snippet."


def page_queue(pages):
    base, excluded, seen = [], [], set()
    for row in pages:
        path = base_path(row["label"])
        if path is None or path in seen:
            excluded.append(row)
            continue
        seen.add(path)
        pos = row["position"]
        target = planning_target(pos)
        gap = max(0, row["impressions"]*target-row["clicks"]) if target is not None else None
        bucket = "CTR / answer improvement" if pos is not None and pos <= 10 else "Ranking / intent" if pos is not None and pos <= 20 else "Longer-term ranking"
        base.append(dict(**row, path=path, target_ctr=target, scenario_extra_clicks=round(gap, 2) if gap is not None else None, action=page_action(path), bucket=bucket))
    wins = sorted((p for p in base if p["impressions"] >= 100 and (p["scenario_extra_clicks"] or 0) > 0),
                  key=lambda p: (-p["scenario_extra_clicks"], -p["impressions"], p["path"]))
    return base, wins[:50], excluded


def load_inventory(path):
    if path is None:
        return set()
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {str(r["url"]) for k, rows in data.get("sections", {}).items()
            if k not in ("drafts", "earnings_source_files") and isinstance(rows, list)
            for r in rows if isinstance(r, dict) and r.get("url")}


def load_rules():
    with RULES_PATH.open(encoding="utf-8", newline="") as stream:
        return [(re.compile(r["pattern"], re.I), r["cluster"], r["path"], r["intent"])
                for r in csv.DictReader(stream, delimiter="\t")]


def route_query(query, rules):
    text = " ".join(query.lower().split())
    if re.search(r"\bpia\b|personal investment account", text):
        if "pension" in text:
            return "PIA", "/pia-vs-pension/", "Comparison"
        if "calculator" in text:
            return "PIA", "/pia-calculator/", "Calculator"
        if "provider" in text:
            return "PIA", "/pia/providers/", "Comparison"
    for pattern, cluster, path, intent in rules:
        if pattern.search(text):
            return cluster, path, intent
    return "Unassigned / manual review", "", "Unclassified"


def query_register(queries, known, observed, rules):
    result = []
    for row in queries:
        cluster, path, intent = route_query(row["label"], rules)
        exists = bool(path) and path in known
        status = "Proposed target; verify page-filtered queries" if exists else "Check inventory and intent; possible gap" if path else "Manual cluster / intent review"
        result.append(dict(**row, cluster=cluster, intent=intent, proposed_path=path if exists else "",
                           candidate_path=path if path and not exists else "",
                           target_evidence="Pages export" if path in observed else "Content inventory" if exists else "Not established",
                           status=status))
    return sorted(result, key=lambda r: (-r["impressions"], -r["clicks"], r["label"]))


def totals(rows):
    clicks = sum(r["clicks"] for r in rows)
    impressions = sum(r["impressions"] for r in rows)
    return dict(clicks=clicks, impressions=impressions, ctr=clicks/impressions if impressions else None)


def analyse(folder, inventory=None):
    folder = Path(folder)
    data = {filename: clean(read_csv(folder/filename), key) for filename, key in FILES.items()}
    daily = sorted(data["Chart.csv"], key=lambda r: r["label"])
    days = [date.fromisoformat(r["label"]) for r in daily]
    if not days or len(set(days)) != len(days) or (days[-1]-days[0]).days+1 != len(days):
        raise ValueError("Chart.csv must contain consecutive unique daily dates")
    base, top, excluded = page_queue(data["Pages.csv"])
    observed = {r["path"] for r in base}
    register = query_register(data["Queries.csv"], observed | load_inventory(inventory), observed, load_rules())
    groups = defaultdict(list)
    for row in register:
        groups[row["cluster"]].append(row)
    clusters = []
    for name, rows in groups.items():
        targets = Counter(r["proposed_path"] for r in rows if r["proposed_path"])
        clusters.append(dict(cluster=name, queries=len(rows), **totals(rows),
                             mapped_queries=sum(bool(r["proposed_path"]) for r in rows),
                             top_query=max(rows, key=lambda r:r["impressions"])["label"],
                             leading_proposed_target=targets.most_common(1)[0][0] if targets else ""))
    clusters.sort(key=lambda r: (-r["impressions"], r["cluster"]))
    return dict(period_start=daily[0]["label"], period_end=daily[-1]["label"], days=len(daily),
                site=totals(daily), last28=totals(daily[-28:]) if len(daily)>=28 else None,
                prior28=totals(daily[-56:-28]) if len(daily)>=56 else None,
                chart=daily, device=data["Devices.csv"], countries=data["Countries.csv"],
                search_appearance=data["Search appearance.csv"], filters=read_csv(folder/"Filters.csv"),
                raw_page_rows=len(data["Pages.csv"]), base_pages=base, excluded_page_rows=excluded,
                top50=top, queries=register, clusters=clusters, query_export_total=totals(register))


def spreadsheet_safe(value):
    # Prevent a search-query string from becoming an executable spreadsheet formula.
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def write_csv(path, rows):
    if not rows:
        return
    with Path(path).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows({k: spreadsheet_safe(v) for k,v in row.items()} for row in rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export_dir", type=Path)
    parser.add_argument("--inventory", type=Path, default=Path(__file__).resolve().parents[1]/"data/content-inventory.json")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    output = args.output_dir.resolve()
    if output == repo or repo in output.parents:
        parser.error("Private analytics output must be outside the website repository")
    if output == args.export_dir.resolve():
        parser.error("Output must be separate from the original exports")
    report = analyse(args.export_dir, args.inventory)
    output.mkdir(parents=True, exist_ok=True)
    for name,key in [("page-opportunities","top50"), ("all-base-pages","base_pages"), ("excluded-page-rows","excluded_page_rows"), ("query-register","queries"), ("query-clusters","clusters")]:
        write_csv(output/(name+".csv"), report[key])
    (output/"baseline.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"{report['period_start']} – {report['period_end']}: {len(report['top50'])} priority pages, {len(report['queries'])} exported queries. PRIVATE output saved outside repo.")


if __name__ == "__main__":
    main()
