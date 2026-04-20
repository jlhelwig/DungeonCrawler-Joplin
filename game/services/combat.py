"""
Combat service — owns the in-memory CombatSession and delegates to engine.
All random outcomes are server-generated here.
"""
import random
import sqlite3
from dataclasses import dataclass, field
from typing import Optional
from uuid import UUID, uuid4

from fastapi.concurrency import run_in_threadpool

from game.engine import combat as engine
from game.engine import loot as loot_engine
from game.engine import monsters as monster_engine
from game.engine.leveling import calculate_level_up
from game.models.combat import (
    CombatEndPayload,
    CombatResultPayload,
    CombatStartPayload,
    DroppedItemOut,
    CombatEventOut,
)
from game.repositories import audit, character as char_repo, dungeon as dungeon_repo
from game.services.exceptions import BadRequestError, ForbiddenError, NotFoundError


@dataclass
class CombatSession:
    session_id: str
    dungeon_id: str
    character_id: str
    user_id: str
    monster: engine.MonsterCombatStats
    character: engine.CharacterCombatStats
    monster_hp: int
    character_hp: int
    turn: int = 1
    rng: random.Random = field(default_factory=random.Random)


# In-memory store: session_id → CombatSession
_sessions: dict[str, CombatSession] = {}


def get_session(session_id: str) -> Optional[CombatSession]:
    return _sessions.get(session_id)


def create_session(
    dungeon_id: str,
    character_id: str,
    user_id: str,
    character: engine.CharacterCombatStats,
    monster: engine.MonsterCombatStats,
) -> CombatSession:
    session_id = str(uuid4())
    session = CombatSession(
        session_id=session_id,
        dungeon_id=dungeon_id,
        character_id=character_id,
        user_id=user_id,
        monster=monster,
        character=character,
        monster_hp=monster.hp,
        character_hp=character.hp,
    )
    _sessions[session_id] = session
    return session


def remove_session(session_id: str) -> None:
    _sessions.pop(session_id, None)


def build_start_payload(session: CombatSession) -> CombatStartPayload:
    return CombatStartPayload(
        session_id=session.session_id,
        floor=0,  # floor passed from dungeon context, updated in WS handler
        monster_id=session.monster.id,
        monster_name=session.monster.name,
        monster_hp=session.monster_hp,
        monster_max_hp=session.monster.max_hp,
        character_hp=session.character_hp,
        character_max_hp=session.character.max_hp,
        turn=session.turn,
    )


def process_action(
    session: CombatSession,
    action: str,
    db: sqlite3.Connection,
) -> tuple[CombatResultPayload | None, CombatEndPayload | None]:
    """
    Apply one combat action. Returns (result_payload, end_payload).
    Exactly one of the two will be non-None per turn.
    Server is sole authority — client sends intent only.
    """
    if action not in ("attack", "flee"):
        raise BadRequestError(f"Unknown action: {action!r}")

    turn_result = engine.resolve_turn(
        action=action,
        character=session.character,
        monster=session.monster,
        current_monster_hp=session.monster_hp,
        current_character_hp=session.character_hp,
        rng=session.rng,
    )

    session.monster_hp += turn_result.monster_hp_delta
    session.character_hp += turn_result.character_hp_delta

    events_out = [
        CombatEventOut(
            actor=e.actor, action=e.action, damage=e.damage, description=e.description
        )
        for e in turn_result.events
    ]

    if not turn_result.is_combat_over:
        session.turn += 1
        result = CombatResultPayload(
            turn=session.turn,
            events=events_out,
            character_hp=session.character_hp,
            monster_hp=session.monster_hp,
            character_hp_delta=turn_result.character_hp_delta,
            monster_hp_delta=turn_result.monster_hp_delta,
        )
        return result, None

    # Combat over — apply outcomes to DB
    end = _finalize_combat(session, turn_result.outcome or "defeat", events_out, db)
    return None, end


def _finalize_combat(
    session: CombatSession,
    outcome: str,
    events: list[CombatEventOut],
    db: sqlite3.Connection,
) -> CombatEndPayload:
    char = char_repo.get_by_id(db, session.character_id)
    if char is None:
        raise NotFoundError("Character not found during combat finalization")

    xp_gained = 0
    gold_gained = 0
    loot: list[DroppedItemOut] = []
    leveled_up = False
    new_level = char.level
    new_hp = max(0, session.character_hp)
    new_xp = char.xp
    new_gold = char.gold
    new_max_hp = char.max_hp
    new_attack = char.attack
    new_defense = char.defense

    if outcome == "victory":
        xp_gained = session.monster.xp_reward
        gold_gained = session.monster.gold_reward
        new_xp = char.xp + xp_gained
        new_gold = char.gold + gold_gained

        # Server-generated loot
        from game.engine.monsters import _TEMPLATES as monster_templates
        drops = loot_engine.generate_combat_loot(session.monster.id, monster_templates, session.rng)
        for drop in drops:
            char_repo.add_inventory_item(db, session.character_id, drop.item_id)
            loot.append(DroppedItemOut(item_id=drop.item_id, name=drop.name, rarity=drop.rarity))
            if loot_engine.is_legendary(drop.item_id):
                audit.append(db, "legendary_acquired", session.user_id, session.character_id,
                              {"item_id": drop.item_id, "monster": session.monster.id})

        # Check level-up (may chain multiple levels)
        while True:
            lu = calculate_level_up(new_level, new_xp, char.char_class)
            if lu is None:
                break
            new_level = lu.new_level
            new_max_hp += lu.max_hp_gain
            new_attack += lu.attack_gain
            new_defense += lu.defense_gain
            leveled_up = True
            audit.append(db, "level_up", session.user_id, session.character_id,
                          {"new_level": new_level})

        new_hp = min(new_hp, new_max_hp) if new_hp > 0 else new_hp

    elif outcome == "defeat":
        new_hp = 0

    # Write all stat changes in a single transaction (Tier 2: related writes in one tx)
    char_repo.update_stats(
        db, session.character_id,
        hp=new_hp,
        xp=new_xp,
        gold=new_gold,
        level=new_level,
        max_hp=new_max_hp,
        attack=new_attack,
        defense=new_defense,
    )
    if outcome == "defeat":
        char_repo.soft_delete(db, session.character_id)

    # Set dungeon back to exploring (or abandoned if dead)
    new_dungeon_state = "exploring" if outcome != "defeat" else "abandoned"
    dungeon_repo.update_state(db, session.dungeon_id, new_dungeon_state)
    db.commit()

    remove_session(session.session_id)

    return CombatEndPayload(
        outcome=outcome,  # type: ignore[arg-type]
        xp_gained=xp_gained,
        gold_gained=gold_gained,
        loot=loot,
        character_level=new_level,
        character_hp=new_hp,
        leveled_up=leveled_up,
    )
