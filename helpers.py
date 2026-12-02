"""Shared business helpers: users, request IDs and dashboard statistics."""

import secrets
from datetime import datetime

from db import execute_db, query_db

# Ambiguous characters (0/O, 1/I) are left out so request IDs are easy to read.
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
STATUS_STEPS = ["Pending", "Approved", "Collected"]


def ensure_user(name, email):
    """Find a user by email, or create one. Returns the user id."""
    existing = query_db("SELECT id FROM users WHERE email = ?", (email,), one=True)
    if existing:
        execute_db("UPDATE users SET name = ? WHERE id = ?", (name, existing["id"]))
        return existing["id"]
    return execute_db("INSERT INTO users (name, email) VALUES (?, ?)", (name, email))


def generate_request_code():
    """Create a unique, human-friendly pickup request ID."""
    while True:
        suffix = "".join(secrets.choice(CODE_ALPHABET) for _ in range(5))
        code = f"ECO-{datetime.now().year}-{suffix}"
        exists = query_db(
            "SELECT 1 FROM pickup_requests WHERE request_code = ?", (code,), one=True
        )
        if not exists:
            return code


def dashboard_stats():
    """All numbers shown on the home page and the admin dashboard."""
    row = query_db(
        """
        SELECT
            (SELECT COUNT(*) FROM ewaste_registrations) AS total_entries,
            (SELECT COALESCE(SUM(quantity), 0) FROM ewaste_registrations) AS total_devices,
            (SELECT COUNT(*) FROM pickup_requests) AS total_requests,
            (SELECT COUNT(*) FROM pickup_requests WHERE status = 'Pending') AS pending,
            (SELECT COUNT(*) FROM pickup_requests WHERE status = 'Approved') AS approved,
            (SELECT COUNT(*) FROM pickup_requests WHERE status = 'Collected') AS collected,
            (SELECT COALESCE(SUM(r.quantity), 0)
               FROM pickup_requests p
               JOIN ewaste_registrations r ON r.id = p.registration_id
              WHERE p.status = 'Collected') AS collected_devices,
            (SELECT COUNT(*) FROM collection_centres) AS total_centres,
            (SELECT COUNT(*) FROM users) AS total_users
        """,
        one=True,
    )
    return dict(row)


def status_progress(status):
    """Build the three-step indicator for a pickup request status."""
    steps = [{"name": name, "state": "todo"} for name in STATUS_STEPS]
    if status not in STATUS_STEPS:
        return steps, -1, 0
    current_index = STATUS_STEPS.index(status)
    for index, step in enumerate(steps):
        if index < current_index:
            step["state"] = "done"
        elif index == current_index:
            step["state"] = "current"
    progress = int(round((current_index + 1) / len(STATUS_STEPS) * 100))
    return steps, current_index, progress
