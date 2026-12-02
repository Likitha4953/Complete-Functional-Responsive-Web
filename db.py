"""Small SQLite helpers shared by every route.

Kept deliberately simple: one connection per request, opened lazily and closed
by Flask's teardown hook.
"""

import sqlite3
from pathlib import Path

from flask import current_app, g

from config import SCHEMA_FILE, SEED_FILE


def get_db():
    """Return the SQLite connection for the current request (open it once)."""
    if "db" not in g:
        db_path = Path(current_app.config["DATABASE"])
        db_path.parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(str(db_path))
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query_db(sql, params=(), one=False):
    """Run a SELECT and return rows (sqlite3.Row objects)."""
    cursor = get_db().execute(sql, params)
    rows = cursor.fetchall()
    cursor.close()
    if one:
        return rows[0] if rows else None
    return rows


def execute_db(sql, params=()):
    """Run an INSERT/UPDATE/DELETE, commit, and return the last row id."""
    db = get_db()
    cursor = db.execute(sql, params)
    db.commit()
    last_id = cursor.lastrowid
    cursor.close()
    return last_id


def init_db(app):
    """Create tables and load demo data. Safe to call on every start."""
    with app.app_context():
        db = get_db()
        with open(SCHEMA_FILE, encoding="utf-8") as schema:
            db.executescript(schema.read())
        centre_count = db.execute(
            "SELECT COUNT(*) AS total FROM collection_centres"
        ).fetchone()["total"]
        if centre_count == 0:
            with open(SEED_FILE, encoding="utf-8") as seed:
                db.executescript(seed.read())
        db.commit()
