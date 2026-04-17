"""SQLite-backed LangGraph checkpointer so runs can resume after interrupts or crashes."""
from __future__ import annotations

from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver

CHECKPOINT_DB = Path(__file__).resolve().parent.parent / "checkpoints.db"


def get_checkpointer() -> SqliteSaver:
    """Return a SqliteSaver pinned to ./checkpoints.db."""
    # SqliteSaver.from_conn_string returns a context manager in newer versions;
    # we use the raw connection form for a long-lived saver.
    import sqlite3
    conn = sqlite3.connect(str(CHECKPOINT_DB), check_same_thread=False)
    return SqliteSaver(conn)
