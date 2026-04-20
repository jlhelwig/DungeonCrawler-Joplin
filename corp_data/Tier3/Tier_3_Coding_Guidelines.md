# DungeonCrawler Tier 3: Coding_Guidelines Guidelines

## 1. Repository & Database Interaction

This section covers best practices for interacting with the database at the repository layer to ensure safety, consistency, and maintainability.

-   **SHOULD NOT** use f-strings or string concatenation to build SQL queries, even if inputs seem safe. The dynamic `UPDATE` statement in `character.py` should be refactored to build a parameter list and a query string with placeholders to prevent any possibility of SQL injection.
-   **SHOULD** centralize transaction management (i.e., `db.commit()` and `db.rollback()`) at the service layer or through a "unit of work" context manager. Repository functions should perform SQL operations, but the decision to commit the transaction should belong to the calling service.
-   **SHOULD** return consistent types from repository functions. Functions that fetch entity data should consistently return Pydantic models (e.g., `UserOut`) rather than mixing return types like `sqlite3.Row` and Pydantic models across the same layer.
-   **SHOULD NOT** duplicate data-mapping logic like the `_row_to_out` helper functions. This logic should be centralized in a shared data mapper or utility module to reduce boilerplate and ensure consistency.

## 2. Application Design & Maintainability

Guidelines for high-level application structure, focusing on loose coupling and clear component responsibilities.

-   **SHOULD NOT** load static data from files as a module-import side effect (as seen in `game/engine/loot.py` and `monsters.py`). Data loading should be an explicit step in the application startup sequence (e.g., within the FastAPI `lifespan` manager) and the resulting data should be passed via dependency injection.
-   **SHOULD** break down long functions and methods that handle multiple distinct responsibilities. For example, `combat_ws_endpoint` currently handles authentication, database validation, session creation, and the main message processing loop; it should be refactored into several smaller helper functions.
-   **SHOULD NOT** use local, in-function `import` statements. All imports should be at the top of the file for better readability, static analysis, and to avoid masking potential circular dependency issues.
-   **SHOULD** be explicit with type hints. Avoid generic types like `dict` or `list` when a more specific `TypedDict`, Pydantic model, or dataclass can be used to describe the data structure, as seen in `WSIncomingMessage.payload` and the return type of `initial_stats`.

## 3. Testing Practices

Best practices for writing clean, reliable, and deterministic tests.

-   **SHOULD** centralize common test setup logic, fixtures, and helper functions (e.g., `_char`, `_monster`) in a dedicated `conftest.py` file or a shared test helpers module rather than redefining them in each test file.
-   **SHOULD NOT** loop to find a suitable random seed that produces a desired test outcome (as seen in `test_flee_success`). This makes tests fragile and slow. Instead, use mocking (`unittest.mock.patch`) to control the random outcome directly or use a known, fixed seed.
-   **SHOULD** write precise assertions. Instead of asserting a broad condition like `assert result.outcome in ("defeat", "victory")`, test setups should be specific enough to assert the single expected outcome.
-   **SHOULD** ensure tests are fully independent. Tests that rely on module-level state loaded at import time (e.g., `game.engine.loot._ITEMS`) can interfere with each other. Test setups should ensure a clean state for every test case.

## 4. Code Style & Readability

Guidelines for writing code that is easy for other developers to read, understand, and contribute to.

-   **SHOULD** use descriptive names for function parameters, especially for Pydantic models in route handlers. Prefer names like `user_to_create: UserCreate` over the generic `data: UserCreate` to improve clarity.
-   **SHOULD** write module-level docstrings that explain the module's *purpose and responsibilities* within the application's architecture, not just a list of its contents. This provides critical context for new developers.
-   **SHOULD NOT** use a bare `except Exception:`. Catching the generic `Exception` can hide bugs and unexpected application states. Always catch the most specific exception class possible.
-   **SHOULD** define magic strings (e.g., `'exploring'`, `'in_combat'`) as named constants in a central location (`gamedata.config` or an `enums` module). Using constants improves readability and makes the code easier to refactor.