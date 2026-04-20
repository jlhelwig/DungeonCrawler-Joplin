# DungeonCrawler Tier 3: Testing Guidelines

### 1. Test Naming and Organization

Guidelines for structuring test files and naming test cases to improve clarity and discoverability.

-   **SHOULD** group related tests using a class (e.g., `TestCalculateDamage`). This organizes tests for a single function or logical component.
-   **SHOULD** name test functions descriptively to reflect the behavior under test, such as `test_when_condition_then_behavior` (e.g., `test_victory_when_monster_hp_reduced_to_zero`).
-   **SHOULD** use private helper functions (e.g., `_char`, `_monster`) within a test file to create common test objects and reduce boilerplate code.

### 2. Determinism and Reliability

Guidelines for ensuring tests are fast, reliable, and free of intermittent failures.

-   **SHOULD NOT** loop to find a random seed that produces a desired outcome (as seen in `test_flee_success_ends_combat`). This makes tests brittle and slow.
-   **SHOULD** control randomness by mocking the random number generator or creating a fake, predictable RNG instance for the test.
-   **SHOULD** write precise assertions. A test designed for a single outcome should assert that specific outcome, not a set of possibilities (e.g., `assert result.outcome == "defeat"`, not `assert result.outcome in ("defeat", "victory")`).
-   **SHOULD** ensure every test case is deterministic. Given the same inputs, a test must always produce the same result and pass or fail consistently.

### 3. Test Data and Isolation

Guidelines for managing test data and dependencies to ensure tests are isolated and robust against refactoring.

-   **SHOULD** define necessary test data (e.g., monster stats, drop tables) within the test file or a dedicated test data module.
-   **SHOULD NOT** import internal, private variables from implementation modules (e.g., `from game.engine.monsters import _TEMPLATES`). This creates tight coupling and makes tests fragile.
-   **SHOULD** write pure unit tests that have no external dependencies like databases or networks, as demonstrated in the existing `tests/engine/` files.
-   **SHOULD** test for the immutability of inputs where applicable (e.g., `test_no_mutation_of_input_stats`), ensuring functions are free of side effects.

### 4. Readability and Maintainability

Guidelines for writing tests that are easy for other developers to understand and maintain.

-   **SHOULD** use `pytest.mark.parametrize` to execute the same test logic with different sets of inputs, reducing code duplication (e.g., testing `initial_stats` for each character class).
-   **SHOULD** structure tests using the "Arrange, Act, Assert" (AAA) pattern to create a clear, logical flow.
-   **SHOULD** write a clear module-level docstring for each test file that defines its scope (e.g., `"""Pure unit tests for game/engine/combat.py..."""`).
-   **SHOULD NOT** test multiple distinct behaviors in a single test function. Each test should have a single, clear reason to fail.