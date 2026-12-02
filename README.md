# EcoTrack – Smart E-Waste Disposal and Collection Management System

EcoTrack is a small full-stack web application that helps people dispose of
unused electronics responsibly. Users register their e-waste, browse a directory
of collection centres, request a pickup and track the request until it is
collected. An administrator reviews entries and moves requests through the
collection workflow.

Built as a college environmental studies project with a beginner-friendly
Flask + SQLite stack.

> **Demo data notice:** all collection centres in the seed data are fictional
> sample records created for demonstration. They are **not verified locations**
> and are **not officially authorised** facilities. For real disposal, contact
> your local municipal authority.

---

## 1. Features

| Page | What it does |
| --- | --- |
| **Home** (`/`) | Logo, navigation, welcome section, feature overview, live statistics (registered entries, devices, pickup requests, collected devices) and calls to action. |
| **Register E-Waste** (`/register`) | Validated form: user name, email, device name, category, quantity, pickup location and description. Saves the user and the item in SQLite. |
| **Collection Centres** (`/centres`) | Directory of sample centres with name, address, contact number, opening hours and accepted categories. Search by text and filter by category. |
| **Request Pickup** (`/request-pickup`) | Choose a registered entry, optionally a preferred centre and date. Generates a unique request ID such as `ECO-2026-8K3FA` and saves it with status **Pending**. |
| **Track Request** (`/track`) | Look up a request ID and see the device details, the chosen centre and a Pending → Approved → Collected progress indicator. |
| **Admin** (`/admin`) | Separate area behind a passcode. Shows summary cards, every registration and every pickup request, with status filters and status updates. |

Other behaviour:

* Server-side validation with friendly, field-level error messages.
* Flash messages for success, errors and information.
* Custom 404 and 500 pages.
* Responsive layout: desktop, tablet and mobile navigation.
* No paid APIs, no API keys, no external services, no fake live maps.

---

## 2. Technology stack

* **Frontend:** HTML5, CSS3 (custom, no framework), vanilla JavaScript
* **Backend:** Python 3.10+ with Flask 3
* **Database:** SQLite (built into Python, no server needed)
* **Templating:** Jinja2 (ships with Flask)

---

## 3. Project structure

```
EcoTrack/
├── app.py                 # Flask app, all routes and error handlers
├── db.py                  # SQLite connection, queries, database init
├── validation.py          # Server-side form validation
├── helpers.py             # Users, request IDs, statistics, status steps
├── config.py              # Database path, secret key, admin passcode, statuses
├── requirements.txt       # Python dependencies (Flask + gunicorn)
├── render.yaml            # Free Render deployment blueprint
├── .gitignore             # Keeps .venv, caches and the DB out of git
├── README.md
├── ecotrack.db            # Created automatically on first run
├── db/
│   ├── schema.sql         # Table definitions, foreign keys, checks
│   └── seed.sql           # Sample categories and demo collection centres
├── templates/
│   ├── base.html          # Shared layout: header, nav, flash, footer
│   ├── index.html         # Home dashboard
│   ├── register.html      # Register e-waste form
│   ├── centres.html       # Collection centre directory
│   ├── pickup.html        # Pickup request form
│   ├── track.html         # Request tracking and status indicator
│   ├── admin_login.html   # Admin passcode gate
│   ├── admin.html         # Admin dashboard
│   ├── 404.html
│   └── 500.html
└── static/
    ├── css/style.css      # Complete stylesheet
    ├── js/main.js         # Navigation, flash messages, form validation
    └── img/
        ├── hero.jpg       # Hero illustration
        └── favicon.svg
```

---

## 4. Installation and run instructions

### Prerequisites

* Python 3.10 or newer
* `pip`
* A modern browser

### Steps (macOS / Linux)

```bash
# 1. Open a terminal in the project folder
cd EcoTrack

# 2. Create and activate a virtual environment (recommended)
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the application
python app.py
```

### Steps (Windows PowerShell)

