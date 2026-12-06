"""Synthetic fixtures only: private Search Console exports are never test fixtures."""
import importlib.util
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "scripts" / "seo_intelligence.py"
SPEC = importlib.util.spec_from_file_location("seo_intelligence", PATH)
seo = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(seo)


def test_seo_intelligence_excludes_variants_and_ranks_eligible_pages():
    rows = seo.clean([
        {"Top pages":"https://compound.ie/test/", "Clicks":"1", "Impressions":"1000", "Position":"8"},
        {"Top pages":"https://compound.ie/test/#answer", "Clicks":"0", "Impressions":"400", "Position":"7"},
        {"Top pages":"https://compound.ie/other/", "Clicks":"0", "Impressions":"3000", "Position":"45"},
        {"Top pages":"https://compound.ie/test/?x=1", "Clicks":"0", "Impressions":"300", "Position":"8"},
    ], "Top pages")
    base, top, excluded = seo.page_queue(rows)
    assert len(base) == len(excluded) == 2
    assert len(top) == 1
    assert top[0]["path"] == "/test/"
    assert top[0]["scenario_extra_clicks"] == 14
    assert seo.totals(rows)["impressions"] == 4700


def test_seo_intelligence_proposals_never_imply_attribution():
    rules = seo.load_rules()
    rows = seo.clean([
        {"Top queries":"loan calculator", "Clicks":"1", "Impressions":"100", "Position":"8"},
        {"Top queries":"life insurance calculator", "Clicks":"0", "Impressions":"50", "Position":"15"},
        {"Top queries":"unrelated mystery", "Clicks":"0", "Impressions":"20", "Position":"10"},
    ], "Top queries")
    result = seo.query_register(rows, {"/loan-repayment-calculator/"}, set(), rules)
    assert result[0]["proposed_path"] == "/loan-repayment-calculator/"
    assert result[0]["target_evidence"] == "Content inventory"
    assert result[1]["proposed_path"] == ""
    assert result[1]["candidate_path"] == "/life-insurance-calculator/"
    assert result[2]["status"] == "Manual cluster / intent review"
    assert seo.route_query("PIA vs pension calculator", rules)[1] == "/pia-vs-pension/"
    assert seo.spreadsheet_safe("=1+1") == "'=1+1"
    assert seo.planning_target(20.1) is None
