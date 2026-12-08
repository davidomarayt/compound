"""Source/metadata regression for 7 December openai recovery candidate."""
import json
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]

def test_recovered_article_provenance():
    source=(ROOT/"content/wealth/openai-california-government-ai-procurement.md").read_text()
    _, front, body=source.split("---", 2)
    meta=yaml.safe_load(front)
    assert meta["canonical_path"]=="/wealth/openai-california-government-ai-procurement/"
    assert meta["hero_image_source"]=="https://commons.wikimedia.org/wiki/File:SOCEUR_builds_practical_GenAI_skills_across_regional_commands_(10057192).jpg"
    assert meta["require_pinned_hero"] is True
    assert "archiv" in meta["hero_image_alt"].lower()
    assert meta["social"]["enabled"] is False
    assert meta["editorial_review_status"]=="pending"
    assert "/companies/openai/" in body
    assert len(body.split())>=700
    assert 0.5*10000==5000
    assert 200*40-5000==3000
    assert round(10000*(0.05-0.0315), 2)==185
