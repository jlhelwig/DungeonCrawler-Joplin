"""
Pure combat resolution — no FastAPI, no DB, no global state.
All calculate_* functions are pure: they return values, never mutate inputs.
Random outcome functions accept an optional RNG for deterministic testing.
"""
import random
from dataclasses import dataclass, field
from typing import Optional
from uuid import UUID

from gamedata.config import (
    DAMAGE_VARIANCE,
    FLEE_BASE_CHANCE,
    MIN_DAMAGE,
    MONSTER_DAMAGE_VARIANCE,
)


@dataclass(frozen=True)
class CharacterCombatStats:
    id: UUID
    name: str
    level: int
    hp: int
    max_hp: int
    attack: int
    defense: int


@dataclass(frozen=True)
class MonsterCombatStats:
    id: str
    name: str
    hp: int
    max_hp: int
    attack: int
    defense: int
    xp_reward: int
    gold_reward: int


@dataclass(frozen=True)
class CombatEvent:
    actor: str          # 'player' | 'monster'
    action: str         # 'attack' | 'flee_attempt' | 'flee_success'
    damage: int
    description: str


@dataclass(frozen=True)
class TurnResult:
    events: list[CombatEvent]
    character_hp_delta: int
    monster_hp_delta: int
    is_combat_over: bool
    outcome: Optional[str]   # 'victory' | 'defeat' | 'fled' | None


def calculate_damage(
    attacker_attack: int,
    defender_defense: int,
    rng: Optional[random.Random] = None,
) -> int:
    """Pure: return damage dealt from attacker to defender."""
    _rng = rng or random.Random()
    variance = _rng.randint(-DAMAGE_VARIANCE, DAMAGE_VARIANCE)
    return max(MIN_DAMAGE, attacker_attack - defender_defense + variance)


def calculate_monster_damage(
    monster_attack: int,
    char_defense: int,
    rng: Optional[random.Random] = None,
) -> int:
    _rng = rng or random.Random()
    variance = _rng.randint(-MONSTER_DAMAGE_VARIANCE, MONSTER_DAMAGE_VARIANCE)
    return max(MIN_DAMAGE, monster_attack - char_defense + variance)


def calculate_flee_success(rng: Optional[random.Random] = None) -> bool:
    _rng = rng or random.Random()
    return _rng.random() < FLEE_BASE_CHANCE


def resolve_turn(
    action: str,
    character: CharacterCombatStats,
    monster: MonsterCombatStats,
    current_monster_hp: int,
    current_character_hp: int,
    rng: Optional[random.Random] = None,
) -> TurnResult:
    """
    Pure function: resolve one full turn of combat.
    Returns deltas only — caller applies them to mutable state.
    """
    _rng = rng or random.Random()
    events: list[CombatEvent] = []
    char_hp_delta = 0
    monster_hp_delta = 0

    if action == "flee":
        success = calculate_flee_success(_rng)
        if success:
            events.append(CombatEvent(
                actor="player", action="flee_success", damage=0,
                description=f"{character.name} escapes from {monster.name}!",
            ))
            return TurnResult(events=events, character_hp_delta=0, monster_hp_delta=0,
                              is_combat_over=True, outcome="fled")
        events.append(CombatEvent(
            actor="player", action="flee_attempt", damage=0,
            description=f"{character.name} tries to flee but {monster.name} blocks the path!",
        ))
        # failed flee: monster gets a free attack
        dmg = calculate_monster_damage(monster.attack, character.defense, _rng)
        char_hp_delta -= dmg
        events.append(CombatEvent(
            actor="monster", action="attack", damage=dmg,
            description=f"{monster.name} strikes {character.name} for {dmg} damage!",
        ))
        if current_character_hp + char_hp_delta <= 0:
            return TurnResult(events=events, character_hp_delta=char_hp_delta,
                              monster_hp_delta=0, is_combat_over=True, outcome="defeat")
        return TurnResult(events=events, character_hp_delta=char_hp_delta,
                          monster_hp_delta=0, is_combat_over=False, outcome=None)

    if action == "attack":
        # Player attacks
        p_dmg = calculate_damage(character.attack, monster.defense, _rng)
        monster_hp_delta -= p_dmg
        events.append(CombatEvent(
            actor="player", action="attack", damage=p_dmg,
            description=f"{character.name} attacks {monster.name} for {p_dmg} damage!",
        ))
        if current_monster_hp + monster_hp_delta <= 0:
            return TurnResult(events=events, character_hp_delta=0,
                              monster_hp_delta=monster_hp_delta,
                              is_combat_over=True, outcome="victory")
        # Monster counter-attacks
        m_dmg = calculate_monster_damage(monster.attack, character.defense, _rng)
        char_hp_delta -= m_dmg
        events.append(CombatEvent(
            actor="monster", action="attack", damage=m_dmg,
            description=f"{monster.name} counter-attacks {character.name} for {m_dmg} damage!",
        ))
        if current_character_hp + char_hp_delta <= 0:
            return TurnResult(events=events, character_hp_delta=char_hp_delta,
                              monster_hp_delta=monster_hp_delta,
                              is_combat_over=True, outcome="defeat")
        return TurnResult(events=events, character_hp_delta=char_hp_delta,
                          monster_hp_delta=monster_hp_delta,
                          is_combat_over=False, outcome=None)

    raise ValueError(f"Unknown combat action: {action!r}")
