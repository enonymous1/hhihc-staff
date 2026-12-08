"""External services: Nominatim geocoding for clock-in location search."""

from __future__ import annotations

import requests

HEADERS = {"User-Agent": "hhihc-staff-concept/0.1", "Accept": "application/json"}


def get_coordinates(address: str, timeout: float) -> tuple[float, float] | None:
    """Geocode an address, or None if it cannot be found."""
    response = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params={"q": address, "format": "json", "limit": 1},
        headers=HEADERS,
        timeout=timeout,
    )
    response.raise_for_status()
    data = response.json()
    if not data:
        return None
    return float(data[0]["lat"]), float(data[0]["lon"])
