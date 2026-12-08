"""SQLite storage for the High Hopes staff concept demo.

Schema creation and demo seeding are separate. All seed data is
fictional: example.org emails, 555 phone numbers, generic town-level
locations, and no client names, addresses, or health information.
Seed dates are relative to local today. Never seed demo data in
production. Database path: ``HHIHC_STAFF_DB`` or ``staff.db`` here.
"""

from __future__ import annotations

import os
import sqlite3
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

from hhihc_staff.auth import Role, hash_password

DB_PATH = Path(os.environ.get("HHIHC_STAFF_DB", Path(__file__).resolve().parent / "monitor.db"))
# Note: in tests and in freeze.py, HHIHC_STAFF_DB is set before
# this module is imported, so the path above is the test/freeze DB.

DEMO_USERS = [
    # (email, full name, department, title, role) — all fictional.
    ("admin@example.org", "Maya Thompson", "Program", "Program Director", Role.ADMIN),
    (
        "user@example.org",
        "Taylor Reed",
        "Direct Support",
        "Direct Support Professional",
        Role.STANDARD,
    ),
    ("jane.doe@example.org", "Jordan Ellis", "Program", "Supervisor", Role.SUPERVISOR),
    ("john.smith@example.org", "Marcus Lee", "Program", "Supervisor", Role.SUPERVISOR),
    (
        "priya.n@example.org",
        "Priya Nair",
        "Operations",
        "Scheduler / HR Coordinator",
        Role.STANDARD,
    ),
    (
        "sam.w@example.org",
        "Sam Whitaker",
        "Direct Support",
        "Direct Support Professional",
        Role.STANDARD,
    ),
    ("elena.b@example.org", "Elena Brooks", "Direct Support", "Behavior Technician", Role.STANDARD),
    (
        "noah.c@example.org",
        "Noah Carter",
        "Direct Support",
        "Direct Support Professional",
        Role.STANDARD,
    ),
    ("grace.l@example.org", "Grace Liu", "Direct Support", "Behavior Technician", Role.STANDARD),
    (
        "omar.h@example.org",
        "Omar Haddad",
        "Direct Support",
        "Direct Support Professional",
        Role.STANDARD,
    ),
    ("ruth.k@example.org", "Ruth Kim", "Operations", "Office Coordinator", Role.STANDARD),
    (
        "caleb.m@example.org",
        "Caleb Moore",
        "Direct Support",
        "Direct Support Professional",
        Role.STANDARD,
    ),
]

# Generic town-level demo locations only — never client addresses.
VA_LOCATIONS = [
    ("Stafford office", 38.4232, -77.4080),
    ("Fredericksburg (town)", 38.3032, -77.4605),
    ("Spotsylvania (town)", 38.1968, -77.5878),
    ("Culpeper (town)", 38.4732, -77.9961),
    ("Stafford (town)", 38.4220, -77.4083),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    email TEXT PRIMARY KEY,
    full_name TEXT NOT NULL,
    department TEXT,
    title TEXT,
    last_login_time DATETIME,
    is_suspended BOOLEAN DEFAULT 0,
    role TEXT DEFAULT 'Direct Support',
    password_hash TEXT,
    color TEXT
);
CREATE TABLE IF NOT EXISTS hr_data (
    worker_id TEXT PRIMARY KEY,
    primary_email TEXT NOT NULL,
    clock_in_status BOOLEAN DEFAULT 0,
    current_pay_cycle_hours REAL DEFAULT 0.0,
    FOREIGN KEY (primary_email) REFERENCES users (email)
);
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_email TEXT,
    clock_in_time TEXT,
    clock_out_time TEXT,
    latitude REAL,
    longitude REAL,
    location_name TEXT
);
CREATE TABLE IF NOT EXISTS schedule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_email TEXT,
    event_title TEXT,
    start_time TEXT,
    end_time TEXT,
    event_type TEXT
);
CREATE TABLE IF NOT EXISTS mileage_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_email TEXT,
    date TEXT,
    start_location TEXT,
    end_location TEXT,
    miles REAL,
    purpose TEXT,
    status TEXT DEFAULT 'pending'
);
CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_email TEXT,
    full_name TEXT,
    job_title TEXT,
    email TEXT,
    phone TEXT,
    category TEXT
);
CREATE TABLE IF NOT EXISTS job_postings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    location TEXT,
    pay_range TEXT,
    status TEXT NOT NULL DEFAULT 'draft',
    posting_url TEXT,
    applications_count INTEGER NOT NULL DEFAULT 0,
    created_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_attendance_user
    ON attendance (user_email, clock_in_time DESC);
CREATE INDEX IF NOT EXISTS idx_schedule_user
    ON schedule (user_email, start_time ASC);
