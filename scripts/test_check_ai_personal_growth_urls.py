#!/usr/bin/env python3
"""Link-availability classification regressions; no network, no manuscript writes.

Patches ``fetch`` to replay canned status sequences so every classification
branch of ``check_url`` is exercised deterministically, including the
dead-classification retry added after a transient Cloudflare 525 flipped a
whole report to "1 dead" (sloanreview.mit.edu, 2026-10-18) and vanished
minutes later.
"""
import unittest
from unittest.mock import patch

import check_ai_personal_growth_urls as checker


def replies(*pairs):
    """Queue of (status, final) replies; the last one repeats if exhausted."""
    queue = list(pairs)

    def fake_fetch(url, method, timeout):
        return queue.pop(0) if queue else pairs[-1]

    return fake_fetch


class CheckUrlClassificationTests(unittest.TestCase):
    def setUp(self):
        # Retry delay only matters on the retry paths; keep tests instant.
        patcher = patch.object(checker, "RETRY_DELAY_S", 0)
        patcher.start()
        self.addCleanup(patcher.stop)

    def check(self, pairs):
        with patch.object(checker, "fetch", replies(*pairs)):
            return checker.check_url("https://example.com/page", timeout=1.0)

    def detail_of(self, pairs):
        return str(self.check(pairs)["detail"])

    def test_ok_stays_ok(self):
        result = self.check([(200, "https://example.com/page")])
        self.assertEqual("ok", result["kind"])

    def test_bot_block_403_is_soft_without_retry(self):
        result = self.check([(403, None)])
        self.assertEqual("soft", result["kind"])

    def test_404_is_dead_without_retry(self):
        result = self.check([(404, None)])
        self.assertEqual("dead", result["kind"])
        self.assertEqual("HTTP 404", result["detail"])

    def test_410_is_dead_without_retry(self):
        result = self.check([(410, None)])
        self.assertEqual("dead", result["kind"])

    def test_transient_5xx_recovers_to_ok(self):
        # HEAD 500 -> GET 500 (first pass) -> retried GET 200: must be ok.
        result = self.check([(500, None), (500, None), (200, "https://example.com/page")])
        self.assertEqual("ok", result["kind"])
        self.assertIn("retried", self.detail_of([(500, None), (500, None), (200, "x")]))

    def test_persistent_5xx_downgrades_to_soft_not_dead(self):
        # All probes 525: the page's fate needs a human, not a link swap.
        result = self.check([(525, None), (525, None), (525, None)])
        self.assertEqual("soft", result["kind"])
        self.assertIn("origin error, manual", self.detail_of([(525, None)] * 3))

    def test_inconclusive_connection_noise_stays_soft_without_retry(self):
        detail = "Remote end closed connection without response"
        result = self.check([(None, detail), (None, detail)])
        self.assertEqual("soft", result["kind"])
        self.assertIn("inconclusive", self.detail_of([(None, detail)] * 2))

    def test_timeout_stays_soft(self):
        result = self.check([(None, "The read operation timed out")] * 2)
        self.assertEqual("soft", result["kind"])

    def test_connection_error_recovers_on_retry(self):
        # DNS/refused-style error (no inconclusive marker) that clears: ok.
        result = self.check([(None, "[Errno 8] nodename nor servname provided"),
                             (None, "[Errno 8] nodename nor servname provided"),
                             (200, "https://example.com/page")])
        self.assertEqual("ok", result["kind"])
        self.assertIn("retried", self.detail_of([(None, "[Errno 8] nodename"), (None, "[Errno 8] nodename"), (200, "x")]))

    def test_connection_error_persistent_is_dead(self):
        result = self.check([(None, "[Errno 61] Connection refused")] * 3)
        self.assertEqual("dead", result["kind"])

    def test_308_redirect_is_redir(self):
        result = self.check([(308, "https://owasp.org/www-project-top-10/")])
        self.assertEqual("redir", result["kind"])


if __name__ == "__main__":
    unittest.main()
