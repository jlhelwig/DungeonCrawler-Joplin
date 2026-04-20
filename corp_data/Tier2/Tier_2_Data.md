# DungeonCrawler Tier 2: Data Rules

### 1. SQLite Database Interaction

Rules governing direct interaction with the `sqlite3` database for persisting game states.

1.  All synchronous `sqlite3` operations MUST be executed within an asynchronous context (e.g., a FastAPI route) using `fastapi.concurrency.run_in_threadpool`.
2.  All write operations that modify multiple tables or rows as part of a single logical action (e.g., saving game progress) MUST be wrapped in a transaction (`BEGIN`/`COMMIT`/`ROLLBACK`).
3.  All SQL queries MUST use parameterized statements (e.g., `?` placeholders) for inserting data. You MUST NOT use string formatting (f-strings, `%`, `.format()`) to construct queries with user or game-state data.
4.  Database connections MUST NOT be shared across threads. Connections MUST be acquired and released within the scope of a single request, preferably via a FastAPI dependency.

### 2. Data Modeling and Validation

Rules for defining the structure and ensuring the integrity of in-game data.

1.  All data structures for API requests, API responses, and database persistence MUST be defined using Pydantic models.
2.  The primary player save-state model MUST include a `schema_version` integer field to facilitate future data migrations.
3.  Static game data (e.g., item definitions, monster stats, level progression tables) MUST be loaded from configuration files (e.g., YAML, JSON) into an in-memory cache on application startup. Such data MUST NOT be stored in the SQLite save-state database.
4.  Game state persisted in the database MUST be normalized into separate tables (e.g., `characters`, `inventory`, `dungeon_state`). You MUST NOT store the entire game state as a single, large JSON blob in one column.

### 3. Data Access Layer

Rules for structuring the code that reads from and writes to the database.

1.  All SQL queries and database logic MUST be encapsulated within a dedicated Data Access Layer (DAL) or repository module.
2.  API route handlers and other business logic modules MUST NOT contain raw SQL strings or `sqlite3` cursor operations. They MUST call functions from the DAL.
3.  Functions within the DAL that retrieve data MUST return validated Pydantic models, not raw database tuples or dictionaries.
4.  The DAL MUST be responsible for managing the database connection lifecycle for the operations it performs.

### 4. WebSocket Data Exchange

Rules for handling the real-time flow of data during combat sequences.

1.  All messages sent or received via WebSockets MUST be serialized from or deserialized into a Pydantic model.
2.  WebSocket messages MUST represent discrete game events (e.g., `PlayerAttackAction`, `DamageDealtEvent`) and not the complete game state.
3.  The server MUST validate every action received from a client over a WebSocket against the current server-side game state before applying it. The server MUST NOT trust that client-sent actions are valid.
4.  Sensitive or comprehensive game state information MUST NOT be broadcast to all clients in a session; each client must only receive the data relevant to their perspective.

---

## Amendment Authority

| Field | Value |
|---|---|
| **Tier** | Tier 2 — Data |
| **Authority** | jeff.helwig+lead@gmail.com |
| **Process** | All changes must be submitted via a Scribe ticket and approved by the authority above. Direct edits are prohibited — files are locked (chmod 444). |
