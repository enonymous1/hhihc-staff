"""Console entry point: ``hhihc-staff`` runs the Flask app."""

from __future__ import annotations

import socket

from hhihc_staff import create_app
from hhihc_staff.config import Settings


def find_available_port(preferred: int, attempts: int = 10) -> int:
    """First free port at/after ``preferred``; never kills the holder."""
    for port in range(preferred, preferred + attempts):
        with socket.socket() as sock:
            try:
                sock.bind(("127.0.0.1", port))
            except OSError:
                continue
            return port
    raise OSError(f"No free port in {preferred}..{preferred + attempts - 1}")


def main() -> None:
    settings = Settings.from_env()
    port = find_available_port(settings.port)
    if port != settings.port:
        print(f"Port {settings.port} is in use; serving on http://127.0.0.1:{port}/ instead.")
    else:
        print(f"Serving on http://127.0.0.1:{port}/")
    create_app(settings).run(host="127.0.0.1", port=port, debug=False)


if __name__ == "__main__":
    main()
