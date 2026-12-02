-- EcoTrack database schema (SQLite)
-- Run automatically by db.init_db() on first start.

PRAGMA foreign_keys = ON;

-- 1. Users -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE COLLATE NOCASE,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 2. E-waste categories (lookup table) ----------------------------------
CREATE TABLE IF NOT EXISTS categories (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name  TEXT NOT NULL UNIQUE
);

-- 3. Collection centres --------------------------------------------------
CREATE TABLE IF NOT EXISTS collection_centres (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL UNIQUE,
    address         TEXT NOT NULL,
    contact_number  TEXT NOT NULL,
    opening_hours   TEXT NOT NULL,
    is_demo         INTEGER NOT NULL DEFAULT 1,
    created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Many-to-many: which categories a centre accepts.
CREATE TABLE IF NOT EXISTS centre_categories (
    centre_id   INTEGER NOT NULL REFERENCES collection_centres(id) ON DELETE CASCADE,
    category_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
    PRIMARY KEY (centre_id, category_id)
);

-- 4. E-waste registrations ----------------------------------------------
CREATE TABLE IF NOT EXISTS ewaste_registrations (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    category_id     INTEGER NOT NULL REFERENCES categories(id),
    device_name     TEXT NOT NULL,
    quantity        INTEGER NOT NULL CHECK (quantity > 0),
    pickup_location TEXT NOT NULL,
    description     TEXT NOT NULL DEFAULT '',
    created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 5. Pickup requests -----------------------------------------------------
CREATE TABLE IF NOT EXISTS pickup_requests (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    request_code    TEXT NOT NULL UNIQUE,
    registration_id INTEGER NOT NULL REFERENCES ewaste_registrations(id) ON DELETE CASCADE,
    centre_id       INTEGER REFERENCES collection_centres(id) ON DELETE SET NULL,
    user_id         INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    preferred_date  TEXT,
    notes           TEXT NOT NULL DEFAULT '',
    status          TEXT NOT NULL DEFAULT 'Pending'
                    CHECK (status IN ('Pending', 'Approved', 'Collected')),
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_registrations_user
    ON ewaste_registrations (user_id);
CREATE INDEX IF NOT EXISTS idx_requests_status
    ON pickup_requests (status);
CREATE INDEX IF NOT EXISTS idx_requests_user
    ON pickup_requests (user_id);
