"""Fictional training courses and completion records for the demo.

Dates are relative to local today so the demo always looks current.
No real staff, credential, or client data is stored here.
"""

from __future__ import annotations

from datetime import date, timedelta

COURSES = [
    ("Orientation: mission and person-centered practice", "All staff", 14),
    ("Safety in the home and community", "Direct Support", 30),
    ("Documentation basics (non-clinical demo)", "Direct Support", 21),
    ("Positive behavior support overview", "Behavior Technician", 45),
    ("Supervisor coaching and schedule handoffs", "Supervisor", 60),
    ("Mileage, timekeeping, and privacy reminders", "All staff", 10),
]

_STAFF = [
    "Taylor Reed",
    "Jordan Ellis",
    "Marcus Lee",
    "Priya Nair",
    "Sam Whitaker",
    "Elena Brooks",
    "Noah Carter",
    "Grace Liu",
]


def training_overview(today: date | None = None) -> tuple[list[dict], list[dict]]:
    today = today or date.today()
    courses = [
        {"title": title, "audience": audience, "due": today + timedelta(days=days)}
        for title, audience, days in COURSES
    ]
    records = []
    for i, name in enumerate(_STAFF):
        title, _audience, _days = COURSES[i % len(COURSES)]
        due = today + timedelta(days=(i * 7) % 50 - 10)
        records.append(
            {
                "staff": name,
                "course": title,
                "due": due,
                "status": "Complete"
                if i % 3 == 0
                else ("Due soon" if due <= today + timedelta(days=14) else "Assigned"),
            }
        )
    return courses, records
