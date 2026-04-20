# DungeonCrawler Tier 3: Documentation Guidelines

## 1. Naming and Style

Guidelines for consistent and understandable naming conventions and coding style.

-   **SHOULD** use a single leading underscore (`_`) for internal helper functions and module-level variables not intended for use outside the module.
-   **SHOULD** write descriptive test function names in the format `test_action_under_test_when_condition_then_expected_outcome`.
-   **SHOULD NOT** create duplicative functions with minor variations. For example, `calculate_damage` and `calculate_monster_damage` should be consolidated into a single, more generic function.
-   **SHOULD** maintain consistent return types within a given architectural layer. For instance, all public functions in the `repositories` layer should consistently return either Pydantic models or raw database rows, but not a mix of both.

## 2. Architecture and Separation of Concerns

Guidelines for maintaining the layered architecture and ensuring clear boundaries between components.

-   **SHOULD** keep pure, stateless game logic and calculations within the `engine` layer. All state-mutating business logic and database transactions belong in the `services` layer.
-   **SHOULD NOT** introduce module-level mutable state (e.g., global dictionaries like `_sessions`). State should be managed by explicit objects or external services (e.g., Redis) for better testability and scalability.
-   **SHOULD NOT** create circular dependencies or import from a higher-level layer into a lower-level one. For example, the `services` layer should not import private variables from the `engine` layer.
-   **SHOULD** centralize all direct database interactions within the `repositories` layer. The `services` layer should call repositories instead of executing SQL directly.

## 3. Functions and Readability

Guidelines for writing clean, maintainable, and well-documented functions.

-   **SHOULD** refactor functions that exceed 40-50 lines or have a nesting depth greater than three levels. Complex functions like `combat_ws_endpoint` and `_finalize_combat` should be broken down into smaller, single-purpose helpers.
-   **SHOULD** write clear docstrings for all public functions in the `services` and `engine` layers. Docstrings should describe the function's purpose, key parameters, and what it returns.
-   **SHOULD NOT** use `type: ignore` comments to suppress errors from potentially `None` return values. The code must explicitly handle the `None` case with conditional checks.
-   **SHOULD** pass an explicit `random.Random` instance as an argument to any function that involves randomness. This ensures that logic can be deterministically tested and avoids reliance on the global `random` module state.

## 4. Testing

Guidelines for writing effective, reliable, and maintainable tests.

-   **SHOULD** provide a seeded `random.Random` instance to functions under test to ensure deterministic and repeatable outcomes for any logic involving randomness.
-   **SHOULD NOT** write tests that loop to find a random seed that produces a desired outcome. Instead, mock the random number generator or use a pre-selected seed known to produce the required result.
-   **SHOULD NOT** import private variables or functions (e.g., `_TEMPLATES`) from application modules into tests. Tests should interact with the public API of the code they are testing.
-   **SHOULD** use helper functions or `pytest` fixtures to create and reuse common test data structures, such as character and monster stats.

## 5. Error Handling and Database

Guidelines for robust error handling and safe, consistent database operations.

-   **SHOULD** use the custom application exceptions defined in `services.exceptions` (e.g., `NotFoundError`, `ForbiddenError`) to signal business rule failures from the `services` layer.
-   **SHOULD** wrap all related database writes for a single business operation within one transaction. The transaction should be committed only after all operations have succeeded.
-   **SHOULD** execute all synchronous, blocking I/O (including all database calls) within `fastapi.concurrency.run_in_threadpool` when called from an `async` function to avoid blocking the event loop.
-   **SHOULD NOT** use f-strings to dynamically construct the structure of an SQL query. While parameter substitution for values is safe, building the query statement itself from variables can be a security risk.