```powershell
cd EcoTrack
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

### Open the app

Visit **http://127.0.0.1:3000**

The database file `ecotrack.db` is created automatically on first start, filled
with categories and five demonstration collection centres. No manual SQL step is
required.

### Alternative run command

```bash
flask --app app run --port 3000
```

### Reset the database

Stop the server, delete `ecotrack.db`, and start again. The tables and sample
centres are recreated, and all test registrations and requests are cleared.

### Admin access

1. Open **http://127.0.0.1:3000/admin**
2. Enter the demo passcode: **`ecotrack-admin`**

The passcode is a classroom demonstration gate, not real authentication. Change
it without editing code by setting an environment variable before starting:

```bash
# macOS / Linux
export ECOTRACK_ADMIN_PASSCODE="my-new-passcode"
python app.py

# Windows PowerShell
$env:ECOTRACK_ADMIN_PASSCODE = "my-new-passcode"
python app.py
```

Other optional environment variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `ECOTRACK_DB` | `./ecotrack.db` | SQLite database file path |
| `ECOTRACK_SECRET` | development key | Session signing key for the admin area |
| `ECOTRACK_ADMIN_PASSCODE` | `ecotrack-admin` | Admin passcode |

---

## 5. Database design

Created automatically from `db/schema.sql`. `PRAGMA foreign_keys = ON` is set on
every connection, so the relationships are enforced by SQLite.

### Tables

| Table | Purpose | Key columns |
| --- | --- | --- |
| `users` | One row per unique email address | `id` PK, `email` UNIQUE, `name` |
| `categories` | The six e-waste categories | `id` PK, `name` UNIQUE |
| `collection_centres` | Sample drop-off centres | `id` PK, `name`, `address`, `contact_number`, `opening_hours`, `is_demo` |
| `centre_categories` | Which centre accepts which category (many-to-many) | `centre_id` FK → `collection_centres`, `category_id` FK → `categories`, composite PK |
| `ewaste_registrations` | Each registered device or batch | `id` PK, `user_id` FK → `users`, `category_id` FK → `categories`, `device_name`, `quantity` (CHECK 1-100 via > 0), `pickup_location`, `description` |
| `pickup_requests` | Each pickup request | `id` PK, `request_code` UNIQUE, `registration_id` FK → `ewaste_registrations`, `centre_id` FK → `collection_centres`, `user_id` FK → `users`, `preferred_date`, `notes`, `status` CHECK (`Pending`, `Approved`, `Collected`) |

### Relationships

```
users 1 ──────< ewaste_registrations >────── 1 categories
  │                     │
  │                     │ 1
  │                     ▼
  │              pickup_requests >────── 1 collection_centres
  │                     │                     │
  └─────────────────────┘                     │
                     collection_centres >──< categories
                        (centre_categories)
```

* A user can register many items.
* A registration can have many pickup requests over time.
* A centre accepts many categories, and a category is accepted by many centres.
* `ON DELETE CASCADE` removes dependent rows; `ON DELETE SET NULL` clears a
  centre reference instead of deleting the request.

---

## 6. System architecture

EcoTrack uses a classic three-layer structure. The browser never talks to SQLite
directly: every action is a normal HTML form submission handled by a Flask route.

```
                ┌──────────────────────────────────────────────┐
                │                  BROWSER                     │
                │  base.html layout, CSS, main.js validation    │
                └───────────────┬──────────────────────────────┘
                                │ HTTP GET / POST (form data)
                                ▼
                ┌──────────────────────────────────────────────┐
                │              FLASK (app.py)                  │
                │  routes, redirects, flash messages,          │
                │  template filters, admin session gate        │
                └───────┬───────────────────────────┬──────────┘
                        │                           │
                        ▼                           ▼
          ┌──────────────────────────┐   ┌──────────────────────────┐
          │     validation.py        │   │       helpers.py         │
          │ field checks, friendly   │   │ users, request IDs,      │
          │ error messages           │   │ statistics, status steps │
          └────────────┬─────────────┘   └────────────┬─────────────┘
                       │                              │
                       └──────────────┬───────────────┘
                                      ▼
                        ┌────────────────────────────┐
                        │          db.py             │
                        │ connection, query, init    │
                        └─────────────┬──────────────┘
                                      ▼
                        ┌────────────────────────────┐
                        │   SQLite  ecotrack.db      │
                        │ schema.sql + seed.sql      │
                        └────────────────────────────┘

