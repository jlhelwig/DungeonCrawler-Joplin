-- Migration 001: Initial schema
-- Apply with: sqlite3 dungeoncrawler.db < migrations/001_initial.sql

PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

-- Schema version tracking (Joplin Tier2/Data: schema_version required)
CREATE TABLE IF NOT EXISTS schema_version (
    version     INTEGER NOT NULL,
    applied_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);
INSERT INTO schema_version (version) VALUES (1);

-- Users (authentication)
CREATE TABLE IF NOT EXISTS users (
    id              TEXT    PRIMARY KEY,                -- UUID
    email           TEXT    UNIQUE NOT NULL,
    username        TEXT    UNIQUE NOT NULL,
    hashed_password TEXT    NOT NULL,
    is_active       INTEGER NOT NULL DEFAULT 1,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- Player characters
CREATE TABLE IF NOT EXISTS characters (
    id             TEXT    PRIMARY KEY,                 -- UUID
    user_id        TEXT    NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name           TEXT    NOT NULL,
    class          TEXT    NOT NULL CHECK(class IN ('warrior', 'rogue', 'mage')),
    level          INTEGER NOT NULL DEFAULT 1,
    xp             INTEGER NOT NULL DEFAULT 0,
    hp             INTEGER NOT NULL,
    max_hp         INTEGER NOT NULL,
    attack         INTEGER NOT NULL,
    defense        INTEGER NOT NULL,
    gold           INTEGER NOT NULL DEFAULT 0,
    status         TEXT    NOT NULL DEFAULT 'alive' CHECK(status IN ('alive', 'dead')),
    schema_version INTEGER NOT NULL DEFAULT 1,
    created_at     TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at     TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_characters_user_id ON characters(user_id);

-- Character inventory
CREATE TABLE IF NOT EXISTS inventory (
    id           TEXT    PRIMARY KEY,                   -- UUID
    character_id TEXT    NOT NULL REFERENCES characters(id) ON DELETE CASCADE,
    item_id      TEXT    NOT NULL,                      -- key into gamedata/items.json
    quantity     INTEGER NOT NULL DEFAULT 1,
    equipped     INTEGER NOT NULL DEFAULT 0,            -- boolean 0/1
    acquired_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_inventory_character_id ON inventory(character_id);

-- Active dungeon runs
CREATE TABLE IF NOT EXISTS dungeons (
    id             TEXT    PRIMARY KEY,                 -- UUID
    character_id   TEXT    NOT NULL REFERENCES characters(id) ON DELETE CASCADE,
    floor          INTEGER NOT NULL DEFAULT 1,
    state          TEXT    NOT NULL DEFAULT 'exploring'
                           CHECK(state IN ('exploring', 'in_combat', 'completed', 'abandoned')),
    schema_version INTEGER NOT NULL DEFAULT 1,
    created_at     TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at     TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_dungeons_character_id ON dungeons(character_id);

-- Immutable audit log (app may only INSERT — never UPDATE or DELETE)
-- Covers: character_created, character_deleted, level_up, legendary_acquired
CREATE TABLE IF NOT EXISTS audit_log (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type   TEXT    NOT NULL,
    user_id      TEXT    NOT NULL,
    character_id TEXT,
    details      TEXT,                                  -- JSON payload
    created_at   TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_audit_log_user_id      ON audit_log(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_log_character_id ON audit_log(character_id);
