"""
Monster template loading and instantiation.
Static data is loaded once at import time from gamedata/monsters.json.
"""
import json
import random
from pathlib import Path
from typing import Optional
from uuid import UUID

from game.engine.combat import MonsterCombatStats

_DATA_FILE = Path(__file__).parent.parent.parent / "gamedata" / "monsters.json"

_TEMPLATES: dict[str, dict] = {}


def _load() -> None:
    global _TEMPLATES
    raw: list[dict] = json.loads(_DATA_FILE.read_text())
    _TEMPLATES = {m["id"]: m for m in raw}


_load()


def get_template(monster_id: str) -> dict:
    if monster_id not in _TEMPLATES:
        raise KeyError(f"Unknown monster: {monster_id!r}")
    return _TEMPLATES[monster_id]


def monsters_for_floor(floor: int) -> list[str]:
    """Return monster IDs appropriate for the given dungeon floor."""
    return [
        mid for mid, tpl in _TEMPLATES.items()
        if tpl["level_range"][0] <= floor <= tpl["level_range"][1] + 2
    ]


def spawn_monster(
    monster_id: str,
    rng: Optional[random.Random] = None,
) -> MonsterCombatStats:
    """Instantiate a monster from its template, rolling gold reward."""
    _rng = rng or random.Random()
    tpl = get_template(monster_id)
    gold = _rng.randint(tpl["gold_reward_min"], tpl["gold_reward_max"])
    return MonsterCombatStats(
        id=monster_id,
        name=tpl["name"],
        hp=tpl["hp"],
        max_hp=tpl["hp"],
        attack=tpl["attack"],
        defense=tpl["defense"],
        xp_reward=tpl["xp_reward"],
        gold_reward=gold,
    )


def random_monster_for_floor(
    floor: int,
    rng: Optional[random.Random] = None,
) -> MonsterCombatStats:
    _rng = rng or random.Random()
    candidates = monsters_for_floor(floor)
    if not candidates:
        candidates = list(_TEMPLATES.keys())
    chosen = _rng.choice(candidates)
    return spawn_monster(chosen, _rng)
