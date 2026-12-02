"""Project-wide configuration values for EcoTrack.

Every value can be overridden with an environment variable so the project stays
easy to run locally without editing code.
"""

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# SQLite database file. The app creates it automatically on first start.
DATABASE = os.environ.get("ECOTRACK_DB", os.path.join(BASE_DIR, "ecotrack.db"))

# Used by Flask to sign the session cookie (admin sign-in).
SECRET_KEY = os.environ.get(
    "ECOTRACK_SECRET", "ecotrack-local-development-key-change-me"
)

# Demo passcode for the admin area. This is a classroom demonstration gate,
# not production authentication.
ADMIN_PASSCODE = os.environ.get("ECOTRACK_ADMIN_PASSCODE", "ecotrack-admin")

# Pickup request lifecycle.
STATUSES = ["Pending", "Approved", "Collected"]

# Schema and seed files.
SCHEMA_FILE = os.path.join(BASE_DIR, "db", "schema.sql")
SEED_FILE = os.path.join(BASE_DIR, "db", "seed.sql")
