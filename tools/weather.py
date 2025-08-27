import requests
from typing import Dict, Any
from datetime import date
from config import REQUEST_TIMEOUT

OPENMETEO = "https://api.open-meteo.com/v1/forecast"

def get_weather_daily(lat: float, lon: float, start: date, end: date) -> Dict[str, Any]:
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "timezone": "auto",
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
    }
    r = requests.get(OPENMETEO, params=params, timeout=REQUEST_TIMEOUT)
    r.raise_for_status()
    return r.json()
