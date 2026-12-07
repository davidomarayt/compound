import importlib.util
import sys
import types
from pathlib import Path

# The CI test job does not install `requests` (only the social workflow does);
# front-matter parsing never uses it, so stand in an empty module if it is missing.
if importlib.util.find_spec("requests") is None:
    sys.modules.setdefault("requests", types.ModuleType("requests"))

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("social_publish", ROOT / "scripts" / "social_publish.py")
social_publish = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(social_publish)


def test_frontmatter_url_with_triple_dash_parses():
    text = (
        "---\n"
        'title: "NFL"\n'
        "sources:\n"
        '- url: "https://media.nfl.com/2026-nfl-free-agency-questions---answers-"\n'
        "---\n"
        "Body with --- in it.\n"
    )
    data = social_publish.parse_frontmatter(text)
    assert data["title"] == "NFL"
    assert data["sources"][0]["url"].endswith("questions---answers-")


def test_no_frontmatter_returns_empty():
    assert social_publish.parse_frontmatter("No front matter") == {}


def test_every_article_frontmatter_parses():
    for path in (ROOT / "content").rglob("*.md"):
        social_publish.read_article(str(path))
