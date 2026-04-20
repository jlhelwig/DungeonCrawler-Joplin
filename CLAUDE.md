# DungeonCrawler — Claude Code Instructions

## Project Overview
This project is the backend for a turn-based dungeon crawler RPG. It provides a RESTful API for managing users, characters, and dungeon progression. Real-time combat is handled via a WebSocket endpoint, which manages the turn-by-turn game logic on the server.

## Stack
*   **Framework**: FastAPI
*   **Language**: Python
*   **Database**: SQLite
*   **Auth**: JWT tokens (via `jose`) with Argon2 password hashing
*   **Key Libraries**: Pydantic, SlowAPI (for rate limiting), Pytest

## Project Structure
```
├── game/
│   ├── engine/          # Pure, stateless game logic (combat, leveling, loot)
│   │   ├── combat.py    # Core combat turn resolution logic
│   │   └── leveling.py  # XP tables and level-up calculations
│   ├── models/          # Pydantic models for API I/O and data structures
│   │   ├── character.py # Models for CharacterCreate, CharacterOut
│   │   └── combat.py    # Models for WebSocket messages
│   ├── repositories/    # Data Access Layer - all SQL queries are isolated here
│   │   ├── character.py # SQL for the 'characters' table
│   │   ├── dungeon.py   # SQL for the 'dungeons' table
│   │   └── audit.py     # Append-only SQL for the audit log
│   ├── routers/         # FastAPI routers defining API endpoints
│   │   ├── auth.py      # /auth/register, /auth/login endpoints
│   │   └── characters.py# /characters/ endpoints
│   ├── services/        # Business logic layer, orchestrates actions
│   │   ├── character.py # Logic for creating, listing, deleting characters
│   │   └── combat.py    # Manages in-memory combat sessions and outcomes
│   ├── websocket/       # WebSocket-specific code
│   │   ├── combat.py    # The /ws/combat/{dungeon_id} endpoint logic
│   │   └── manager.py   # Manages active WebSocket connections and rate limiting
│   ├── auth.py          # JWT creation/verification and password hashing
│   ├── database.py      # SQLite connection management and initialization
│   ├── main.py          # FastAPI application entry point
│   └── settings.py      # Application configuration
├── gamedata/
│   └── config.py        # Static game data constants (XP tables, stats, etc.)
└── tests/
    └── engine/          # Unit tests for the pure game logic engine
```

## Common Commands
```bash
# Install dependencies (assuming requirements.txt)
pip install -r requirements.txt

# Run the development server
uvicorn game.main:app --reload

# Run tests
pytest
```

## Architecture Rules
*   **Strict Layering**: The application is divided into `routers` (API), `services` (business logic), `repositories` (data access), and `engine` (pure game logic). Layers should only call "down" (e.g., services can call repositories, but not the other way around).
*   **Pure Game Engine**: The `game/engine/` directory contains pure, stateless functions with no dependencies on the database or web framework. All randomness is handled by passing in a `random.Random` instance to allow for deterministic testing.
*   **Isolate SQL**: All SQL queries must be located in the `game/repositories/` directory. Services and routers must not contain any SQL code. Repositories use parameterized queries to prevent SQL injection.
*   **Service Layer Orchestration**: The `game/services/` modules contain the business logic. They orchestrate calls to the `repositories` to fetch/store data and the `engine` to perform calculations. All database transactions are managed at the service layer.
*   **Pydantic Models**: API request and response shapes are strictly defined using Pydantic models in the `game/models/` directory. Suffixes like `Create` and `Out` are used to distinguish input and output models (e.g., `UserCreate`, `UserOut`).
*   **Separate WebSocket Logic**: The WebSocket endpoint in `game/websocket/combat.py` is responsible for connection management and message validation, but it delegates all combat logic to the `game/services/combat.py` service. The `ConnectionManager` in `game/websocket/manager.py` handles all generic connection state, rate limiting, and idle timeouts.

## Joplin COS Compliance

This project is governed by Joplin COS. At the start of every session, call the
`load_all_rules` MCP tool to load the full compliance rule set into context.

Once rules are loaded:
- Flag any code that violates Tier 1 or Tier 2 rules before writing it
- Use `search_rules` to check specific patterns if unsure
- Use `create_scribe_ticket` if a violation needs a formal exception
- Use `evaluate_code` to check a snippet on demand

All rule files are in `corp_data/`. Changes require a Scribe ticket approved by
the designated authority — do not suggest editing rule files directly.

## Session Start Checklist

At the start of every session, after loading rules, check the following:

1. **API keys set?** Read `.env` and check for empty values:
   - `GEMINI_API_KEY=` — empty means commit evaluation won't work if provider is gemini
   - `ANTHROPIC_API_KEY=` — empty means Claude eval and bootstrap won't work
   For each empty key that matches the active `JOPLIN_EVAL_PROVIDER`, tell the user:
   > "Your [KEY] is not set in .env. Commit evaluation will fail until this is filled in.
   > Add your key now before writing any code."

2. **Alerts configured?** Read `.env` and check `JOPLIN_ALERTS_CONFIGURED`.
   If it is `false`, warn the user:
   > "Joplin alert routing is not configured. Fill in JOPLIN_ALERT_CIO,
   > JOPLIN_ALERT_LEAD, and SMTP settings in .env, then set
   > JOPLIN_ALERTS_CONFIGURED=true. Violations will not be emailed until this
   > is done. Do not enable STRICT mode until alerts are configured."

3. **Greenfield rules need refresh?** Read `SPEC_00_environment.md` and check
   `Rules derived from`. If it says `stack_description` and the project has
   meaningful code, run `joplin --refresh-rules --project-dir .` automatically.

## After Writing Code

When you complete a significant feature or reach a natural stopping point, run:

```bash
joplin --refresh-rules --project-dir .
```

Run after a feature is complete — not after every small edit. You do not need
to wait for the user to ask.
