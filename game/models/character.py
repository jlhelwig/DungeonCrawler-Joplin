from typing import Literal, Optional
from pydantic import BaseModel, field_validator

CharacterClass = Literal["warrior", "rogue", "mage"]
CharacterStatus = Literal["alive", "dead"]


class CharacterCreate(BaseModel):
    name: str
    char_class: CharacterClass

    @field_validator("name")
    @classmethod
    def name_valid(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 2 or len(v) > 24:
            raise ValueError("name must be 2–24 characters")
        return v


class CharacterOut(BaseModel):
    id: str
    user_id: str
    name: str
    char_class: str
    level: int
    xp: int
    hp: int
    max_hp: int
    attack: int
    defense: int
    gold: int
    status: CharacterStatus
    created_at: str


class CharacterDelete(BaseModel):
    confirm_delete: bool  # Tier 1 A3: destructive actions require confirmation
