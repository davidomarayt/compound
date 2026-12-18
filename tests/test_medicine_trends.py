import json
from pathlib import Path

from compound.site.medicine_trends import (
    hub_panels, is_medicine, line_chart, load_rows, load_trends, medicine_block, month_label,
)

ROOT = Path(__file__).resolve().parents[1]


def test_month_label():
    assert month_label("202608") == "Aug 2026"


def test_chart_breaks_long_gaps_and_keeps_scheme_colours():
    series = {"GMS": [["202001", 10, 100], ["202002", 12, 120], ["202101", 20, 200], ["202102", 22, 220]]}
    svg = line_chart(series, 1, "Test", False, "items")
    assert svg.count("<polyline") == 2  # a gap of more than six months splits the line
    assert "#365e4f" in svg


def test_every_medicine_block_renders_from_committed_data():
    trends = load_trends(ROOT / "content")
    assert trends and trends["products"]
    for slug, entry in trends["products"].items():
        for rows in entry["series"].values():
            assert all(m not in ("202105", "202106") for m, _i, _c in rows)
        html = medicine_block(slug, slug, trends)
        assert html and "<svg" in html and "HSE" in html


def test_hub_tables_drop_supplies():
    assert not is_medicine("Ostomy Requisites") and is_medicine("Apixaban")
    trends = load_trends(ROOT / "content")
    panels = hub_panels(trends, load_rows(ROOT / "data"))
    for table in panels["top_cost"]:
        assert len(table["rows"]) == 10 and all(is_medicine(r["product"]) for r in table["rows"])
    assert panels["spotlight"]["last_items"]
