# High Hopes Staff — concept demo (`hhihc-staff`)

> **Unofficial concept demo.** This is not a High Hopes In-Home Care
> system, is not affiliated with or endorsed by the organization, and
> contains **fictional staff and data only** — no client names,
> addresses, health, referral, or waiver-authorization information.
> Pages are `noindex`. Attendance here is **not EVV**.

A staff back-of-house concept for a Virginia developmental-disabilities
in-home agency, adapted from
[workspace-monitor](https://github.com/enonymous1/workspace-monitor)
v3.7.19 and themed in High Hopes teal/blue ("Changing Lives Together").
Flask + Jinja2 + AdminLTE 4 + SQLite, Light/Dark/Auto theme control
(icon dropdown, Auto default, stored mode follows the OS live).

**Live demo (once Pages is enabled):**
https://enonymous1.github.io/hhihc-staff/ — a static freeze rendered
per role (Admin / Supervisor / Direct Support) from the fictional seed.
Navigation, filters, and some confirms are simulated in the browser
with a demo note; reload restores the seed. Forms do not submit.

## Modules

| Module | What it shows |
|---|---|
| Dashboard | Counts: staff visible, attendance records, pending mileage |
| Attendance | Clock-in/out with generic town/office locations and map pins — explicitly not EVV |
| Schedule | Week/Month/List, `.ics` export, print; generic shift labels in towns only |
| Mileage | Log, bulk upload, CSV export, pending/verified status |
| Directory | Fictional staff contacts (`example.org`, 555 numbers) |
| Users | Admin-only account management, roles, colors, suspend/reactivate |
| HR & hiring | Roster (pay-cycle hours Admin-only), job postings pipeline |
| Training | Sample courses and completion records with due dates (Admin/Supervisor) |

Dropped from workspace-monitor: Collateral, Voice log, and the
standalone distance calculator. Classroom became Training.

Roles: **Admin** (Program Director), **Supervisor**, **Direct Support**
(DSPs / behavior technicians). Direct Support users see only their own
attendance, schedule, and mileage. Admins get a View-as role toggle.

## Demo logins (fictional)

All seeded users share password `Demo1234!`
(override with `HHIHC_STAFF_DEMO_PASSWORD` before seeding):

- Admin: `admin@example.org`
- Supervisor: `jane.doe@example.org`
- Direct Support: `user@example.org`

Seed shape: 12 fictional staff (Program Director, Supervisors,
Scheduler/HR Coordinator, DSPs, Behavior Technicians), 60 attendance
rows, generic shifts around Stafford / Fredericksburg / Spotsylvania /
Culpeper, 6 mileage entries, 3 job postings, training records. Dates
are relative to local today, so the demo always looks current.

## Run locally

```bash
pip install -e ".[test]"
python scripts/seed_demo.py
python run_app.py
```

Serves on http://127.0.0.1:5001/ by default; if that port is taken it
probes upward to the next free port and logs the actual URL (it never
kills the port holder). Override with `HHIHC_STAFF_PORT`. Set
`HHIHC_STAFF_SECRET_KEY` for stable logins. This is the Flask
development server.

Freeze the static demo:

```bash
python scripts/freeze.py --out freeze-site
python -m http.server --directory freeze-site 8000
```

## Tests

```bash
ruff check --no-cache hhihc_staff tests scripts run_app.py
python -m pytest -q
```

## If this were real (production path — documented only)

- Separate origin `staff.hhihc.org`, never the public site's app/origin;
  `noindex`, cookies scoped to the subdomain.
- Google Workspace SSO restricted to the org domain + MFA, mapped to
  the Admin/Supervisor/Direct Support roles — no separate password
  database.
- **Phase 0 systems discovery first:** what scheduling, timekeeping,
  EVV, and client-documentation systems are already mandated by
  DBHDS/DMAS? Default is to integrate with those, not replace them.
- Non-PHI operations pilot only. Client records, visit notes, and
  waiver data need a separate compliance-led decision (HIPAA-grade
  hosting, audit logs, retention) before any such feature is built.
- Close production gaps: real secret management, HTTPS behind a
  reverse proxy with a WSGI server, backups with restore tests, audit
  log, login rate-limiting, geolocation consent/retention policy.

See `docs/workflows.md` for CI/Pages workflows and actions used.
MIT licensed; vendored AdminLTE/Bootstrap assets keep their notices in
`hhihc_staff/static/vendor/THIRD_PARTY_NOTICES.md`.
