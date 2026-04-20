"""
Immutable audit log repository (Tier 1 S5).
ONLY exposes append — no update/delete methods exist.
"""
import json
import sqlite3
from typing import Optional


def append(
    db: sqlite3.Connection,
    event_type: str,
    user_id: str,
    character_id: Optional[str] = None,
    details: Optional[dict] = None,
) -> None:
    db.execute(
        """
        INSERT INTO audit_log (event_type, user_id, character_id, details)
        VALUES (?, ?, ?, ?)
        """,
        (
            event_type,
            user_id,
            character_id,
            json.dumps(details) if details else None,
        ),
    )
