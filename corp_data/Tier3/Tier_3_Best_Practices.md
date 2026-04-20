# DungeonCrawler Tier 3: Best_Practices Guidelines

## 1. Naming, Style, and Readability

Guidelines for improving code clarity and consistency.

- **SHOULD NOT** use local imports within functions (e.g., `random` in `dungeon.py`, `_TEMPLATES` in `combat.py`). All imports SHOULD be at the top of the file for visibility and to avoid potential circular dependency issues.
- **SHOULD** use descriptive names for module-level variables instead of short abbreviations. For example, `_password_hasher` is more readable than `_ph` in `game/auth.py`.
- **SHOULD NOT** suppress type errors with comments like `# type: ignore`. These comments often hide underlying issues, such as in repository functions where a `None` return value is not handled correctly by the caller.
- **SHOULD** use more specific type hints where possible. For instance, `TurnResult.outcome` in `game/engine/combat.py` SHOULD be `Optional[Literal["victory", "defeat", "fled"]]` instead of `Optional[str]` for better type safety.

## 2. Testing Practices

Guidelines for writing more robust, maintainable, and deterministic tests.

- **SHOULD NOT** couple tests to the private implementation details of other modules. For example, `tests/engine/test_loot.py` SHOULD NOT import the private `_TEMPLATES` variable from `game.engine.monsters`.
- **SHOULD** favor deterministic test setups over looping to find a suitable random seed, as seen in `tests/engine/test_combat.py`. Mocks or pre-calculated seeds for specific outcomes lead to more reliable and faster tests.
- **SHOULD** give test helper functions clear, intention-revealing names. For example, `_char` and `_monster` in `tests/engine/test_combat.py` COULD be named `create_test_character_stats` and `create_test_monster_stats` to improve clarity.

## 3. Application Structure and Layering

Guidelines for maintaining a clear separation of concerns between different parts of the application.

- **SHOULD** define WebSocket endpoints in a dedicated router file (e.g., `game/routers/combat_ws.py`) rather than directly in `main.py` to keep the application entry point clean.
- **SHOULD NOT** load static game data as a side effect of a module import (as in `game/engine/loot.py` and `monsters.py`). This creates hidden global state and makes testing difficult. This data SHOULD be loaded into an explicit application state or context.
- **SHOULD** raise domain-specific exceptions from the service layer, and map them to HTTP responses in the router layer or a dedicated exception handler. Directly raising `HTTPException` subclasses from services (e.g., `NotFoundError` in `character.py`) tightly couples business logic to the web framework.
- **SHOULD** centralize core logic to avoid duplication. For instance, JWT decoding logic is present in both `game/auth.py` and `game/websocket/combat.py` and SHOULD be consolidated into a single utility function.

## 4. Repository and Database Interactions

Guidelines for writing safer, more efficient, and more maintainable database access code.

- **SHOULD NOT** use f-strings or other string formatting to build SQL statements, even if the inputs are trusted. The `update_stats` function in `game/repositories/character.py` uses a risky pattern that SHOULD be refactored into a safer alternative.
- **SHOULD** use the `RETURNING` clause in `INSERT` or `UPDATE` statements to retrieve the affected row's data in a single query. This avoids the extra `SELECT` call seen in functions like `create_character` and `update_state`.
- **SHOULD** consistently return Pydantic models from repository functions that map to application models. Returning raw `sqlite3.Row` objects in some cases (e.g., `get_by_username` in `user.py`) creates an inconsistent data access layer.
- **SHOULD** handle optional return values explicitly. Callers of repository functions like `get_by_id` SHOULD perform a `None` check rather than using a type-ignore comment to assert that a value is always returned.