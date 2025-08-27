import requests
from typing import List, Dict, Any
from config import OPENTRIPMAP_API_KEY, REQUEST_TIMEOUT, DEFAULT_RADIUS_METERS, USER_AGENT

RADIUS_URL = "https://api.opentripmap.com/0.1/en/places/radius"

DEFAULT_KINDS = "sights,museums,parks,architecture"

def search_poi(lat: float, lon: float, radius: int = DEFAULT_RADIUS_METERS, kinds: str = DEFAULT_KINDS, limit: int = 50) -> List[Dict[str, Any]]:
    params = {
        "lat": lat,
        "lon": lon,
        "radius": radius,
        "kinds": kinds,
        "limit": limit,
        "format": "json",
    }
    if OPENTRIPMAP_API_KEY:
        params["apikey"] = OPENTRIPMAP_API_KEY
    headers = {"User-Agent": USER_AGENT}
    r = requests.get(RADIUS_URL, params=params, headers=headers, timeout=REQUEST_TIMEOUT)
    r.raise_for_status()
    data = r.json()
    # Normalize minimal fields
    results = []
    for p in data:
        name = p.get("name") or p.get("point", {}).get("name") or "POI"
        point = p.get("point") or {}
        lat = point.get("lat")
        lon = point.get("lon")
        if lat is None or lon is None:
            continue
        results.append({
            "name": name,
            "lat": float(lat),
            "lon": float(lon),
            "kinds": p.get("kinds", ""),
            "dist": p.get("dist", None),
            "id": p.get("xid", ""),
        })
    return results
