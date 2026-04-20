# DungeonCrawler Tier 2: Platform Rules

### FastAPI Service Definition

1.  MUST define all API path operation functions with `async def`.
2.  MUST use Pydantic models for all request and response bodies to enforce data contracts.
3.  MUST use FastAPI's dependency injection system (`Depends`) to provide access to shared resources like database connections or service classes.
4.  MUST NOT place business logic (e.g., combat resolution, loot generation) directly within path operation functions; this logic MUST be encapsulated in separate service or domain modules.

### Database Interaction

1.  MUST wrap all blocking `sqlite3` library calls in `fastapi.concurrency.run_in_threadpool` to prevent blocking the main event loop.
2.  MUST acquire and release database connections on a per-request basis using a `Depends` provider.
3.  MUST NOT use a single, global database connection object across requests.
4.  MUST use parameterized queries (e.g., using `?` placeholders) for all SQL operations to prevent SQL injection vulnerabilities.

### WebSocket Combat Channel

1.  MUST manage active connections through a single, dedicated `ConnectionManager` instance.
2.  MUST define all WebSocket message payloads as Pydantic models to ensure a consistent and validated communication protocol.
3.  MUST NOT handle complex game state logic within the WebSocket endpoint; state transitions MUST be delegated to a dedicated Combat Service.
4.  MUST gracefully handle `WebSocketDisconnect` exceptions to remove players from the `ConnectionManager` and any active combat instances.

### Configuration and State Management

1.  MUST load all application settings (e.g., database file path, log level) from environment variables via a Pydantic `BaseSettings` class.
2.  MUST NOT write secrets or environment-specific values directly into source code.
3.  MUST NOT store mutable, in-memory application state (e.g., lists of active games) in global variables; such state MUST be managed by explicit singleton services or external stores.
4.  MUST use the built-in `logging` module, configured at application startup, for all application logging.

---

## Amendment Authority

| Field | Value |
|---|---|
| **Tier** | Tier 2 — Platform |
| **Authority** | jeff.helwig+lead@gmail.com |
| **Process** | All changes must be submitted via a Scribe ticket and approved by the authority above. Direct edits are prohibited — files are locked (chmod 444). |
