# Travel Planner Agent — MVP Scaffold

Quick start:
```bash
python3 -m venv .venv && source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py --city "Tokyo" --start "2025-12-20" --end "2025-12-22" --pace relaxed
```

This is a minimal runnable skeleton: geocode (Nominatim), weather (Open-Meteo), POI (OpenTripMap).
Edit `config.py` to add your OpenTripMap API key (optional but recommended).
