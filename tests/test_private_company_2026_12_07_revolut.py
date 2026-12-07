"""Source/metadata regression for 7 December revolut recovery candidate."""
import json
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]

def test_recovered_article_provenance():
    source=(ROOT/"content/wealth/revolut-uk-savings-promotion-deposit-retention.md").read_text()
    _, front, body=source.split("---", 2)
    meta=yaml.safe_load(front)
    assert meta["canonical_path"]=="/wealth/revolut-uk-savings-promotion-deposit-retention/"
    assert meta["hero_image_source"]=="https://commons.wikimedia.org/wiki/File:Revolut_card.jpg"
    assert meta["require_pinned_hero"] is True
    assert "archiv" in meta["hero_image_alt"].lower()
    assert meta["social"]["enabled"] is False
    assert meta["editorial_review_status"]=="pending"
    assert "/companies/revolut/" in body
    assert len(body.split())>=700
    assert meta["hero_image_url"]=="https://upload.wikimedia.org/wikipedia/commons/4/46/Revolut_card.jpg"
    assert "https://creativecommons.org/licenses/by-sa/4.0/" in body
    assert "https://www.revolut.com/legal/IAS-Promotion-2026-iii/" in {x["url"] for x in meta["sources"]}
    assert "5.25% variable AER" in body and "£185" in body
    assert round(10000*(0.05-0.0315), 2)==185

    assert "5 January 2018" in meta["hero_image_credit"]
    assert "card-payment condition" in meta["hero_image_alt"]
    assert "London office" not in meta["hero_image_alt"]
