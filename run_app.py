"""Run hhihc-staff locally (Flask build).

    python run_app.py

Listens on 127.0.0.1:5001 by default (next free port if taken) (override with
``HHIHC_STAFF_PORT``). Set
``HHIHC_STAFF_SECRET_KEY`` for stable logins, and seed
the demo dataset first with ``python scripts/seed_demo.py``
(auto-seed is opt-in via ``HHIHC_STAFF_AUTO_SEED=1``).
This is the development server; see README Deployment for
running behind a real WSGI server and reverse proxy.
"""

from __future__ import annotations

from hhihc_staff.__main__ import main

if __name__ == "__main__":
    main()
