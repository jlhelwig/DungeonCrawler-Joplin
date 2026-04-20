from typing import Final

MAX_LEVEL: Final[int] = 20

# XP required to reach each level (index = level, value = total XP needed)
XP_TABLE: Final[list[int]] = [
    0,      # level 1 (starting)
    100,    # level 2
    250,    # level 3
    450,    # level 4
    700,    # level 5
    1000,   # level 6
    1350,   # level 7
    1750,   # level 8
    2200,   # level 9
    2700,   # level 10
    3300,   # level 11
    4000,   # level 12
    4800,   # level 13
    5700,   # level 14
    6700,   # level 15
    7800,   # level 16
    9000,   # level 17
    10300,  # level 18
    11700,  # level 19
    13200,  # level 20
]

# Base stats at level 1 per class
BASE_STATS: Final[dict[str, dict[str, int]]] = {
    "warrior": {"max_hp": 120, "attack": 15, "defense": 10},
    "rogue":   {"max_hp":  80, "attack": 20, "defense":  6},
    "mage":    {"max_hp":  60, "attack": 28, "defense":  4},
}

# Stat gains per level-up
LEVEL_UP_GAINS: Final[dict[str, dict[str, int]]] = {
    "warrior": {"max_hp": 15, "attack": 2, "defense": 2},
    "rogue":   {"max_hp": 10, "attack": 3, "defense": 1},
    "mage":    {"max_hp":  8, "attack": 4, "defense": 1},
}

# Combat constants
DAMAGE_VARIANCE: Final[int]         = 5   # ± this amount on player attacks
MONSTER_DAMAGE_VARIANCE: Final[int] = 3   # ± this amount on monster attacks
MIN_DAMAGE: Final[int]              = 1
FLEE_BASE_CHANCE: Final[float]      = 0.40

# WebSocket limits (Tier 1 S2 / Tier 2)
WS_MAX_MESSAGE_BYTES: Final[int]    = 4096
WS_RATE_LIMIT_PER_SECOND: Final[int] = 5
WS_IDLE_TIMEOUT_SECONDS: Final[int] = 300

# Dungeon
MAX_DUNGEON_FLOOR: Final[int] = 10
