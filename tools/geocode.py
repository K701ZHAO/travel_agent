import requests
from typing import Tuple
from config import USER_AGENT, REQUEST_TIMEOUT

NOMINATIM = "https://nominatim.openstreetmap.org/search"

def geocode_city(city: str) -> Tuple[float, float]:
    params = {
        "q": city,
        "format": "json",
        "limit": 1,
    }
    headers = {"User-Agent": USER_AGENT}
    r = requests.get(NOMINATIM, params=params, headers=headers, timeout=REQUEST_TIMEOUT)
    r.raise_for_status()
    data = r.json()
    if not data:
        raise ValueError(f"City not found: {city}")
    lat = float(data[0]["lat"])
    lon = float(data[0]["lon"])
    return lat, lon
