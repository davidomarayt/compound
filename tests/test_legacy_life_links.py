"""Article bodies must link to canonical /life/ routes, not the legacy /happiness/ alias.

The /happiness/<slug>/ pages are noindex redirect-style aliases whose canonical is
/life/<slug>/ (see PILLAR_PUBLIC_SLUGS in compound/site/build.py). Linking to the
alias sends readers and crawlers through a non-canonical URL.
"""
from pathlib import Path
import re

CONTENT = Path(__file__).resolve().parents[1] / "content"
LEGACY_LINK = re.compile(r"\]\((?:https://(?:www\.)?compound\.ie)?/happiness/[a-z0-9]")


def test_no_markdown_links_to_legacy_happiness_alias():
    offenders = []
    for path in CONTENT.rglob("*.md"):
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if LEGACY_LINK.search(line):
                offenders.append(f"{path.relative_to(CONTENT)}:{n}")
    assert not offenders, "Use /life/<slug>/ instead of /happiness/<slug>/: " + ", ".join(offenders)
