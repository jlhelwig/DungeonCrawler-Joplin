import sqlite3
import logging
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from game.settings import settings

logger = logging.getLogger(__name__)

_DB_PATH = Path(settings.database_path)


def _make_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(_DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db() -> None:
    migration = Path(__file__).parent.parent / "migrations" / "001_initial.sql"
    sql = migration.read_text()
    conn = _make_connection()
    try:
        conn.executescript(sql)
        conn.commit()
        logger.info("Database initialised at %s", _DB_PATH)
    finally:
        conn.close()


@contextmanager
def get_connection() -> Generator[sqlite3.Connection, None, None]:
    """Per-request connection context manager (never shared across threads)."""
    conn = _make_connection()
    try:
        yield conn
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_db() -> Generator[sqlite3.Connection, None, None]:
    """FastAPI Depends-compatible generator."""
    with get_connection() as conn:
        yield conn
