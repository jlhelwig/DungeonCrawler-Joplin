"""All SQL for the characters and inventory tables. Parameterized queries only."""
import sqlite3
from typing import Optional
from uuid import uuid4

from game.models.character import CharacterOut


def create_character(
    db: sqlite3.Connection,
    user_id: str,
    name: str,
    char_class: str,
    max_hp: int,
    hp: int,
    attack: int,
    defense: int,
) -> CharacterOut:
    char_id = str(uuid4())
    db.execute(
        """
        INSERT INTO characters
            (id, user_id, name, class, level, xp, hp, max_hp, attack, defense, gold)
        VALUES (?, ?, ?, ?, 1, 0, ?, ?, ?, ?, 0)
        """,
        (char_id, user_id, name, char_class, hp, max_hp, attack, defense),
    )
    return get_by_id(db, char_id)  # type: ignore[return-value]


def get_by_id(db: sqlite3.Connection, char_id: str) -> Optional[CharacterOut]:
    row = db.execute("SELECT * FROM characters WHERE id = ?", (char_id,)).fetchone()
    return _row_to_out(row) if row else None


def list_for_user(db: sqlite3.Connection, user_id: str) -> list[CharacterOut]:
    rows = db.execute(
        "SELECT * FROM characters WHERE user_id = ? ORDER BY created_at DESC",
        (user_id,),
    ).fetchall()
    return [_row_to_out(r) for r in rows]


def soft_delete(db: sqlite3.Connection, char_id: str) -> None:
    db.execute(
        "UPDATE characters SET status = 'dead', updated_at = datetime('now') WHERE id = ?",
        (char_id,),
    )


def update_stats(
    db: sqlite3.Connection,
    char_id: str,
    *,
    hp: Optional[int] = None,
    max_hp: Optional[int] = None,
    xp: Optional[int] = None,
    level: Optional[int] = None,
    gold: Optional[int] = None,
    attack: Optional[int] = None,
    defense: Optional[int] = None,
) -> CharacterOut:
    fields: list[str] = ["updated_at = datetime('now')"]
    params: list = []
    if hp is not None:
        fields.append("hp = ?"); params.append(hp)
    if max_hp is not None:
        fields.append("max_hp = ?"); params.append(max_hp)
    if xp is not None:
        fields.append("xp = ?"); params.append(xp)
    if level is not None:
        fields.append("level = ?"); params.append(level)
    if gold is not None:
        fields.append("gold = ?"); params.append(gold)
    if attack is not None:
        fields.append("attack = ?"); params.append(attack)
    if defense is not None:
        fields.append("defense = ?"); params.append(defense)
    params.append(char_id)
    db.execute(f"UPDATE characters SET {', '.join(fields)} WHERE id = ?", params)  # noqa: S608
    return get_by_id(db, char_id)  # type: ignore[return-value]


def add_inventory_item(
    db: sqlite3.Connection,
    char_id: str,
    item_id: str,
    quantity: int = 1,
) -> None:
    inv_id = str(uuid4())
    db.execute(
        """
        INSERT INTO inventory (id, character_id, item_id, quantity)
        VALUES (?, ?, ?, ?)
        """,
        (inv_id, char_id, item_id, quantity),
    )


def _row_to_out(row: sqlite3.Row) -> CharacterOut:
    return CharacterOut(
        id=row["id"],
        user_id=row["user_id"],
        name=row["name"],
        char_class=row["class"],
        level=row["level"],
        xp=row["xp"],
        hp=row["hp"],
        max_hp=row["max_hp"],
        attack=row["attack"],
        defense=row["defense"],
        gold=row["gold"],
        status=row["status"],
        created_at=row["created_at"],
    )
