"""Small helpers for working with the Chinook SQLite database."""
import re
import sqlite3
from pathlib import Path

import pandas as pd


def project_root() -> Path:
    """Return the project root, whether we run from the root or from notebooks/."""
    here = Path.cwd()
    return here.parent if here.name == "notebooks" else here


def get_connection(db_path: Path) -> sqlite3.Connection:
    """Open a connection to the SQLite database (fails clearly if the file is missing)."""
    if not Path(db_path).exists():
        raise FileNotFoundError(f"Database not found: {db_path}")
    return sqlite3.connect(db_path)


def load_queries(sql_file: Path) -> dict:
    """Read sql/queries.sql and return {query_name: sql_text}.

    Each query in the file starts with a line like:  -- name: revenue_by_year
    """
    text = Path(sql_file).read_text(encoding="utf-8")
    parts = re.split(r"^-- name:\s*(\w+)\s*$", text, flags=re.MULTILINE)
    # parts = [preamble, name1, body1, name2, body2, ...]
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def run_query(conn: sqlite3.Connection, sql: str) -> pd.DataFrame:
    """Run a SQL query and return the result as a Pandas DataFrame."""
    return pd.read_sql_query(sql, conn)
