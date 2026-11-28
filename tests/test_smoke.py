"""Smoke tests for ai-daily-digest — stdlib unittest only, no network.

Run:  python3 -m unittest discover -s tests -v
"""

import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import digest  # noqa: E402

RSS_SAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <title>Sample AI Blog</title>
  <item>
    <title>New GPT model released</title>
    <link>https://example.com/gpt-new</link>
    <description><![CDATA[<p>A brand-new <b>GPT</b> model is here, with faster inference &amp; lower cost.</p>]]></description>
    <pubDate>Sat, 28 Nov 2026 10:00:00 GMT</pubDate>
  </item>
  <item>
    <title>New GPT model released</title>
    <link>https://example.com/gpt-new?utm_source=rss</link>
    <description>Duplicate story, same link with a tracker.</description>
    <pubDate>Sat, 28 Nov 2026 10:00:00 GMT</pubDate>
  </item>
  <item>
    <title>Local bakery wins award</title>
    <link>https://example.com/bakery</link>
    <description>The bakery down the street won a prize.</description>
    <pubDate>Sat, 28 Nov 2026 09:00:00 GMT</pubDate>
  </item>
</channel></rss>"""

ATOM_SAMPLE = """<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>Sample Atom Blog</title>
  <entry>
    <title>Fine-tuning LLMs on a budget</title>
    <link rel="alternate" href="https://example.com/finetune"/>
    <summary>How to fine-tune a large language model without a huge GPU bill.</summary>
    <published>2026-11-28T08:30:00Z</published>
  </entry>
</feed>"""


class TestParsing(unittest.TestCase):
    def test_parse_rss(self):
        items = digest.parse_feed(RSS_SAMPLE, "Sample")
        self.assertEqual(len(items), 3)
        self.assertEqual(items[0].title, "New GPT model released")
        self.assertEqual(items[0].link, "https://example.com/gpt-new")
        self.assertIn("GPT", items[0].summary)
        self.assertNotIn("<b>", items[0].summary)  # HTML stripped
        self.assertEqual(items[0].published,
                         datetime(2026, 11, 28, 10, 0, tzinfo=timezone.utc))

    def test_parse_atom(self):
        items = digest.parse_feed(ATOM_SAMPLE, "Sample Atom")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].title, "Fine-tuning LLMs on a budget")
        self.assertEqual(items[0].link, "https://example.com/finetune")
        self.assertEqual(items[0].published,
                         datetime(2026, 11, 28, 8, 30, tzinfo=timezone.utc))

    def test_parse_broken_feed_returns_empty(self):
        self.assertEqual(digest.parse_feed("this is not xml", "X"), [])

    def test_summary_truncation(self):
        long_text = "word " * 100
        self.assertLessEqual(len(digest.summarize(long_text)), 201)
        self.assertTrue(digest.summarize(long_text).endswith("…"))

    def test_comments_only_description_dropped(self):
        # Hacker News puts a bare "Comments" link in <description>.
        feed = """<?xml version="1.0"?><rss version="2.0"><channel>
          <item><title>GPT-6 solves a mystery</title>
          <link>https://example.com/x</link>
          <description>Comments</description>
          <pubDate>Sat, 28 Nov 2026 10:00:00 GMT</pubDate></item>
        </channel></rss>"""
        items = digest.parse_feed(feed, "HN")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].summary, "")


class TestFiltering(unittest.TestCase):
    def test_keyword_filter_keeps_ai(self):
        ai = digest.Item(title="Claude Code gets faster agents",
                         link="https://x.test/1", source="HN")
        self.assertTrue(digest.is_ai_related(ai))

    def test_keyword_filter_drops_unrelated(self):
        plain = digest.Item(title="Local bakery wins award",
                            link="https://x.test/2", source="HN",
                            summary="The bakery down the street won a prize.")
        self.assertFalse(digest.is_ai_related(plain))

    def test_ai_as_word_not_substring(self):
        # "ai" inside "said"/"again" must not count as AI-related.
        tricky = digest.Item(title="He said it again yesterday",
                             link="https://x.test/3", source="HN",
                             summary="Nothing about technology here.")
        self.assertFalse(digest.is_ai_related(tricky))

    def test_dedupe_strips_trackers(self):
        items = digest.parse_feed(RSS_SAMPLE, "Sample")
        self.assertEqual(len(digest.dedupe(items)), 2)


class TestRendering(unittest.TestCase):
    def test_render_contains_items(self):
        items = digest.parse_feed(ATOM_SAMPLE, "Sample Atom")
        md = digest.render_markdown(
            items, datetime(2026, 11, 28, tzinfo=timezone.utc),
            [digest.Source("Sample Atom", "https://example.com/feed")])
        self.assertIn("# 🤖 AI 每日速递 — 2026-11-28", md)
        self.assertIn("Fine-tuning LLMs on a budget", md)
        self.assertIn("https://example.com/finetune", md)

    def test_render_empty_is_honest(self):
        md = digest.render_markdown(
            [], datetime(2026, 11, 28, tzinfo=timezone.utc), [])
        self.assertIn("没有找到 AI 相关内容", md)


class TestSourcesFile(unittest.TestCase):
    def test_default_sources_load(self):
        sources = digest.load_sources(None)
        self.assertGreaterEqual(len(sources), 3)
        for src in sources:
            self.assertTrue(src.name)
            self.assertTrue(src.url.startswith("https://"))


if __name__ == "__main__":
    unittest.main()
