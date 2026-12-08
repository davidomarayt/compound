"""Regression gates for source-reviewed international earnings triage and profile gaps."""
from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from global_earnings_watch import run
from compound.site.earnings_view import load_company_report


def test_company_profiles_use_verified_shares_and_do_not_fake_merger_yoy():
    berkshire = load_company_report(ROOT / "content", "BRK-B")
    assert berkshire is not None
    assert berkshire["latest_end"] == "2026-09-30"
    assert berkshire["latest_figures"]["revenue"] == "$105.65bn"
    assert berkshire["latest_figures"]["net_income"] == "$22.11bn"
    assert berkshire["latest_figures"]["diluted_eps"] == "$10.33"
    assert berkshire["latest_comparison"]["diluted_eps"]["prior"] == 14.28
    assert "Class B" in " ".join(berkshire["latest_notes"])

    vivmark = load_company_report(ROOT / "content", "VMRK")
    assert vivmark is not None
    assert vivmark["latest_end"] == "2026-09-30"
    assert vivmark["latest_figures"]["revenue"] == "$1.20bn"
    assert vivmark["latest_figures"]["net_income"] == "−$735.50m"
    assert vivmark["latest_figures"]["diluted_eps"] == "−$1.27"
    assert vivmark["latest_comparison"] == {}
    assert all(value is None for value in vivmark["yoy"].values())
    assert "predecessor" in " ".join(vivmark["latest_notes"]).lower()


def test_independent_decisions_match_historical_queue_without_hiding_other_items(tmp_path):
    original = json.loads((ROOT / "monitoring/global-earnings-review.json").read_text())
    decision_data = json.loads((ROOT / "monitoring/global-earnings-decisions.json").read_text())
    audit = json.loads((ROOT / "monitoring/global-earnings-triage-2026-12-06.json").read_text())
    live_pending = {item["id"] for item in original["pending_review"]}
    historical = {item["id"] for item in audit["items"]}
    done = set(decision_data["decisions"])
    # The live queue keeps growing as the monitor discovers new filings, so
    # pin the 6 December audit's 32 open items rather than the live count.
    known = historical - done
    assert len(known) == 32
    assert len(historical) == 42
    assert len(done) == 10
    assert not (done & live_pending)
    assert known <= live_pending
    assert audit["totals"]["discovered"] == 42
    assert audit["totals"]["closed"] == 10
    assert audit["totals"]["pending"] == 32
    assert all(entry["source_url"].startswith("https://") for entry in decision_data["decisions"].values())

    # Recreate the historical 42-item input, then confirm a rerun retires
    # precisely the ten reviewed IDs without disturbing the other 32.
    historical_queue = {**original, "pending_review": [
        item for item in original["pending_review"] if item["id"] in known
    ] + [
        {"id": item["id"], "slug": item["slug"], "company": item["company"],
         "title": item["document_title"], "source": "SEC EDGAR",
         "filed": item["source_date"], "url": item["source_url"]}
        for item in audit["items"] if item["id"] in done
    ]}
    snap = tmp_path / "global-earnings-review.json"
    snap.write_text(json.dumps(historical_queue))
    (tmp_path / "global-earnings-decisions.json").write_text(json.dumps(decision_data))
    # No external requests in this test: IR link fetches are injected and
    # SEC is disabled, so the exact historical queue can be reconciled safely.
    state = run(ROOT / "content/company-watchlist.json", snap,
                today=date(2026, 12, 6), client=None,
                fetch=lambda _: "<html><body></body></html>", dry_run=True)
    assert len(state["pending_review"]) == 32
    assert state["source_reviewed_decisions"] == 10
    assert state["resolved_since_prior_snapshot"] == 10
    assert all(item["id"] not in done for item in state["pending_review"])
    # Dry-run must not mutate the source queue.
    assert len(json.loads(snap.read_text())["pending_review"]) == 42


def test_unverified_decision_fails_closed(tmp_path):
    snap = tmp_path / "global-earnings-review.json"
    snap.write_text(json.dumps({"pending_review": [], "observed_links": {}}))
    (tmp_path / "global-earnings-decisions.json").write_text(json.dumps({
        "decisions": {"sec:invented": {"status": "already_current", "reason": "not verified", "source_url": ""}}
    }))
    with pytest.raises(ValueError, match="Unverified or invalid"):
        run(ROOT / "content/company-watchlist.json", snap,
            today=date(2026, 12, 6), client=None,
            fetch=lambda _: "<html></html>", dry_run=True)
