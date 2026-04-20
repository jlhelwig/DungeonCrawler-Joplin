# DungeonCrawler Tier 2: Coding Rules

## Section 1: FastAPI & API Structure

1.  API endpoints MUST declare Pydantic models for both request bodies and the `response_model` parameter to enforce a strict API contract.
2.  Endpoint functions in route files (`/routers/*.py`) MUST NOT contain business logic; they MUST delegate logic to dedicated service-layer functions.
3.  You MUST use FastAPI's Dependency Injection system for accessing shared resources like database connections or a WebSocket connection manager.
4.  You MUST define separate Pydantic models for API input (e.g., `CharacterCreate`) and output (e.g., `CharacterInDB`) to decouple the API contract from the internal data structure.

## Section 2: Database Interaction (Synchronous SQLite)

1.  All `sqlite3` database operations MUST be executed within a `fastapi.concurrency.run_in_threadpool` call to prevent blocking the async event loop.
2.  SQL queries MUST use parameter substitution (`?` placeholders) for all variable data to prevent SQL injection vulnerabilities. You MUST NOT use f-strings or string concatenation to build queries.
3.  All database write operations that involve multiple steps (e.g., updating player XP and checking for level-up) MUST be wrapped in a single transaction (`connection.commit()`, `connection.rollback()`).
4.  Database interaction logic MUST be isolated in a dedicated data access layer (e.g., `/crud/*.py`). Service-layer functions MUST NOT construct SQL queries directly.

## Section 3: WebSocket Combat Loop

1.  All WebSocket messages, both incoming and outgoing, MUST be JSON-serialized Pydantic models to enforce a strict message schema.
2.  Every WebSocket message model MUST include an `event_type: str` field (e.g., "player_move", "attack_monster") to facilitate routing and handling by a central dispatcher.
3.  The server MUST NOT broadcast the entire game state on every turn; it MUST only send event-specific delta updates (e.g., "damage_dealt", "status_effect_applied").
4.  Active WebSocket connections MUST be managed by a singleton `ConnectionManager` class, which is responsible for broadcasting messages to specific game instances or players.

## Section 4: Game Logic & State Management

1.  Game state (e.g., `Character`, `Monster` stats) MUST be stored in Pydantic models or dataclasses. State modification logic MUST be implemented in separate service classes, not as methods on the state models themselves.
2.  Functions that calculate the result of an action (e.g., `calculate_damage`) MUST be pure functions; they MUST NOT mutate the input state objects directly but instead return the calculated changes.
3.  Game entities like Characters, Monsters, and Items MUST be identified by a `uuid.UUID` to prevent ID collisions if multiple game states are active.
4.  Functions involving random outcomes (e.g., loot drops, attack rolls) MUST accept a random number generator instance as an optional parameter to allow for deterministic testing.

---

## Amendment Authority

| Field | Value |
|---|---|
| **Tier** | Tier 2 — Coding |
| **Authority** | jeff.helwig+lead@gmail.com |
| **Process** | All changes must be submitted via a Scribe ticket and approved by the authority above. Direct edits are prohibited — files are locked (chmod 444). |
