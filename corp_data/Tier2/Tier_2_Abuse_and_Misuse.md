# DungeonCrawler Tier 2: Abuse_and_Misuse Rules

## 1. API Endpoint Security (FastAPI)

Rules in this section govern the security and proper use of all HTTP-based API endpoints.

*   MUST use Pydantic models with strict type annotations for all request bodies and query parameters to prevent type confusion and unexpected data structures.
*   MUST NOT process any request without first validating the user's authentication and authorization against the requested resource.
*   MUST implement request rate limiting on all non-idempotent endpoints, especially character creation, login attempts, and actions that consume significant server resources.
*   MUST NOT expose raw internal exceptions, stack traces, or debug information in API responses sent to the client.

## 2. Database Integrity and Performance (SQLite)

These rules address the specific challenges of using the synchronous `sqlite3` library in an asynchronous FastAPI application.

*   MUST NOT execute `sqlite3` library calls directly within an `async def` function body.
*   MUST wrap all synchronous `sqlite3` database operations in `fastapi.concurrency.run_in_threadpool` to prevent blocking the server's main event loop.
*   MUST use parameterized queries (i.e., the `?` placeholder style) for all SQL statements that include user-derived data.
*   MUST NOT construct SQL queries using f-strings, `%`-formatting, or string concatenation with any untrusted input.
*   MUST wrap related, state-changing database operations (e.g., deducting gold and adding an item) within a single `BEGIN`/`COMMIT` transaction to ensure data atomicity.

## 3. Real-time Combat Protocol (WebSocket)

This section governs the real-time communication channel used for combat to ensure stability and fairness.

*   MUST validate the structure of every incoming WebSocket message against a predefined Pydantic model before any game logic is processed.
*   MUST enforce a maximum message size for all incoming WebSocket messages to prevent buffer overflow and resource exhaustion attacks.
*   MUST implement a server-side rate limit on the number of messages a single client can send per second.
*   MUST automatically terminate WebSocket connections that remain idle (i.e., send no valid messages) for a defined timeout period.
*   MUST NOT send sensitive player data (e.g., email addresses, inventory details of other players) over the WebSocket broadcast channel.

## 4. Authoritative Game State Management

These rules ensure that the server is the sole source of truth for all game logic, preventing client-side cheating and exploits.

*   MUST validate every player action (e.g., casting a spell, moving to a tile) on the server against the current authoritative game state before execution.
*   MUST NOT trust any client-side declaration of a game event's outcome, including damage dealt, experience gained, or status effects applied.
*   MUST generate all random outcomes, such as loot drops, monster spawns, and attack rolls, exclusively on the server using a server-seeded random number generator.
*   MUST strictly enforce turn order on the server, rejecting any action received from a player whose turn is not currently active.

---

## Amendment Authority

| Field | Value |
|---|---|
| **Tier** | Tier 2 — Abuse_and_Misuse |
| **Authority** | jeff.helwig+lead@gmail.com |
| **Process** | All changes must be submitted via a Scribe ticket and approved by the authority above. Direct edits are prohibited — files are locked (chmod 444). |
