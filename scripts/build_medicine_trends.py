"""Turn raw HSE PCRS dashboard pulls into data/pcrs-top100-monthly.csv and content/medicine-trends.json.

Usage (after ``node scripts/pcrs_pull.js freq "Top%20100%20Prescribing%20Products"`` and the
``cost`` pull with "Top%20100%20Prescribing%20Products%20by%20Ingredient%20Cost"):

    python scripts/build_medicine_trends.py raw_freq.json raw_cost.json

Each month holds only a scheme's top 100 products, so a product can be missing for a month.
We never fill those gaps.
"""
import csv, json, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Medicine page slug -> exact PCRS product name (one active ingredient only).
PRODUCTS = {
    "allopurinol": "Allopurinol", "amlodipine": "Amlodipine", "amoxicillin": "Amoxicillin",
    "cetirizine": "Cetirizine", "clopidogrel": "Clopidogrel", "diazepam": "Diazepam",
    "duloxetine": "Duloxetine", "escitalopram": "Escitalopram", "esomeprazole": "Esomeprazole",
    "folic-acid": "Folic Acid", "furosemide": "Furosemide", "ibuprofen": "Ibuprofen",
    "lansoprazole": "Lansoprazole", "lercanidipine": "Lercanidipine", "levothyroxine": "Levothyroxine Sodium",
    "liraglutide": "Liraglutide", "metformin": "Metformin", "mirtazapine": "Mirtazapine",
    "omeprazole": "Omeprazole", "pantoprazole": "Pantoprazole", "paracetamol": "Paracetamol",
    "perindopril": "Perindopril", "prednisolone": "Prednisolone (Systemic)", "pregabalin": "Pregabalin",
    "ramipril": "Ramipril", "salbutamol": "Salbutamol (Inhaled)", "semaglutide": "Semaglutide",
    "sertraline": "Sertraline", "venlafaxine": "Venlafaxine", "warfarin": "Warfarin",
    "zolpidem": "Zolpidem", "zopiclone": "Zopiclone",
}
SCHEMES = ("GMS", "DPS", "LTI")
# May 2021 is almost empty in every scheme (e.g. 18,935 medical card items against ~3.1m in April) and
# June 2021 is unusually high (6.2m against ~3.9m in July), consistent with late claims. Leave both out.
EXCLUDED_MONTHS = ("202105", "202106")


def read(path, with_rank):
    out = {}
    for key, text in json.load(open(path)).items():
        scheme, month = key.split("_")
        try:
            view = json.loads(text)[0]["report"]["views"]
            first = view[next(iter(view))]
            dm = first[next(iter(first))]
            keys = dm["keys"]
            cols = {e["ln"]: [keys[x["r"]] for x in e["s"]] for e in dm["edges"][0]["ed"]}
        except Exception:
            continue
        for i, name in enumerate(cols["Product Name"]):
            out[(scheme, month, name.strip())] = (int(float(cols["Prescribing Frequency"][i])),
                                                  int(float(cols["Ingredient Cost (€)"][i])))
    return out


def main(freq_path, cost_path):
    rows = read(cost_path, False)
    rows.update(read(freq_path, True))
    with open(ROOT / "data" / "pcrs-top100-monthly.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["scheme", "month", "product", "items", "ingredient_cost_eur"])
        for (s, m, p), (i, c) in sorted(rows.items()):
            w.writerow([s, m, p, i, c])
    products = {}
    for slug, name in PRODUCTS.items():
        series = {s: [[m, i, c] for (ss, m, p), (i, c) in sorted(rows.items()) if ss == s and p == name and m not in EXCLUDED_MONTHS]
                  for s in SCHEMES}
        products[slug] = {"product": name, "series": {s: v for s, v in series.items() if len(v) >= 6}}
    latest = {s: max(m for (ss, m, _p) in rows if ss == s) for s in SCHEMES}
    meta = {"retrieved": date.today().isoformat(), "latest_month": latest, "excluded_months": list(EXCLUDED_MONTHS),
            "source": "HSE Primary Care Reimbursement Service, Pharmacy Reports: Top 100 Prescribing Products and Top 100 Prescribing Products by Ingredient Cost",
            "source_url": "https://www.sspcrs.ie/portal/annual-reporting/report/pharmacy"}
    json.dump({"meta": meta, "products": products}, open(ROOT / "content" / "medicine-trends.json", "w"),
              ensure_ascii=False, separators=(",", ":"))
    print(len(rows), "rows;", sum(bool(p["series"]) for p in products.values()), "medicines with data")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
