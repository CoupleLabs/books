#!/usr/bin/env python3
"""Regression fixtures for exported book navigation; no pandoc required."""
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from export_ai_agent_best_practices_smoke import check_navigation

HTML = '<nav role="doc-toc"><ul><li><a href="#chapter">Chapter</a><ul><li><a href="#section">Section</a></li></ul></li></ul></nav><h1 id="chapter">Chapter</h1><h2 id="section">Section</h2>'
NAV = '<nav role="doc-toc"><ol><li><a href="text/ch001.xhtml#chapter">Chapter</a><ol><li><a href="text/ch001.xhtml#section">Section</a></li></ol></li></ol></nav>'
BODY = '<h1 id="chapter">Chapter</h1><h2 id="section">Section</h2>'


class NavigationTests(unittest.TestCase):
    def inspect(self, html=HTML, nav=NAV, body=BODY):
        with tempfile.TemporaryDirectory() as directory:
            epub = Path(directory) / "book.epub"
            with ZipFile(epub, "w") as archive:
                archive.writestr("EPUB/nav.xhtml", nav)
                archive.writestr("EPUB/text/ch001.xhtml", body)
            failures = []
            counts = check_navigation(html, epub, failures)
            return counts, failures

    def test_valid_navigation(self):
        self.assertEqual(self.inspect(), ((2, 2), []))

    def test_epub_section_wrapper(self):
        body = '<section id="chapter"><h1>Chapter</h1><section id="section"><h2>Section</h2></section></section>'
        self.assertEqual(self.inspect(body=body), ((2, 2), []))

    def test_broken_html_section(self):
        _, failures = self.inspect(html=HTML.replace('href="#section"', 'href="#missing"'))
        self.assertTrue(any("unresolved TOC link" in failure for failure in failures))

    def test_missing_epub_document(self):
        _, failures = self.inspect(nav=NAV.replace("ch001.xhtml", "missing.xhtml"))
        self.assertTrue(any("unresolved TOC document" in failure for failure in failures))

    def test_broken_epub_section(self):
        _, failures = self.inspect(nav=NAV.replace("#section", "#missing"))
        self.assertTrue(any("unresolved TOC anchor" in failure for failure in failures))

    def test_wrong_chapter_label(self):
        _, failures = self.inspect(nav=NAV.replace(">Chapter<", ">Other<"))
        self.assertTrue(any("text does not match" in failure for failure in failures))

    def test_duplicate_ids(self):
        _, failures = self.inspect(body=BODY + '<p id="section">Duplicate</p>')
        self.assertTrue(any("duplicate ids" in failure for failure in failures))

    def test_missing_html_chapter(self):
        _, failures = self.inspect(html=HTML.replace('<a href="#chapter">Chapter</a>', ""))
        self.assertTrue(any("top-level TOC" in failure for failure in failures))


if __name__ == "__main__":
    unittest.main()
