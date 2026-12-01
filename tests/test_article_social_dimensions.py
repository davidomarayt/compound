"""Only generated Discover crops have guaranteed social image dimensions."""
from datetime import date

import pytest

from compound.config import load_settings
from compound.site.build import Article, _env, article_context


@pytest.mark.parametrize("template", ["article.html", "series_article.html"])
@pytest.mark.parametrize(
    ("slug", "image", "generated"),
    [
        ("budget-2027-what-to-watch", "/static/images/budget-2027-hero.webp", False),
        ("external-photo", "https://example.org/photo.jpg", False),
        ("local-photo", "/static/images/local-photo.jpg", True),
    ],
)
def test_social_image_dimensions_match_the_render_path(template, slug, image, generated):
    article = Article(
        title=slug, slug=slug, pillar="wealth", date=date(2026, 11, 29),
        summary="Test article", body_html="", image_path=image,
    )
    settings = load_settings()
    env = _env(settings)
    context = article_context(env, settings, article, preview=False)
    head = env.get_template(template)
    html = "".join(head.blocks["head"](head.new_context(context)))

    assert f'property="og:image" content="{context["social_image"]}"' in html
    assert f'name="twitter:image" content="{context["social_image"]}"' in html
    assert ('property="og:image:width" content="1200"' in html) == generated
    assert ('property="og:image:height" content="675"' in html) == generated
