"""All SQL for the users table. Parameterized queries only."""
import sqlite3
from typing import Optional
from uuid import uuid4

from game.models.user import UserOut


def create_user(
    db: sqlite3.Connection,
    username: str,
    email: str,
    hashed_password: str,
) -> UserOut:
    user_id = str(uuid4())
    db.execute(
        """
        INSERT INTO users (id, email, username, hashed_password)
        VALUES (?, ?, ?, ?)
        """,
        (user_id, email, username, hashed_password),
    )
    row = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return _row_to_out(row)


def get_by_username(db: sqlite3.Connection, username: str) -> Optional[sqlite3.Row]:
    return db.execute(
        "SELECT * FROM users WHERE username = ? AND is_active = 1", (username,)
    ).fetchone()


def get_by_id(db: sqlite3.Connection, user_id: str) -> Optional[sqlite3.Row]:
    return db.execute(
        "SELECT * FROM users WHERE id = ? AND is_active = 1", (user_id,)
    ).fetchone()


def username_exists(db: sqlite3.Connection, username: str) -> bool:
    row = db.execute(
        "SELECT 1 FROM users WHERE username = ?", (username,)
    ).fetchone()
    return row is not None


def email_exists(db: sqlite3.Connection, email: str) -> bool:
    row = db.execute(
        "SELECT 1 FROM users WHERE email = ?", (email,)
    ).fetchone()
    return row is not None


def _row_to_out(row: sqlite3.Row) -> UserOut:
    return UserOut(
        id=row["id"],
        username=row["username"],
        email=row["email"],
        created_at=row["created_at"],
    )
