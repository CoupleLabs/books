#!/usr/bin/env python3
"""Single-entry pre-release readiness gate for the two numbered books.

The 2026-10-15~19 audit rounds left each book with a set of passing but
scattered verifiers: reference format checks, export render smoke runs
and (for the growth book) an online link availability sweep. W42 review
asked for a one-command fact base the user can run before a publish
decision, instead of reassembling the command list from README tables.

This wrapper runs, per book, in order:

  1. regression fixtures for the verifier implementations themselves;
  2. the book's offline manuscript checks (references / format /
     cross-references / terminology);
  3. the pandoc export render smoke (fail closed if pandoc is missing).

With ``--online`` it additionally runs the growth book's external link
availability sweep. That sweep is advisory by design (bot-blocked links
are classified, not failed) and supports the human factual pass; it is
never part of the offline gate.

Usage:

  python3 scripts/verify_release_readiness.py              # both books, offline
  python3 scripts/verify_release_readiness.py --book growth
  python3 scripts/verify_release_readiness.py --book agent
  python3 scripts/verify_release_readiness.py --online     # + link sweep (network)
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = ROOT / "scripts"

# (label, command) pairs. Commands are rebuilt relative to this checkout;
# output shows repo-relative paths only.
GROWTH_REGRESSION: list[tuple[str, list[str]]] = [
    (
        "growth reference verifier regression",
        [sys.executable, str(SCRIPT_DIR / "test_verify_ai_personal_growth_refs.py")],
    ),
    (
        "growth link sweep classifier regression",
        [sys.executable, str(SCRIPT_DIR / "test_check_ai_personal_growth_urls.py")],
    ),
    (
        "growth creative project tool regression",
        [sys.executable, str(SCRIPT_DIR / "test_growth_creative_tool.py")],
    ),
    (
        "growth knowledge-base search tool regression",
        [sys.executable, str(SCRIPT_DIR / "test_growth_kb_search_tool.py")],
    ),
    (
        "growth pilot pricing tool regression",
        [sys.executable, str(SCRIPT_DIR / "test_growth_pilot_pricing_tool.py")],
    ),
    (
        "growth PR acceptance tool regression",
        [sys.executable, str(SCRIPT_DIR / "test_growth_pr_acceptance_tool.py")],
    ),
    (
        "growth red-line record tool regression",
        [sys.executable, str(SCRIPT_DIR / "test_growth_redline_record_tool.py")],
    ),
    (
        "growth deliverable card tool regression",
        [sys.executable, str(SCRIPT_DIR / "test_growth_deliverable_card_tool.py")],
    ),
]
GROWTH_CHECKS: list[tuple[str, list[str]]] = [
    (
        "growth reference format check",
        [sys.executable, str(SCRIPT_DIR / "verify_ai_personal_growth_refs.py")],
    ),
    (
        "growth absolutist money-claim sweep",
        [sys.executable, str(SCRIPT_DIR / "verify_growth_absolutist_sweep.py")],
    ),
    (
        "growth export render smoke",
        [sys.executable, str(SCRIPT_DIR / "export_ai_personal_growth_smoke.py")],
    ),
    (
        "growth table overflow audit (headless, skips without Chrome)",
        [sys.executable, str(SCRIPT_DIR / "audit_table_overflow.py"), "--book", "growth"],
    ),
]
AGENT_REGRESSION: list[tuple[str, list[str]]] = [
    (
        "agent best-practices verifier regression",
        [sys.executable, str(SCRIPT_DIR / "test_verify_ai_agent_best_practices.py")],
    ),
]
AGENT_CHECKS: list[tuple[str, list[str]]] = [
    (
        "agent best-practices format/refs/terminology check",
        [sys.executable, str(SCRIPT_DIR / "verify_ai_agent_best_practices.py")],
    ),
    (
        "agent best-practices export render smoke",
        [sys.executable, str(SCRIPT_DIR / "export_ai_agent_best_practices_smoke.py")],
    ),
    (
        "agent table overflow audit (headless, skips without Chrome)",
        [sys.executable, str(SCRIPT_DIR / "audit_table_overflow.py"), "--book", "agent"],
    ),
]
ONLINE_SWEEP: tuple[str, list[str]] = (
    "growth external link availability sweep (advisory, network)",
    [sys.executable, str(SCRIPT_DIR / "check_ai_personal_growth_urls.py")],
)

PANDOC_STEPS = {"growth export render smoke", "agent best-practices export render smoke"}


def printable_command(command: list[str]) -> str:
    """Render a command without leaking machine-local absolute paths."""
    rendered: list[str] = []
    for part in command:
        if part == sys.executable:
            rendered.append("python3")
            continue
        path = Path(part)
        if path.is_absolute():
            try:
                rendered.append(path.resolve().relative_to(ROOT).as_posix())
                continue
            except ValueError:
                pass
        rendered.append(part)
    return " ".join(rendered)


def run_step(label: str, command: list[str], results: list[tuple[str, int]]) -> int:
    print(f"\n=== {label} ===")
    print(f"$ {printable_command(command)}")
    completed = subprocess.run(command, cwd=str(ROOT))
    results.append((label, completed.returncode))
    return completed.returncode


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Single-entry pre-release readiness gate for the two numbered books."
    )
    parser.add_argument(
        "--book",
        choices=("growth", "agent", "both"),
        default="both",
        help="which book to gate (default: both)",
    )
    parser.add_argument(
        "--online",
        action="store_true",
        help="also run the growth book's network link availability sweep (advisory)",
    )
    args = parser.parse_args(argv)

    plan: list[tuple[str, list[tuple[str, list[str]]]]] = []
    if args.book in ("growth", "both"):
        plan.append(("growth", GROWTH_REGRESSION + GROWTH_CHECKS))
    if args.book in ("agent", "both"):
        plan.append(("agent", AGENT_REGRESSION + AGENT_CHECKS))

    export_steps = [
        label
        for _, steps in plan
        for label, _ in steps
        if label in PANDOC_STEPS
    ]
    if export_steps and shutil.which("pandoc") is None:
        print(
            "release readiness FAIL (fail closed): pandoc not found on PATH, "
            f"required by: {', '.join(export_steps)}",
            file=sys.stderr,
        )
        return 2

    results: list[tuple[str, int]] = []
    for book, steps in plan:
        print(f"\n########## book: {book} ##########")
        for label, command in steps:
            code = run_step(label, command, results)
            if code != 0:
                break  # fail fast: later steps assume earlier ones passed

    if args.online:
        if args.book in ("growth", "both"):
            run_step(ONLINE_SWEEP[0], ONLINE_SWEEP[1], results)
        else:
            print("\n(online sweep applies to the growth book only; skipped)")

    print("\n=== release readiness summary ===")
    failed = False
    for label, code in results:
        mark = "ok" if code == 0 else f"FAIL({code})"
        if code != 0:
            failed = True
        print(f"  [{mark}] {label}")
    scope = args.book if args.book != "both" else "both books"
    online_note = " + online sweep" if args.online else ""
    print(f"result: {'FAIL' if failed else 'ok'} ({scope}, offline gate{online_note})")
    print(
        "note: script-verifiable checks only; human factual pass, full read-through "
        "and visual spot-check remain manual pre-publish items"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
