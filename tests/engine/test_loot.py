"""Unit tests for game/engine/loot.py."""
import random

from game.engine.loot import generate_combat_loot, is_legendary, roll_drops


class TestRollDrops:
    def test_empty_drop_table_gives_no_drops(self) -> None:
        assert roll_drops([], random.Random(0)) == []

    def test_100_weight_always_drops(self) -> None:
        table = [{"item_id": "health_potion_small", "weight": 100}]
        for seed in range(20):
            drops = roll_drops(table, random.Random(seed))
            assert len(drops) == 1
            assert drops[0].item_id == "health_potion_small"

    def test_0_weight_never_drops(self) -> None:
        table = [{"item_id": "health_potion_small", "weight": 0}]
        for seed in range(20):
            assert roll_drops(table, random.Random(seed)) == []

    def test_deterministic_with_seeded_rng(self) -> None:
        table = [
            {"item_id": "health_potion_small", "weight": 50},
            {"item_id": "rusty_dagger", "weight": 25},
        ]
        a = roll_drops(table, random.Random(42))
        b = roll_drops(table, random.Random(42))
        assert [d.item_id for d in a] == [d.item_id for d in b]

    def test_rarity_is_populated(self) -> None:
        table = [{"item_id": "health_potion_small", "weight": 100}]
        drops = roll_drops(table, random.Random(1))
        assert drops[0].rarity == "common"


class TestIsLegendary:
    def test_legendary_item_detected(self) -> None:
        assert is_legendary("legendary_sword")

    def test_common_item_not_legendary(self) -> None:
        assert not is_legendary("health_potion_small")

    def test_unknown_item_not_legendary(self) -> None:
        assert not is_legendary("no_such_item")


class TestGenerateCombatLoot:
    def test_generates_list(self) -> None:
        from game.engine.monsters import _TEMPLATES
        result = generate_combat_loot("goblin", _TEMPLATES, random.Random(0))
        assert isinstance(result, list)

    def test_unknown_monster_gives_no_loot(self) -> None:
        result = generate_combat_loot("nonexistent", {}, random.Random(0))
        assert result == []