Rendering: Flask → Jinja2 templates → HTML response → browser
```

### Request lifecycle example

1. The user submits the registration form (`POST /register`).
2. `validate_registration()` checks every field; if something is wrong the form
   is re-rendered with error messages and the previous values.
3. `helpers.ensure_user()` finds or creates the user by email.
4. The entry is inserted into `ewaste_registrations`.
5. A flash message is stored in the session and the user is redirected to
   `/request-pickup?registration=<id>` (POST → redirect → GET).
6. The pickup form inserts a row into `pickup_requests` with a generated
   `ECO-YYYY-XXXXX` code and status `Pending`.
7. The user is redirected to `/track?code=<code>&new=1`, which reads the row and
   renders the status indicator.
8. The administrator updates the status; tracking and statistics read the new
   value from SQLite.

---

## 7. Flowchart: Input → Processing → Output

```
INPUT                            PROCESSING                                  OUTPUT
─────────────────────────────    ─────────────────────────────────────────   ────────────────────────────
User name, email, device,   ──▶  Validate fields, trim and length-check,  ──▶  Error messages on the
category, qty, location,         check category/quantity ranges                same form + values kept
description                                                                   ──OR──
                                                                              Entry saved, "Entry #N
                                                                              saved" message
Search text / category      ──▶  SQL WHERE + EXISTS filter on             ──▶  Filtered centre cards
filter                           centre_categories                             or empty state
Entry selection, centre,    ──▶  Validate IDs and date, generate unique   ──▶  Request ID + confirmation
date, notes                      request code, insert Pending request          page with status steps
Request ID                  ──▶  Uppercase, SELECT join on registration,  ──▶  Request details + Pending /
                                 category, user and centre                     Approved / Collected badge
Passcode                    ──▶  Constant-time compare, session flag      ──▶  Admin dashboard or error
Status choice (admin)       ──▶  Validate against allowed statuses,      ──▶  Updated badge + flash
                                 UPDATE with new timestamp                     message
