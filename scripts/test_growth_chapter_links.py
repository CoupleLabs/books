#!/usr/bin/env python3
"""Exercise chapter-link rewriting with real pandoc GFM identifiers."""
import copy
import json
import shutil
import subprocess
import unittest

from export_ai_personal_growth_smoke import rewrite_chapter_links


@unittest.skipUnless(shutil.which("pandoc"), "pandoc required")
class ChapterLinks(unittest.TestCase):
    def setUp(self):
        self.document = json.loads(subprocess.check_output(
            ["pandoc", "-f", "gfm", "-t", "json"],
            input="# Main\n\n[card](appendix.md#a9-card)\n\n## A.9 Card\n",
            text=True,
        ))
        self.chapters = {"appendix.md": ["a9-card"]}

    def test_rendered_anchor_and_external_link(self):
        self.assertEqual(rewrite_chapter_links(self.document, self.chapters), 1)
        html = subprocess.check_output(
            ["pandoc", "-f", "json", "-t", "html5"],
            input=json.dumps(self.document), text=True,
        )
        self.assertIn('href="#a9-card"', html)
        self.assertIn('id="a9-card"', html)
        self.assertNotIn('href="appendix.md', html)

    def test_missing_anchor_rejected(self):
        self.document["blocks"][1]["c"][0]["c"][2][0] = "appendix.md#a.9-card"
        with self.assertRaises(SystemExit):
            rewrite_chapter_links(self.document, self.chapters)

    def test_duplicate_anchor_rejected(self):
        self.document["blocks"].append(copy.deepcopy(self.document["blocks"][-1]))
        with self.assertRaises(SystemExit):
            rewrite_chapter_links(self.document, self.chapters)

    def test_external_and_code_unchanged(self):
        document = json.loads(subprocess.check_output(
            ["pandoc", "-f", "gfm", "-t", "json"],
            input="[web](https://example.org/appendix.md#a9-card)\n\n```md\n[card](appendix.md#missing)\n```\n",
            text=True,
        ))
        original = copy.deepcopy(document)
        self.assertEqual(rewrite_chapter_links(document, self.chapters), 0)
        self.assertEqual(document, original)


if __name__ == "__main__":
    unittest.main()
