"""Unit tests for game/engine/leveling.py."""
import pytest

from game.engine.leveling import (
    calculate_level_up,
    initial_stats,
    xp_for_next_level,
)
from gamedata.config import MAX_LEVEL, XP_TABLE


class TestInitialStats:
    def test_warrior_has_high_hp(self) -> None:
        stats = initial_stats("warrior")
        assert stats["max_hp"] >= 100

    def test_mage_has_high_attack(self) -> None:
        assert initial_stats("mage")["attack"] > initial_stats("warrior")["attack"]

    def test_hp_equals_max_hp_at_start(self) -> None:
        for cls in ("warrior", "rogue", "mage"):
            s = initial_stats(cls)
            assert s["hp"] == s["max_hp"]

    def test_starts_at_level_1_xp_0(self) -> None:
        for cls in ("warrior", "rogue", "mage"):
            s = initial_stats(cls)
            assert s["level"] == 1
            assert s["xp"] == 0


class TestXpForNextLevel:
    def test_level_1_needs_xp(self) -> None:
        assert xp_for_next_level(1) == XP_TABLE[1]

    def test_max_level_returns_none(self) -> None:
        assert xp_for_next_level(MAX_LEVEL) is None

    def test_thresholds_are_increasing(self) -> None:
        thresholds = [xp_for_next_level(lvl) for lvl in range(1, MAX_LEVEL)]
        assert thresholds == sorted(thresholds)


class TestCalculateLevelUp:
    def test_no_level_up_below_threshold(self) -> None:
        assert calculate_level_up(1, 0, "warrior") is None

    def test_level_up_at_threshold(self) -> None:
        threshold = XP_TABLE[1]
        result = calculate_level_up(1, threshold, "warrior")
        assert result is not None
        assert result.new_level == 2

    def test_gains_are_positive(self) -> None:
        threshold = XP_TABLE[1]
        result = calculate_level_up(1, threshold, "mage")
        assert result is not None
        assert result.hp_gain > 0
        assert result.attack_gain > 0

    def test_no_level_up_at_max_level(self) -> None:
        assert calculate_level_up(MAX_LEVEL, 9_999_999, "warrior") is None

    def test_pure_function_does_not_mutate(self) -> None:
        xp = XP_TABLE[1]
        calculate_level_up(1, xp, "rogue")
        assert xp == XP_TABLE[1]  # XP_TABLE unchanged
