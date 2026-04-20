# DungeonCrawler Tier 2: Security Rules

### 1. FastAPI & API Endpoints

- All API endpoint handlers MUST define and use Pydantic models for request bodies, query parameters, and path parameters to enforce strict type and structure validation.
- All endpoints that modify player state or retrieve sensitive user data MUST be protected by a FastAPI `Depends` function that enforces successful authentication.
- The `CORSMiddleware` MUST be configured with a specific, approved list of origins for production environments. Wildcard (`"*"`) origins MUST NOT be used.
- The application MUST configure a global exception handler to catch unhandled exceptions. Detailed error information and stack traces MUST NOT be sent to the client.

### 2. Database Interaction (SQLite)

- All database queries MUST use parameterized statements (`?` placeholders) via the `sqlite3` module's execution methods. SQL queries MUST NOT be constructed using string formatting (f-strings, `+`, `%`) with user-provided data.
- Any sequence of database operations that modifies multiple related tables (e.g., granting XP, updating inventory, and consuming an item) MUST be wrapped in a single database transaction (`connection.commit()`, `connection.rollback()`).
- Database write operations originating from a player action MUST be preceded by a server-side validation check of the new state against game rules (e.g., verifying a character has enough gold before an item purchase).
- The SQLite database file (`.db`) MUST have its file permissions configured to be readable and writable only by the application's user account.

### 3. WebSocket Real-Time Combat

- Every WebSocket connection MUST be authenticated on its initial handshake. The connection context MUST securely store the authenticated player ID for all subsequent operations.
- All incoming WebSocket messages MUST be validated against a predefined Pydantic model before being processed by game logic. Unrecognized or malformed messages MUST be dropped.
- All combat calculations (damage, status effects, hit chance) MUST be performed exclusively on the server. The client MUST NOT send calculated outcomes; it must only send player intents (e.g., `"action": "attack", "target": "monster_id_123"`).
- The server MUST enforce rate limiting on incoming WebSocket messages on a per-player basis. A player MUST NOT be able to submit actions faster than the game's defined turn or action cooldown logic allows.

### 4. Game Logic & State Integrity

- The server MUST be the sole authority on game state (character stats, inventory, position). Client-side state MUST be treated as an untrusted, temporary copy for rendering purposes only.
- Every player action (moving, using an item, leveling up a skill) MUST be validated against the current server-side game state before execution. The check MUST verify all prerequisites, such as level, resources, and cooldowns.
- Loot generation and reward calculations (XP, gold) MUST be performed entirely on the server immediately following the completion of an event (e.g., a monster's defeat). The client MUST NOT have any input into this process.
- Player state transitions (e.g., from `exploring` to `in_combat`) MUST be managed by a server-side state machine. A player MUST NOT be able to force an invalid state transition through a client request.

---

## Amendment Authority

| Field | Value |
|---|---|
| **Tier** | Tier 2 — Security |
| **Authority** | jeff.helwig+lead@gmail.com |
| **Process** | All changes must be submitted via a Scribe ticket and approved by the authority above. Direct edits are prohibited — files are locked (chmod 444). |