CREATE INDEX IF NOT EXISTS idx_mileage_user
    ON mileage_log (user_email, date DESC);
CREATE INDEX IF NOT EXISTS idx_contacts_owner
    ON contacts (owner_email, full_name ASC);
-- Correctness guarantee for clock-in: at most one open shift per
-- user. The application pre-check gives a friendly error; this
-- index is what makes concurrent clock-ins fail closed.
CREATE UNIQUE INDEX IF NOT EXISTS idx_attendance_open_shift
    ON attendance (user_email) WHERE clock_out_time IS NULL;
"""


def get_db_connection(db_path=None) -> sqlite3.Connection:
    # In a request, the app's configured path wins (tests and the
    # freeze script set it via create_app); otherwise fall back
    # to the module-level path computed from the environment.
    if db_path is None:
        try:
            from flask import current_app, has_app_context

            if has_app_context() and "HHIHC_DB_PATH" in current_app.config:
                db_path = current_app.config["HHIHC_DB_PATH"]
        except Exception:
            db_path = None
    conn = sqlite3.connect(db_path or DB_PATH)
    conn.row_factory = sqlite3.Row
    # Foreign keys are declared in the schema but SQLite does not
    # enforce them unless each connection opts in; WAL lets readers
    # proceed while one writer holds the database.
    conn.execute("PRAGMA foreign_keys=ON;")
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def init_db(db_path=None) -> None:
    """Create tables; add ``password_hash`` to a pre-v2 database and
    ``color`` to a pre-v3.5 database in place."""
    conn = get_db_connection(db_path)
    try:
        conn.executescript(SCHEMA)
        columns = {row[1] for row in conn.execute("PRAGMA table_info(users)")}
        if "password_hash" not in columns:
            conn.execute("ALTER TABLE users ADD COLUMN password_hash TEXT")
        if "color" not in columns:
            conn.execute("ALTER TABLE users ADD COLUMN color TEXT")
        conn.commit()
    finally:
        conn.close()


def demo_password() -> str:
    """Demo-seed password. Override with HHIHC_STAFF_DEMO_PASSWORD.

    This is demo-only by design: every demo user shares it, and the
    README says to change it and never seed demo data in production.
    """
    return os.environ.get("HHIHC_STAFF_DEMO_PASSWORD", "Demo1234!")


def seed_demo_data(db_path=None) -> int:
    """Insert the deterministic demo dataset. Returns users inserted.

    A no-op when the users table is non-empty, so re-running the
    seeder (or restarting the API) never duplicates demo rows.
    """
    init_db(db_path)
    conn = get_db_connection(db_path)
    try:
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] > 0:
            return 0
        password_hash = hash_password(demo_password())
        now = datetime.now(timezone.utc)
        users = [
            (
                email,
                name,
                dept,
                title,
                (now - timedelta(hours=1 + i)).isoformat(),
                0,
                role.value,
                password_hash,
            )
            for i, (email, name, dept, title, role) in enumerate(DEMO_USERS)
        ]
        # Named columns: the users table has a ninth, color, which
        # the seed leaves NULL (palette default) — a positional
        # VALUES would break the moment the column list grows.
        conn.executemany(
            "INSERT INTO users"
            " (email, full_name, department, title, last_login_time, is_suspended, role, password_hash)"
            " VALUES (?,?,?,?,?,?,?,?)",
            users,
        )

        conn.executemany(
            "INSERT INTO hr_data VALUES (?,?,?,?)",
            [
                ("WID-ADM01", "admin@example.org", 1, 40.0),
                ("WID-JD01", "jane.doe@example.org", 0, 32.5),
                ("WID-ML01", "john.smith@example.org", 1, 38.0),
            ],
        )

        # Deterministic attendance: user i, day d -> location (i + d) % len.
        # Days are LOCAL dates: the seed's `now` above is UTC, and
        # between 19:00 and midnight EST the UTC date is already
        # tomorrow — seeding attendance off it put "today's" rows
        # on tomorrow, which the day-grouping tests (and the
        # schedule seed, which uses date.today()) do not expect.
        today = date.today()
        attendance = []
        for i, (email, *_rest) in enumerate(DEMO_USERS):
            for d in range(5):
                loc_name, lat, lon = VA_LOCATIONS[(i + d) % len(VA_LOCATIONS)]
                day = today - timedelta(days=d)
                attendance.append(
                    (
                        email,
                        datetime.combine(day, time(9, 0)).strftime("%Y-%m-%d %H:%M:%S"),
                        datetime.combine(day, time(17, 0)).strftime("%Y-%m-%d %H:%M:%S"),
                        lat,
                        lon,
                        loc_name,
                    )
                )
        conn.executemany(
            "INSERT INTO attendance (user_email, clock_in_time, clock_out_time, latitude, longitude, location_name)"
            " VALUES (?,?,?,?,?,?)",
            attendance,
        )

        # Schedule: weekday shifts for the first four users, plus a
        # meeting every third day and a fortnightly weekend on-call.
        # (`today` is the local date defined above, by the
        # attendance seed — the two seeds share it.)
        schedule = []
        for email in [u[0] for u in DEMO_USERS[:4]]:
            for offset in range(-7, 21):
                target = today + timedelta(days=offset)
                if target.weekday() < 5:
                    schedule.append(
                        (
                            email,
                            "In-home support shift — Stafford",
                            f"{target} 09:00:00",
                            f"{target} 17:00:00",
                            "Shift",
                        )
                    )
                    if offset % 3 == 0:
                        schedule.append(
                            (
                                email,
                                "Team meeting",
                                f"{target} 11:00:00",
                                f"{target} 12:00:00",
                                "Meeting",
                            )
                        )
                elif offset % 14 == 0:
                    schedule.append(
                        (
                            email,
                            "Community engagement — Fredericksburg",
                            f"{target} 10:00:00",
                            f"{target} 14:00:00",
                            "Community",
                        )
                    )
        conn.executemany(
            "INSERT INTO schedule (user_email, event_title, start_time, end_time, event_type)"
            " VALUES (?,?,?,?,?)",
            schedule,
        )

        conn.executemany(
            "INSERT INTO mileage_log (user_email, date, start_location, end_location, miles, purpose, status)"
            " VALUES (?,?,?,?,?,?,?)",
            [
                (
                    "admin@example.org",
                    str(today - timedelta(days=2)),
                    "Stafford office",
                    "Fredericksburg (town)",
                    12.4,
                    "Supervisor visit (generic)",
                    "verified",
                ),
                (
                    "user@example.org",
                    str(today - timedelta(days=1)),
                    "Stafford office",
                    "Spotsylvania (town)",
                    14.8,
                    "In-home support shift travel",
                    "pending",
                ),
                (
                    "user@example.org",
                    str(today - timedelta(days=3)),
                    "Spotsylvania (town)",
                    "Fredericksburg (town)",
                    9.6,
                    "Community engagement travel",
                    "verified",
                ),
                (
                    "jane.doe@example.org",
                    str(today - timedelta(days=1)),
                    "Stafford office",
                    "Culpeper (town)",
                    38.2,
                    "Team meeting travel",
                    "verified",
                ),
                (
                    "sam.w@example.org",
                    str(today - timedelta(days=2)),
                    "Fredericksburg (town)",
                    "Stafford (town)",
                    11.9,
                    "In-home support shift travel",
                    "pending",
                ),
                (
                    "elena.b@example.org",
                    str(today - timedelta(days=4)),
                    "Stafford office",
                    "Fredericksburg (town)",
                    12.1,
                    "Training travel",
                    "verified",
                ),
            ],
        )

        contacts = [
            (
                "universal",
                "Staff Support (demo)",
                "Operations",
                "support@example.org",
                "(540) 555-0100",
                "Universal",
            ),
            (
                "universal",
                "HR / Scheduling (demo)",
                "Scheduler / HR Coordinator",
                "hr@example.org",
                "(540) 555-0101",
                "Universal",
            ),
        ]
        for i, (email, name, _dept, title, role) in enumerate(DEMO_USERS):
            contacts.append(
                ("universal", name, title, email, f"(540) 555-01{10 + i:02d}", role.value)
            )
        conn.executemany(
            "INSERT INTO contacts (owner_email, full_name, job_title, email, phone, category)"
            " VALUES (?,?,?,?,?,?)",
            contacts,
        )
        conn.executemany(
            "INSERT INTO job_postings (title, description, location, pay_range, status, posting_url, applications_count, created_at)"
            " VALUES (?,?,?,?,?,?,?,?)",
            [
                (
                    "Direct Support Professional",
                    "Fictional demo posting: in-home and community support in the Stafford/Fredericksburg area.",
                    "Stafford, VA",
                    "$18-$22/hr",
                    "open",
                    "",
                    6,
                    str(today - timedelta(days=6)),
                ),
                (
                    "Behavior Technician",
                    "Fictional demo posting: support skill-building goals under supervisor direction.",
                    "Fredericksburg, VA",
                    "$20-$25/hr",
                    "open",
                    "",
                    3,
                    str(today - timedelta(days=3)),
                ),
                (
                    "Scheduler / HR Coordinator",
                    "Fictional demo posting: schedules, onboarding paperwork, training tracking.",
                    "Stafford, VA",
                    "$22-$26/hr",
                    "draft",
                    "",
                    0,
                    str(today - timedelta(days=1)),
                ),
            ],
        )
        conn.commit()
        return len(users)
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print(f"Database initialized successfully at {DB_PATH}.")
