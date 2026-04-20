from dataclasses import dataclass
from typing import Optional

from gamedata.config import BASE_STATS, LEVEL_UP_GAINS, MAX_LEVEL, XP_TABLE


@dataclass(frozen=True)
class LevelUpResult:
    new_level: int
    hp_gain: int
    attack_gain: int
    defense_gain: int
    max_hp_gain: int


def xp_for_next_level(current_level: int) -> Optional[int]:
    """XP threshold to reach next level, or None if already at max."""
    if current_level >= MAX_LEVEL:
        return None
    return XP_TABLE[current_level]


def calculate_level_up(
    current_level: int,
    current_xp: int,
    char_class: str,
) -> Optional[LevelUpResult]:
    """
    Pure function: return level-up gains if XP threshold crossed, else None.
    Does NOT mutate; caller applies the returned deltas.
    """
    if current_level >= MAX_LEVEL:
        return None
    threshold = XP_TABLE[current_level]
    if current_xp < threshold:
        return None
    gains = LEVEL_UP_GAINS[char_class]
    return LevelUpResult(
        new_level=current_level + 1,
        hp_gain=gains["max_hp"],
        max_hp_gain=gains["max_hp"],
        attack_gain=gains["attack"],
        defense_gain=gains["defense"],
    )


def initial_stats(char_class: str) -> dict[str, int]:
    """Return base stats dict for a freshly created character of the given class."""
    base = BASE_STATS[char_class]
    return {
        "level": 1,
        "xp": 0,
        "max_hp": base["max_hp"],
        "hp": base["max_hp"],
        "attack": base["attack"],
        "defense": base["defense"],
        "gold": 0,
    }