```

---

## 8. Sample data for testing

Sample centres are inserted from `db/seed.sql` (all labelled demo data):

| Centre | Address | Contact | Accepts |
| --- | --- | --- | --- |
| GreenLoop E-Waste Drop-off (demo) | 14 Industrial Avenue, Sector 5, Pune 411057 | +91 20 4000 1122 | Mobile Phones, Laptops, Chargers, Computers |
| RecycleRight Collection Hub (demo) | 22 Market Road, Near City Bus Depot, Nagpur 440012 | +91 712 244 8890 | Batteries, Chargers, Other Electronics |
| EcoSankalp Recycling Point (demo) | Plot 7, MIDC Phase II, Nashik 422010 | +91 253 611 4455 | Laptops, Computers, Mobile Phones, Other Electronics |
| SafeCell Battery Drop (demo) | 5 Chemist Lane, Andheri East, Mumbai 400069 | +91 22 4890 7733 | Batteries, Other Electronics |
| Campus Green Bin – CSE Block (demo) | Block C, College Campus, Ring Road, Bengaluru 560045 | +91 80 4567 2299 | Mobile Phones, Laptops, Chargers |

### Suggested walkthrough for a demonstration

1. **Home:** point out the statistics and the feature cards.
2. **Register E-Waste:** submit this sample entry.

   | Field | Value |
   | --- | --- |
   | Name | Aarav Sharma |
   | Email | aarav@example.com |
   | Device | Redmi Note 9 |
   | Category | Mobile Phones |
   | Quantity | 2 |
   | Pickup location | Flat 3B, Green Residency, Pune 411057 |
   | Description | Screen cracked, charger missing |

3. Show validation by submitting an invalid email or a quantity of `0`.
4. **Collection Centres:** search `Pune`, then filter by `Batteries`.
5. **Request Pickup:** the new entry is preselected; choose *GreenLoop* and a
   future date, then submit. Note the generated request ID.
6. **Track Request:** paste the ID and show the Pending state.
7. **Admin:** sign in with `ecotrack-admin`, change the request to **Approved**,
   then **Collected**, and refresh tracking to show the progress changing.

---

## 9. Environmental benefits

* **Reduces improper disposal:** devices are recorded and routed to a centre
  instead of the household bin.
* **Encourages responsible recycling:** the directory makes drop-off options
  visible and searchable.
* **Prevents soil and water contamination:** batteries and circuit boards are
  kept out of landfill where heavy metals can leak.
* **Promotes recovery and reuse:** collected devices can be dismantled for
  copper, aluminium, glass and plastics.
* **Creates awareness:** the home page explains why e-waste needs separate
  handling and what to do before handover.

---

## 10. Troubleshooting

| Problem | Fix |
| --- | --- |
| `ModuleNotFoundError: No module named 'flask'` | Activate the virtual environment, then run `pip install -r requirements.txt`. |
| Port 3000 already in use | Run `flask --app app run --port 5000` and open `http://127.0.0.1:5000`. |
| Admin passcode rejected | Use `ecotrack-admin`, or the value of `ECOTRACK_ADMIN_PASSCODE` if you set one. |
| Database looks inconsistent after experimenting | Stop the server, delete `ecotrack.db`, start again. |
| Changes to CSS or templates do not appear | Hard-refresh the browser (Ctrl/Cmd + Shift + R). |
```

**Limitations of this project:** there is no real user login, no live courier
tracking, no maps and no email notifications. Statuses are updated manually by
the administrator, and collection centres are demonstration records.

---

## 11. Deploying to the internet

A public URL needs a host that can run Python. Hosts that serve only static
files or JavaScript cannot run Flask, so the app must go to a Python host.

### Render (free tier, deploy from GitHub)

`render.yaml` in the project root is a Render Blueprint. It installs
`requirements.txt` and starts the app with gunicorn.

1. Push this folder to a GitHub repository (private is fine). `.gitignore`
   keeps `.venv/`, `__pycache__/` and `ecotrack.db` out of it.
2. Create a Render account and choose **New → Blueprint**, then pick the
   repository.
3. Render reads `render.yaml` and creates a Python web service. It asks for
   `ECOTRACK_ADMIN_PASSCODE`; keep `ecotrack-admin` or set your own, and
   Render generates `ECOTRACK_SECRET` automatically.
4. When the deploy finishes, open `https://<service-name>.onrender.com`.

The start command is:

```bash
gunicorn app:app --workers 1 --threads 4 --timeout 60 --bind 0.0.0.0:$PORT
```

`init_db()` runs once when the app is imported, so the schema and the demo
centres are created on the host automatically. There is no manual SQL step.

**Important:** the free instance type has an ephemeral disk. After a deploy,
restart, or the free instance sleeping and waking again, `ecotrack.db` is
recreated: test registrations and pickup requests are cleared and the five demo
centres return. That is fine for a demonstration. For a permanent dataset,
upgrade the instance to a paid plan, attach a disk mounted at `/var/ecotrack`,
and set `ECOTRACK_DB=/var/ecotrack/ecotrack.db` in the service environment.

### Check the production server locally

```bash
.venv/bin/gunicorn app:app --workers 1 --threads 4 --bind 127.0.0.1:8010
```

Open `http://127.0.0.1:8010`. The app behaves exactly as with `python app.py`.

### Other Python hosts

The build step is `pip install -r requirements.txt` and the start command is
the gunicorn line above. Set `ECOTRACK_ADMIN_PASSCODE` and `ECOTRACK_SECRET`,
and keep the filesystem writable so the SQLite file survives restarts.
