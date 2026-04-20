from typing import Literal, Optional
from pydantic import BaseModel

DungeonState = Literal["exploring", "in_combat", "completed", "abandoned"]


class DungeonEnter(BaseModel):
    character_id: str


class DungeonOut(BaseModel):
    id: str
    character_id: str
    floor: int
    state: DungeonState
    created_at: str
    updated_at: str


class DungeonMoveResult(BaseModel):
    dungeon: DungeonOut
    encounter: Optional[str] = None   # monster_id if combat triggered
    message: str
