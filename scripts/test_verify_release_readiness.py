#!/usr/bin/env python3
"""Regression fixtures for verify_release_readiness.py.

Pins the wrapper semantics the release gate depends on:

  1. printable_command never leaks the machine-local interpreter path;
  2. a failing step fails fast — later steps in the same book are skipped;
  3. missing pandoc fails closed before any check runs;
  4. --book agent skips the growth-only online sweep;
  5. the growth offline plan wires the right steps in the right order.

Runs entirely offline against monkeypatched fakes; no pandoc, no network.
"""

from __future__ import annotations

import io
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import verify_release_readiness as vrr  # noqa: E402

ROOT = vrr.ROOT


class PrintableCommandTests(unittest.TestCase):
    def test_interpreter_path_is_normalized(self) -> None:
        command = [sys.executable, str(ROOT / "scripts" / "verify_tech_cards.py")]
        rendered = vrr.printable_command(command)
        self.assertEqual(rendered, "python3 scripts/verify_tech_cards.py")
        self.assertNotIn("/Applications/", rendered)
        self.assertNotIn("/usr/", rendered)


class PlanTests(unittest.TestCase):
    def test_growth_plan_order_regression_then_checks(self) -> None:
        labels = [label for label, _ in vrr.GROWTH_REGRESSION + vrr.GROWTH_CHECKS]
        self.assertEqual(
            labels,
            [
                "growth reference verifier regression",
                "growth link sweep classifier regression",
                "growth reference format check",
                "growth export render smoke",
            ],
        )

    def test_agent_plan_order_regression_then_checks(self) -> None:
        labels = [label for label, _ in vrr.AGENT_REGRESSION + vrr.AGENT_CHECKS]
        self.assertEqual(
            labels,
            [
                "agent best-practices verifier regression",
                "agent best-practices format/refs/terminology check",
                "agent best-practices export render smoke",
            ],
        )


class MainTests(unittest.TestCase):
    def _run(self, argv: list[str], **patches: object) -> tuple[int, str]:
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        with redirect_stdout(out_buf), redirect_stderr(err_buf):
            code = vrr.main(argv)
        return code, out_buf.getvalue() + err_buf.getvalue()

    def test_missing_pandoc_fails_closed_before_running(self) -> None:
        run_step = mock.Mock()
        with mock.patch.object(vrr.shutil, "which", return_value=None), \
                mock.patch.object(vrr, "run_step", run_step):
            code, out = self._run([])
        self.assertEqual(code, 2)
        self.assertIn("pandoc not found", out)
        run_step.assert_not_called()

    def test_failing_step_fails_fast_within_book(self) -> None:
        # First growth step fails; growth checks must be skipped, but the
        # agent book still runs (its steps assume nothing about growth).
        codes = {
            "growth reference verifier regression": 1,
            "agent best-practices verifier regression": 0,
            "agent best-practices format/refs/terminology check": 0,
            "agent best-practices export render smoke": 0,
        }
        ran: list[str] = []

        def fake_run_step(label: str, command: list[str], results: list) -> int:
            ran.append(label)
            results.append((label, codes.get(label, 0)))
            return codes.get(label, 0)

        with mock.patch.object(vrr.shutil, "which", return_value="/usr/bin/pandoc"), \
                mock.patch.object(vrr, "run_step", side_effect=fake_run_step):
            code, out = self._run([])
        self.assertEqual(code, 1)
        self.assertNotIn("growth reference format check", ran)
        self.assertNotIn("growth export render smoke", ran)
        self.assertIn("agent best-practices export render smoke", ran)
        self.assertIn("[FAIL(1)] growth reference verifier regression", out)
        self.assertIn("result: FAIL", out)

    def test_online_sweep_skipped_for_agent_book(self) -> None:
        ran: list[str] = []

        def fake_run_step(label: str, command: list[str], results: list) -> int:
            ran.append(label)
            results.append((label, 0))
            return 0

        with mock.patch.object(vrr.shutil, "which", return_value="/usr/bin/pandoc"), \
                mock.patch.object(vrr, "run_step", side_effect=fake_run_step):
            code, out = self._run(["--book", "agent", "--online"])
        self.assertEqual(code, 0)
        self.assertNotIn(vrr.ONLINE_SWEEP[0], ran)
        self.assertIn("online sweep applies to the growth book only", out)

    def test_online_sweep_runs_for_growth_book(self) -> None:
        ran: list[str] = []

        def fake_run_step(label: str, command: list[str], results: list) -> int:
            ran.append(label)
            results.append((label, 0))
            return 0

        with mock.patch.object(vrr.shutil, "which", return_value="/usr/bin/pandoc"), \
                mock.patch.object(vrr, "run_step", side_effect=fake_run_step):
            code, _ = self._run(["--book", "growth", "--online"])
        self.assertEqual(code, 0)
        self.assertIn(vrr.ONLINE_SWEEP[0], ran)


if __name__ == "__main__":
    unittest.main()
