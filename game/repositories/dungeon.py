"""All SQL for the dungeons table. Parameterized queries only."""
import sqlite3
from typing import Optional
from uuid import uuid4

from game.models.dungeon import DungeonOut


def create_dungeon(db: sqlite3.Connection, character_id: str) -> DungeonOut:
    dungeon_id = str(uuid4())
    db.execute(
        """
        INSERT INTO dungeons (id, character_id, floor, state)
        VALUES (?, ?, 1, 'exploring')
        """,
        (dungeon_id, character_id),
    )
    return get_by_id(db, dungeon_id)  # type: ignore[return-value]


def get_by_id(db: sqlite3.Connection, dungeon_id: str) -> Optional[DungeonOut]:
    row = db.execute("SELECT * FROM dungeons WHERE id = ?", (dungeon_id,)).fetchone()
    return _row_to_out(row) if row else None


def get_active_for_character(
    db: sqlite3.Connection, character_id: str
) -> Optional[DungeonOut]:
    row = db.execute(
        """
        SELECT * FROM dungeons
        WHERE character_id = ? AND state NOT IN ('completed', 'abandoned')
        ORDER BY created_at DESC LIMIT 1
        """,
        (character_id,),
    ).fetchone()
    return _row_to_out(row) if row else None


def update_state(
    db: sqlite3.Connection,
    dungeon_id: str,
    state: str,
    floor: Optional[int] = None,
) -> DungeonOut:
    if floor is not None:
        db.execute(
            "UPDATE dungeons SET state = ?, floor = ?, updated_at = datetime('now') WHERE id = ?",
            (state, floor, dungeon_id),
        )
    else:
        db.execute(
            "UPDATE dungeons SET state = ?, updated_at = datetime('now') WHERE id = ?",
            (state, dungeon_id),
        )
    return get_by_id(db, dungeon_id)  # type: ignore[return-value]


def _row_to_out(row: sqlite3.Row) -> DungeonOut:
    return DungeonOut(
        id=row["id"],
        character_id=row["character_id"],
        floor=row["floor"],
        state=row["state"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )
