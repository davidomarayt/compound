import datetime as dt
import unittest
from unittest import mock

import feedparser

from scripts import news_scanner as ns

NOW = dt.datetime(2026, 12, 16, 12, 0, tzinfo=dt.timezone.utc)
ATOM = """<feed xmlns="http://www.w3.org/2005/Atom">%s</feed>"""


def entry(title, published, link="https://example.com/a"):
    return (f"<entry><title>{title}</title><link href='{link}'/>"
            f"<published>{published}</published><summary>s</summary></entry>")


CFG = {
    "feeds": [{"name": "Test", "url": "x", "kind": "outlet"}],
    "money_terms": ["tax", "mortgage"],
    "irish_terms": ["ireland"],
    "skip_terms": ["live:"],
}


class ScannerTests(unittest.TestCase):
    def run_scan(self, entries):
        feed = feedparser.parse(ATOM % "".join(entries))
        return ns.scan(CFG, NOW, 12, parse=lambda url, agent=None: feed)

    def test_keeps_fresh_money_story_only(self):
        items, health = self.run_scan([
            entry("New tax rule in Ireland", "2026-12-16T10:00:00Z", "https://e.com/1"),
            entry("Old tax story", "2026-12-14T10:00:00Z", "https://e.com/2"),
            entry("Football transfer", "2026-12-16T10:00:00Z", "https://e.com/3"),
            entry("Live: tax budget", "2026-12-16T10:00:00Z", "https://e.com/4"),
        ])
        self.assertEqual([i["title"] for i in items], ["New tax rule in Ireland"])
        self.assertTrue(health["Test"].startswith("ok"))

    def test_merge_dedupes_and_notes_second_outlet(self):
        items, health = self.run_scan([entry("Mortgage rates fall", "2026-12-16T10:00:00Z")])
        first = ns.merge({}, items, health, NOW)
        second = ns.merge(first, [dict(items[0], source="Other")], health, NOW)
        self.assertEqual(len(second["stories"]), 1)
        self.assertEqual(second["stories"][0]["also_reported_by"], ["Other"])
        self.assertEqual(second["new_this_scan"], 0)

    def test_old_stories_expire(self):
        items, health = self.run_scan([entry("Mortgage rates fall", "2026-12-16T10:00:00Z")])
        data = ns.merge({}, items, health, NOW)
        later = NOW + dt.timedelta(days=9)
        self.assertEqual(ns.merge(data, [], health, later)["stories"], [])

    def test_dublin_window(self):
        winter = lambda h, m=0: dt.datetime(2026, 12, 16, h, m, tzinfo=dt.timezone.utc)
        self.assertFalse(ns.in_dublin_window(winter(6, 30)))
        self.assertTrue(ns.in_dublin_window(winter(7)))
        self.assertTrue(ns.in_dublin_window(winter(23)))
        self.assertFalse(ns.in_dublin_window(winter(23, 30)))
        summer = dt.datetime(2026, 7, 1, 22, 0, tzinfo=dt.timezone.utc)  # 23:00 Dublin
        self.assertTrue(ns.in_dublin_window(summer))


class CentralBankTests(unittest.TestCase):
    def test_parses_news_page_and_keeps_irish_official_items(self):
        markup = ('<h4 class="spotlight-title"><a href="https://www.centralbank.ie/news/article/x">\n'
                  ' Firms must do more on payment fraud\n</a></h4>'
                  '<div class="spotlight-labels"><span class="spotlight-label">15 December 2026</span></div>')
        feed = ns.parse_centralbank(markup)
        self.assertEqual(len(feed.entries), 1)
        cfg = dict(CFG, feeds=[{"name": "CB", "url": "x", "type": "centralbank-html",
                                "kind": "official", "region": "IE"}])
        with mock.patch.object(ns, "fetch_html", return_value=markup):
            items, _ = ns.scan(cfg, dt.datetime(2026, 12, 16, 12, tzinfo=dt.timezone.utc), 48)
        self.assertEqual(items[0]["title"], "Firms must do more on payment fraud")
