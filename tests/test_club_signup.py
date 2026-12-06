"""Keep newsletter signup on Compound.ie rather than an embedded hosted signup page."""
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

TEMPLATE_DIR = Path("compound/site/templates")
STATIC_DIR = Path("compound/site/static")


def render(variant):
    env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
    return env.get_template("_signup.html").render(
        variant=variant, preview=False, is_private_installer_portal=False
    )


def test_native_signup_on_home_article_and_club():
    for variant in ("home", "article", "club"):
        html = render(variant)
        assert html.count('data-club-native') == 1
        assert html.count('type="email"') == 1
        assert 'name="consent" required' in html
        assert 'name="website"' in html
        assert 'action="https://compound-newsletter-api.vercel.app/api/subscribe"' in html
        assert 'role="status" aria-live="polite"' in html
        assert "subscribe-forms.beehiiv.com" not in html
        assert 'data-club-fallback' not in html
        assert "/static/compound-club.js?v=6" in html


def test_club_landing_uses_one_headline():
    html = render("club")
    assert "club-wordmark-main" not in html
    assert "Join for free" in html
    page = (TEMPLATE_DIR / "page.html").read_text()
    assert '<h1>Join the <em>Compound Club</em>' in page


def test_preview_does_not_show_signup():
    env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
    html = env.get_template("_signup.html").render(
        variant="article", preview=True, is_private_installer_portal=False
    )
    assert 'club-signup' not in html


def test_signup_does_not_redirect_to_beehiiv():
    js = (STATIC_DIR / "compound-club.js").read_text()
    assert "window.location" not in js
    assert "subscribe-forms.beehiiv.com" not in js
    assert "data-club-fallback" not in js
    assert "response.ok" in js and "result.ok" in js
