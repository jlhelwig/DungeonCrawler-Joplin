"""
Server-side loot generation — never trusts client values.
All randomness goes through the provided RNG instance for testability.
"""
import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

_DATA_FILE = Path(__file__).parent.parent.parent / "gamedata" / "items.json"

_ITEMS: dict[str, dict] = {}


def _load() -> None:
    global _ITEMS
    raw: list[dict] = json.loads(_DATA_FILE.read_text())
    _ITEMS = {item["id"]: item for item in raw}


_load()


@dataclass(frozen=True)
class DroppedItem:
    item_id: str
    name: str
    rarity: str
    quantity: int = 1


def get_item(item_id: str) -> dict:
    if item_id not in _ITEMS:
        raise KeyError(f"Unknown item: {item_id!r}")
    return _ITEMS[item_id]


def is_legendary(item_id: str) -> bool:
    return _ITEMS.get(item_id, {}).get("rarity") == "legendary"


def roll_drops(
    drop_table: list[dict],
    rng: Optional[random.Random] = None,
) -> list[DroppedItem]:
    """
    Roll each entry in a drop_table independently.
    Each entry: {"item_id": str, "weight": int (out of 100)}.
    Server generates all outcomes — client never influences this.
    """
    _rng = rng or random.Random()
    drops: list[DroppedItem] = []
    for entry in drop_table:
        if _rng.randint(1, 100) <= entry["weight"]:
            item = _ITEMS.get(entry["item_id"])
            if item:
                drops.append(DroppedItem(
                    item_id=entry["item_id"],
                    name=item["name"],
                    rarity=item["rarity"],
                ))
    return drops


def generate_combat_loot(
    monster_id: str,
    monster_templates: dict,
    rng: Optional[random.Random] = None,
) -> list[DroppedItem]:
    """Generate loot for a defeated monster using its drop table."""
    template = monster_templates.get(monster_id, {})
    drop_table = template.get("drop_table", [])
    return roll_drops(drop_table, rng)
