"""Calculator pages must render exactly one newsletter form (17 Dec 2026 overnight fix).

base.html already renders the compact "tool" signup for every tools_page. tool.html
used to add a second copy at the bottom, duplicating id="club-email-tool" so the
second email field's <label for> pointed at the first field.
"""
from collections import Counter
from html.parser import HTMLParser

from compound.config import load_settings
from compound.site import build


class _Ids(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = Counter()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id" and value:
                self.ids[value] += 1


def test_every_generic_tool_page_has_one_signup_and_unique_ids():
    settings = load_settings()
    env = build._env(settings)
    tools = [t for t in build.load_tools(settings.content_dir) if t["slug"] != "debt-repayment-calculator"]
    assert len(tools) > 10
    template = env.get_template("tool.html")
    for tool in tools:
        html = template.render(title=tool["title"], tool=tool, related_tools=[], related_articles=[],
                               tool_jsonld="{}", pillar="wealth", tools_page=True)
        assert html.count('data-club-placement="tool"') == 1, tool["slug"]
        assert html.count('id="club-email-tool"') == 1, tool["slug"]
        parser = _Ids()
        parser.feed(html)
        dupes = [i for i, n in parser.ids.items() if n > 1]
        assert not dupes, (tool["slug"], dupes)
