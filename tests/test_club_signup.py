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
    for variant in ("home", "article", "club", "popup", "tool"):
        html = render(variant)
        assert html.count('data-club-native') == 1
        assert html.count('type="email"') == 1
        assert 'name="consent" required' in html
        assert 'name="website"' in html
        assert 'action="https://compound-newsletter-api.vercel.app/api/subscribe"' in html
        assert 'role="status" aria-live="polite"' in html
        assert "subscribe-forms.beehiiv.com" not in html
        assert 'data-club-fallback' not in html
        assert "/static/compound-club.js?v=9" in html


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


def test_popup_reuses_native_signup_and_shared_layout():
    html = render("popup")
    assert 'data-club-placement="popup"' in html
    assert 'id="club-email-popup"' in html
    assert "name=\"consent\" required" in html
    base = (TEMPLATE_DIR / "base.html").read_text()
    assert '<aside class="club-popup" data-club-popup' in base
    assert 'aria-label="The Compound Club newsletter" hidden' in base
    assert 'variant="popup"' in base
    assert '/static/compound-club-popup.js?v=2' in base
    assert '/static/compound-club.css?v=10' in base


def test_popup_is_nonmodal_and_tracks_only_accepted_requests():
    css = (STATIC_DIR / "compound-club.css").read_text()
    assert '.club-popup[hidden] { display: none !important; }' in css
    assert 'max-height: 45dvh' in css
    js = (STATIC_DIR / "compound-club.js").read_text()
    assert 'club_signup_accepted' in js
    assert "compound_analytics_consent') === 'granted'" in js
    assert js.index('result.ok !== true') < js.index("'club_signup_accepted'")


def test_tool_signup_shared_layout_and_placement():
    env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
    template = env.get_template("base.html")

    def render_base(**kwargs):
        return template.render(adsense={}, analytics={}, preview=False,
                               site_identity_jsonld="{}", **kwargs)

    tool_marker = 'data-club-placement="tool"'
    for kwargs in (
        {"tools_page": True}, {"wmm_page": True},
        {"page": {"slug": "caffeine-calculator"}},
        {"page": {"slug": "health-insurance-cost-comparison-calculator"}},
        {"page": {"slug": "ireland-rent-map"}},
        {"page": {"slug": "solar-roof-direction"}},
        {"page": {"slug": "pia-vs-pension"}},
    ):
        html = render_base(**kwargs)
        assert html.count(tool_marker) == 1
        assert html.index('<main id="main"') < html.index(tool_marker) < html.index('</main>')
        assert html.index(tool_marker) < html.index('data-club-placement="popup"')
        assert html.count('id="club-email-tool"') == 1

    assert tool_marker not in render_base()
    for slug in ("club", "privacy", "solar-installer-portal", "solar-get-quotes", "solar-for-installers"):
        assert tool_marker not in render_base(page={"slug": slug})
    assert tool_marker not in template.render(adsense={}, analytics={}, preview=True,
                                             tools_page=True, site_identity_jsonld="{}")

    assert '.club-signup--tool' in (STATIC_DIR / "compound-club.css").read_text()


def test_contextual_club_messages_and_safe_attribution():
    env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
    template = env.get_template("_signup.html")
    for context, topic, message in (
        ({"tool": {"slug": "pia-calculator"}}, "pia", "provider announcements and fees"),
        ({"article": {"slug": "personal-investment-account-ireland"}}, "pia", "launch updates"),
        ({"pia_page": True}, "pia", "launch updates"),
        ({"page": {"slug": "pia-vs-pension"}}, "pia", "launch updates"),
        ({"tool": {"slug": "mortgage-calculator"}}, "mortgages", "mortgage rates"),
        ({"article": {"slug": "pension-tax-relief-ireland"}}, "pensions", "retirement savings"),
        ({"tool": {"slug": "rent-tax-credit-calculator"}}, "tax", "tax changes"),
        ({"article": {"slug": "stock-market-news"}}, "investing", "market news"),
        ({"article": {"slug": "health-condition", "pillar": "health"}}, "general", "Irish financial news"),
        ({"tool": {"slug": "nutrition-needs-calculator", "category": "Health"}}, "general", "Irish financial news"),
        ({}, "general", "Irish financial news"),
    ):
        for variant in ("article", "tool", "popup"):
            html = template.render(variant=variant, preview=False, is_private_installer_portal=False, **context)
            assert 'data-club-topic="' + topic + '"' in html
            assert message in html
            assert 'name="consent" required' in html
    js = (STATIC_DIR / "compound-club.js").read_text()
    assert "placement: placement" in js and "topic: topic" in js
    assert "result.subscription_status === 'active'" in js
    assert "club_topic: topic" in js


def test_ad_free_offer_follows_independent_feature_switch():
    env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
    template = env.get_template("_signup.html")
    for variant in ("home", "article", "club", "popup", "tool"):
        for enabled in (False, True):
            html = template.render(variant=variant, preview=False, is_private_installer_portal=False,
                                   adsense={"club_ad_free": enabled})
            assert ("Enjoy Compound.ie ad-free." in html) is enabled
            assert 'name="consent" required' in html
    base = env.get_template("base.html")
    for enabled in (False, True):
        html = base.render(adsense={"client": "ca-pub-test", "club_ad_free": enabled}, analytics={},
                           preview=False, site_identity_jsonld="{}")
        assert ("window.compoundClubAdFreeEnabled = true" in html) is enabled
        assert ("if (!window.compoundClubAdFree)" in html) is enabled
        assert "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js" in html
    js = (STATIC_DIR / "compound-club.js").read_text()
    assert js.index("result.ok !== true") < js.index("location.reload()")
    assert "window.compoundClubAdFreeEnabled === true && preferenceSaved" in js
    assert "window.compoundClubAdFree" in (TEMPLATE_DIR / "_ad.html").read_text()
    assert "window.compoundClubAdFree === true" in (STATIC_DIR / "wheres-my-money-ads.js").read_text()
