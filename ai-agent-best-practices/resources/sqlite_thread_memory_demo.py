#!/usr/bin/env python3
"""Verify SQLite thread history across independent processes, without model APIs.

Install chapter 1's dependencies plus langgraph-checkpoint-sqlite==3.1.2.
Run from any directory; temporary databases are removed automatically.
"""
import argparse
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

from langchain.agents import create_agent
from langgraph.checkpoint.sqlite import SqliteSaver

from thread_memory_demo import HistoryProbe, check, invoke

FIRST = "我的项目叫纸舟。"
SECOND = "我的项目叫什么？"


def worker(database, thread_id, stage):
    # Closing the saver before the worker exits also closes its SQLite connection.
    with SqliteSaver.from_conn_string(database) as saver:
        agent = create_agent(model=HistoryProbe(), tools=[], checkpointer=saver)
        before = agent.get_state({"configurable": {"thread_id": thread_id}})
        if stage == "restore":
            check(before.values, [FIRST])
        else:
            assert not before.values, "Expected a thread with no saved state"
        inputs = [FIRST] if stage == "write" else (
            [FIRST, SECOND] if stage == "restore" else [SECOND]
        )
        result = invoke(agent, FIRST if stage == "write" else SECOND, thread_id)
        check(result, inputs)
    print(json.dumps({"stage": stage, "inputs": inputs}, ensure_ascii=False))


def readonly_worker(database, thread_id):
    # URI mode=ro is deterministic even when OS permissions permit file writes.
    connection = sqlite3.connect(
        Path(database).resolve().as_uri() + "?mode=ro",
        uri=True, check_same_thread=False,
    )
    try:
        saver = SqliteSaver(connection)
        agent = create_agent(model=HistoryProbe(), tools=[], checkpointer=saver)
        config = {"configurable": {"thread_id": thread_id}}
        check(agent.get_state(config).values, [FIRST])
        try:
            invoke(agent, SECOND, thread_id)
        except sqlite3.OperationalError as error:
            assert error.sqlite_errorcode == sqlite3.SQLITE_READONLY, repr(error)
        else:
            raise AssertionError("Read-only checkpoint write unexpectedly succeeded")
        check(agent.get_state(config).values, [FIRST])
    finally:
        connection.close()
    print(json.dumps({"stage": "readonly", "error": "SQLITE_READONLY"}))


def run_worker(database, thread_id, stage):
    completed = subprocess.run(
        [sys.executable, str(Path(__file__).resolve()), "--worker",
         str(database), thread_id, stage],
        check=True, capture_output=True, text=True, timeout=60,
    )
    return json.loads(completed.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", nargs=3, metavar=("DATABASE", "THREAD", "STAGE"))
    args = parser.parse_args()
    if args.worker:
        database, thread_id, stage = args.worker
        if stage == "readonly":
            readonly_worker(database, thread_id)
        else:
            worker(database, thread_id, stage)
        return
    with tempfile.TemporaryDirectory(prefix="agent-sqlite-memory-") as directory:
        database = Path(directory) / "checkpoints.sqlite"
        assert run_worker(database, "reader-a", "write")["inputs"] == [FIRST]
        assert database.is_file() and database.stat().st_size > 0
        print("PASS: writer process saved history to a SQLite file and exited")
        assert run_worker(database, "reader-a", "readonly")["error"] == "SQLITE_READONLY"
        print("PASS: read-only connection loads history but rejects checkpoint writes; saved history unchanged")
        assert run_worker(database, "reader-a", "restore")["inputs"] == [FIRST, SECOND]
        print("PASS: new process + same database + same thread_id -> history restored")
        assert run_worker(database, "reader-b", "fresh")["inputs"] == [SECOND]
        print("PASS: same database + different thread_id -> previous history absent")
        assert run_worker(Path(directory) / "fresh.sqlite", "reader-a", "fresh")["inputs"] == [SECOND]
        print("PASS: new database + same thread_id -> previous history absent")
    print("Temporary databases removed; verifies state recovery, not model recall or crash recovery.")


if __name__ == "__main__":
    main()
