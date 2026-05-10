"""SQLite helpers: load CSV into a database and execute named SQL files.

A "named query file" is a regular .sql file where each query is preceded by a
comment of the form ``-- name: my_query_name``. Queries are separated by ``;``.
This is intentionally simple and dependency-free.
"""

from __future__ import annotations

import re
import sqlite3
from collections.abc import Iterator
from pathlib import Path

import pandas as pd


def load_sqlite(csv_path: Path, db_path: Path, table: str = "service_requests") -> Path:
    """Load ``csv_path`` into ``db_path`` as table ``table`` (replace mode)."""
    csv_path = Path(csv_path)
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(csv_path, low_memory=False)
    # SQLite has no native datetime: store as ISO strings, but keep numeric where possible.
    for col in ("created_date", "closed_date", "due_date", "resolution_action_updated_date"):
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
            df[col] = df[col].dt.strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(str(db_path)) as conn:
        df.to_sql(table, conn, if_exists="replace", index=False)
        conn.execute(f"CREATE INDEX IF NOT EXISTS idx_{table}_status ON {table}(status);")
        conn.execute(f"CREATE INDEX IF NOT EXISTS idx_{table}_borough ON {table}(borough);")
        conn.execute(
            f"CREATE INDEX IF NOT EXISTS idx_{table}_complaint ON {table}(complaint_type);"
        )
    return db_path


_NAME_RE = re.compile(r"--\s*name\s*:\s*([A-Za-z0-9_]+)", re.IGNORECASE)


def parse_named_queries(sql_text: str) -> list[tuple[str, str]]:
    """Parse the named-queries file into a list of (name, sql) pairs.

    A query starts at a ``-- name: foo`` line and ends at the next ``-- name:``
    line or end-of-file. The SQL chunk may contain multiple semicolon-terminated
    statements; we keep them together so callers can run the whole chunk.
    """
    lines = sql_text.splitlines()
    sections: list[tuple[str, list[str]]] = []
    current_name: str | None = None
    current_buf: list[str] = []
    for line in lines:
        m = _NAME_RE.match(line.strip())
        if m:
            if current_name is not None:
                sections.append((current_name, current_buf))
            current_name = m.group(1)
            current_buf = []
        else:
            if current_name is not None:
                current_buf.append(line)
    if current_name is not None:
        sections.append((current_name, current_buf))

    out: list[tuple[str, str]] = []
    for name, buf in sections:
        sql = "\n".join(buf).strip()
        # Strip trailing semicolon for single-statement returns
        if sql.endswith(";"):
            sql = sql[:-1].strip()
        if sql:
            out.append((name, sql))
    return out


def execute_sql_file(db_path: Path, sql_path: Path) -> Iterator[tuple[str, pd.DataFrame]]:
    """Yield ``(name, dataframe)`` for each named query in ``sql_path``."""
    sql_text = Path(sql_path).read_text(encoding="utf-8")
    queries = parse_named_queries(sql_text)
    with sqlite3.connect(str(db_path)) as conn:
        for name, sql in queries:
            try:
                df = pd.read_sql_query(sql, conn)
            except Exception as exc:
                df = pd.DataFrame({"error": [str(exc)]})
            yield name, df


def execute_ddl(db_path: Path, sql_path: Path) -> None:
    sql_text = Path(sql_path).read_text(encoding="utf-8")
    with sqlite3.connect(str(db_path)) as conn:
        conn.executescript(sql_text)
