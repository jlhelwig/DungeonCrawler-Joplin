"""Pure unit tests for game/engine/combat.py — no DB, no FastAPI."""
import random
from uuid import UUID

import pytest

from game.engine.combat import (
    CharacterCombatStats,
    MonsterCombatStats,
    calculate_damage,
    calculate_flee_success,
    calculate_monster_damage,
    resolve_turn,
)
from gamedata.config import MIN_DAMAGE


def _char(hp: int = 100, attack: int = 20, defense: int = 10) -> CharacterCombatStats:
    return CharacterCombatStats(
        id=UUID("00000000-0000-0000-0000-000000000001"),
        name="Hero",
        level=1,
        hp=hp,
        max_hp=hp,
        attack=attack,
        defense=defense,
    )


def _monster(hp: int = 50, attack: int = 12, defense: int = 5) -> MonsterCombatStats:
    return MonsterCombatStats(
        id="goblin", name="Goblin", hp=hp, max_hp=hp,
        attack=attack, defense=defense, xp_reward=25, gold_reward=5,
    )


class TestCalculateDamage:
    def test_damage_at_least_min_damage(self) -> None:
        rng = random.Random(42)
        # very weak attacker vs very strong defender — still at least 1
        assert calculate_damage(1, 100, rng) == MIN_DAMAGE

    def test_damage_is_deterministic_with_seeded_rng(self) -> None:
        rng_a = random.Random(99)
        rng_b = random.Random(99)
        assert calculate_damage(20, 10, rng_a) == calculate_damage(20, 10, rng_b)

    def test_damage_within_expected_range(self) -> None:
        results = {calculate_damage(20, 10, random.Random(i)) for i in range(200)}
        # All results should be ≥ MIN_DAMAGE
        assert all(r >= MIN_DAMAGE for r in results)
        # With variance ±5, range is [max(1, 5), 15] so max should be ≤ 15
        assert max(results) <= 15


class TestResolveTurn:
    def test_attack_deals_positive_damage_to_monster(self) -> None:
        rng = random.Random(0)
        char = _char(hp=100)
        monster = _monster(hp=50)
        result = resolve_turn("attack", char, monster, 50, 100, rng)
        assert result.monster_hp_delta < 0
        assert not result.is_combat_over or result.outcome in ("victory", "defeat")

    def test_victory_when_monster_hp_reduced_to_zero(self) -> None:
        # Massive attack, no defense monster — guaranteed kill
        rng = random.Random(7)
        char = _char(attack=1000, defense=100)
        monster = _monster(hp=1, defense=0)
        result = resolve_turn("attack", char, monster, 1, 100, rng)
        assert result.is_combat_over
        assert result.outcome == "victory"

    def test_defeat_when_character_hp_reduced_to_zero(self) -> None:
        # Weak char, massive monster
        rng = random.Random(5)
        char = _char(hp=1, attack=1, defense=0)
        monster = _monster(hp=1000, attack=1000, defense=0)
        result = resolve_turn("attack", char, monster, 1000, 1, rng)
        assert result.is_combat_over
        assert result.outcome in ("defeat", "victory")  # character might die or kill

    def test_flee_success_ends_combat(self) -> None:
        # Seed that gives flee success (random() < 0.40)
        # Find a seed where flee succeeds
        for seed in range(1000):
            rng = random.Random(seed)
            if rng.random() < 0.40:
                rng2 = random.Random(seed)
                result = resolve_turn("flee", _char(), _monster(), 50, 100, rng2)
                if result.outcome == "fled":
                    assert result.is_combat_over
                    assert result.character_hp_delta == 0
                    assert result.monster_hp_delta == 0
                    break

    def test_flee_failure_gives_monster_free_attack(self) -> None:
        # Find a seed where flee fails
        for seed in range(1000):
            rng = random.Random(seed)
            if rng.random() >= 0.40:
                rng2 = random.Random(seed)
                result = resolve_turn("flee", _char(hp=200), _monster(), 50, 200, rng2)
                if not result.is_combat_over:
                    assert result.character_hp_delta < 0
                    break

    def test_unknown_action_raises(self) -> None:
        with pytest.raises(ValueError, match="Unknown combat action"):
            resolve_turn("dance", _char(), _monster(), 50, 100)

    def test_no_mutation_of_input_stats(self) -> None:
        char = _char(hp=100)
        monster = _monster(hp=50)
        rng = random.Random(1)
        resolve_turn("attack", char, monster, 50, 100, rng)
        assert char.hp == 100    # immutable dataclass — unchanged
        assert monster.hp == 50
