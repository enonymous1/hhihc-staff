"""High Hopes In-Home Care staff concept (unofficial demo).

Flask + Jinja2/AdminLTE, SQLite, adapted from workspace-monitor
v3.7.19. Fictional seed data only; no client information.
Run with ``python run_app.py``; seed with ``python scripts/seed_demo.py``
(auto-seed is opt-in via ``HHIHC_STAFF_AUTO_SEED=1``).
"""

from __future__ import annotations

import logging
import secrets
from datetime import timedelta

from flask import Flask, session

from hhihc_staff.config import Settings
from hhihc_staff.rate_limit import LoginRateLimiter

__version__ = "0.1.0"

logger = logging.getLogger(__name__)


def create_app(settings: Settings | None = None) -> Flask:
    """Build the Flask app. ``settings`` overrides the environment
    (tests pass a throwaway database and a fixed secret here)."""
    settings = settings or Settings.from_env()
    secret_key = settings.secret_key
    if not secret_key:
        logger.warning(
            "HHIHC_STAFF_SECRET_KEY is not set; using an ephemeral "
            "per-process secret. Set the variable for stable logins."
        )
        secret_key = secrets.token_hex(32)

    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.update(
        SECRET_KEY=secret_key,
        HHIHC_DB_PATH=settings.db_path,
        HHIHC_TIMEOUT=settings.api_timeout_seconds,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
    )
    app.extensions["login_limiter"] = LoginRateLimiter(
        max_failures=settings.login_max_failures,
        window_seconds=settings.login_window_seconds,
    )

    from hhihc_staff.database import init_db, seed_demo_data
    from hhihc_staff.helpers import check_csrf, csrf_token, get_current_user

    init_db(settings.db_path)
    if settings.auto_seed:
        seed_demo_data(settings.db_path)

    @app.before_request
    def _before_request():
        check_csrf()

    @app.context_processor
    def _inject_helpers():
        return {"current_user": get_current_user(), "csrf_token": csrf_token()}

    from hhihc_staff.routes import (
        attendance,
        auth,
        directory,
        hr,
        main,
        mileage,
        schedule,
        training,
        users,
    )

    app.register_blueprint(auth.bp)
    app.register_blueprint(main.bp)
    app.register_blueprint(attendance.bp)
    app.register_blueprint(schedule.bp)
    app.register_blueprint(mileage.bp)
    app.register_blueprint(directory.bp)
    app.register_blueprint(users.bp)
    app.register_blueprint(training.bp)
    app.register_blueprint(hr.bp)

    # One reusable error page (templates/error.html) instead of
    # Flask's bare default: the shell stays up, the message says
    # what the page needed, and there is always a way home. 403
    # carries the abort description ("Admin only" /
    # "Admin or Supervisor only"); 404 names the missing path.
    from flask import render_template, request

    @app.errorhandler(403)
    def _forbidden(error):
        detail = getattr(error, "description", "") or ""
        needed = {
            "Admin only": "Admin",
            "Admin or Supervisor only": "Admin or Supervisor",
        }.get(detail)
        if needed:
            detail = f"This page needs the {needed} role."
        return (
            render_template(
                "error.html",
                code=403,
                title="Not allowed",
                message="You don't have access to this page.",
                detail=detail,
            ),
            403,
        )

    @app.errorhandler(404)
    def _not_found(error):
        return (
            render_template(
                "error.html",
                code=404,
                title="Page not found",
                message="That page doesn't exist.",
                detail=f"No page at {request.path}.",
            ),
            404,
        )

    # Session housekeeping: drop a stale user marker if the
    # account no longer resolves (suspended/deleted).
    @app.after_request
    def _after_request(response):
        if session.get("user_email") and get_current_user() is None:
            session.clear()
        return response

    return app
