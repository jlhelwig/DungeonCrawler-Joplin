from typing import Literal, Optional
from pydantic import BaseModel


class CombatEventOut(BaseModel):
    actor: str
    action: str
    damage: int
    description: str


class DroppedItemOut(BaseModel):
    item_id: str
    name: str
    rarity: str
    quantity: int = 1


# ── WebSocket message models (Tier 2: all WS messages are Pydantic) ──────────

class WSIncomingMessage(BaseModel):
    """Client → server. Must have type + payload."""
    type: Literal["combat_action"]
    payload: dict


class CombatActionPayload(BaseModel):
    action: Literal["attack", "flee"]


# Server → client message wrappers

class WSMessage(BaseModel):
    """Base outgoing message envelope (Tier 2: type + payload required)."""
    type: str
    payload: dict


class CombatStartPayload(BaseModel):
    session_id: str
    floor: int
    monster_id: str
    monster_name: str
    monster_hp: int
    monster_max_hp: int
    character_hp: int
    character_max_hp: int
    turn: int = 1


class CombatResultPayload(BaseModel):
    turn: int
    events: list[CombatEventOut]
    character_hp: int
    monster_hp: int
    character_hp_delta: int
    monster_hp_delta: int


class CombatEndPayload(BaseModel):
    outcome: Literal["victory", "defeat", "fled"]
    xp_gained: int
    gold_gained: int
    loot: list[DroppedItemOut]
    character_level: int
    character_hp: int
    leveled_up: bool


class ErrorPayload(BaseModel):
    message: str
    code: str = "action_invalid"
