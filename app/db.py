import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database.db"
INIT_SQL_PATH = BASE_DIR / "sql" / "init_db.sql"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not INIT_SQL_PATH.exists():
        raise FileNotFoundError(f"Database init file not found: {INIT_SQL_PATH}")
    with get_connection() as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        with open(INIT_SQL_PATH, "r", encoding="utf-8") as sql_file:
            conn.executescript(sql_file.read())
