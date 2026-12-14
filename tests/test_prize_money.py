"""Prize money database: data validation and page rendering."""
import json
import re

from compound.config import load_settings
from compound.site import build
from compound.site.prize_money import event_faqs, load_prize_money


def _hub():
    settings = load_settings()
    urls = {a.url for a in build.load_articles(settings.content_dir)}
    return settings, load_prize_money(settings.content_dir, urls)


def test_every_event_has_sources_and_valid_rows():
    _, hub = _hub()
    assert hub and len(hub["events"]) >= 9
    for e in hub["events"]:
        assert e["sources"] and all(s["url"].startswith("https://") for s in e["sources"])
        assert e["rows"] and e["checked"]
        assert e["url"].startswith("/sport/prize-money/")


def test_pages_render_with_structured_data():
    settings, hub = _hub()
    env = build._env(settings)
    page = env.get_template("prize_money_hub.html").render(title="x", pillar="sport", sport_page=True, hub=hub)
    assert "<h1>Sport prize money database</h1>" in page and "Dataset" in page
    for sport in hub["sports"]:
        env.get_template("prize_money_sport.html").render(title="x", pillar="sport", hub=hub, sport=sport)
        for ev in sport["events"]:
            faqs = event_faqs(ev)
            html = env.get_template("prize_money_event.html").render(
                title=ev["title"], pillar="sport", hub=hub, event=ev, faqs=faqs, more=[],
                faq_entities=[{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs])
            assert html.count("<h1>") == 1 and ev["top_money"] in html
            for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
                json.loads(block)


def test_headline_prize_is_the_largest_row():
    _, hub = _hub()
    by_url = {e["url"]: e for e in hub["events"]}
    assert by_url["/sport/prize-money/football/fa-cup/"]["top_money"] == "£2,120,000"
    assert by_url["/sport/prize-money/american-football/nfl-playoffs-super-bowl/"]["top_money"] == "$188,000"
    assert by_url["/sport/prize-money/american-football/nfl-playoffs-super-bowl/"]["top_label"] == "Super Bowl winner"
