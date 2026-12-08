"""Seed data: deterministic counts carried over from v2."""

from __future__ import annotations

from hhihc_staff.database import get_db_connection


def test_seed_counts(app):
    with app.app_context():
        conn = get_db_connection()
        try:
            assert conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 12
            assert conn.execute("SELECT COUNT(*) FROM attendance").fetchone()[0] == 60
            assert conn.execute("SELECT COUNT(*) FROM mileage_log").fetchone()[0] == 6
            # Seeding again is a no-op.
            from hhihc_staff.database import seed_demo_data

            assert seed_demo_data(app.config["HHIHC_DB_PATH"]) == 0
            assert conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 12
        finally:
            conn.close()


def test_demo_users_are_fictional(app):
    with app.app_context():
        conn = get_db_connection()
        try:
            emails = [row[0] for row in conn.execute("SELECT email FROM users")]
        finally:
            conn.close()
    assert all(email.endswith("@example.org") for email in emails)
