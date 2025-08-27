from datetime import date, timedelta
from typing import List, Tuple
from schema import Itinerary, DateRange, Preference, DayPlan, Block, Item
from tools.geocode import geocode_city
from tools.weather import get_weather_daily
from tools.poi import search_poi
from guardrails import validate_schema, basic_feasibility, days_between
from math import hypot

def _pairwise_distance(a: Tuple[float,float], b: Tuple[float,float]) -> float:
    # Simple planar approx in degrees; good enough for MVP clustering heuristic
    return hypot(a[0]-b[0], a[1]-b[1])

def _is_indoor(kinds: str) -> bool:
    k = (kinds or "").lower()
    return any(tag in k for tag in ["museum","gallery","theatre","mall","shopping","indoor"])

def _is_outdoor(kinds: str) -> bool:
    k = (kinds or "").lower()
    return any(tag in k for tag in ["park","garden","landmark","architecture","viewpoint"])

def plan_by_heuristics(city: str, start: date, end: date, pace: str = "normal") -> Itinerary:
    lat, lon = geocode_city(city)
    wx = None
    weather_note_by_day = {}
    try:
        wx = get_weather_daily(lat, lon, start, end)
        # Build a quick map date -> rain prob
        days = wx.get("daily", {}).get("time", [])
        rain = wx.get("daily", {}).get("precipitation_probability_max", [])
        for d, r in zip(days, rain):
            weather_note_by_day[d] = f"降雨概率 {r}%"
    except Exception:
        pass

    pois = search_poi(lat, lon)
    if not pois:
        raise RuntimeError("未找到足够的 POI，请更换城市或增大半径。")

    n_days = days_between(start, end)
    per_day = 3 if pace == "relaxed" else 4 if pace == "normal" else 5

    # Very naive clustering: sort by distance from city center, then slice
    pois_sorted = sorted(pois, key=lambda p: (p.get("dist") or _pairwise_distance((lat,lon), (p["lat"], p["lon"]))))
    # Separate indoor/outdoor lists
    indoor = [p for p in pois_sorted if _is_indoor(p.get("kinds",""))]
    outdoor = [p for p in pois_sorted if _is_outdoor(p.get("kinds",""))]
    fallback = [p for p in pois_sorted if p not in indoor and p not in outdoor]

    days_list: List[DayPlan] = []
    cur = start
    for i in range(n_days):
        key = cur.isoformat()
        rainy = False
        if weather_note_by_day:
            note = weather_note_by_day.get(key, None)
            rainy = (note is not None and any(int(s.strip('%')) >= 50 for s in note.split() if s.endswith('%')))
        else:
            note = "天气查询失败，使用通用推荐"

        picks: List[dict] = []
        source_list = indoor if rainy else outdoor
        alt_list = outdoor if rainy else indoor

        # Take from preferred list first, then fallback, to reach per_day
        for pool in (source_list, alt_list, fallback):
            for p in pool:
                if len(picks) >= per_day:
                    break
                if p in picks:
                    continue
                picks.append(p)
            if len(picks) >= per_day:
                break

        def to_item(p):
            return Item(
                name=p["name"],
                lat=p["lat"],
                lon=p["lon"],
                why=("雨天优先室内" if rainy else "晴天优先户外"),
                source=f"OpenTripMap:{p.get('id','')}"
            )

        items = list(map(to_item, picks))
        # Split into morning/afternoon/evening (evening optional)
        m = items[:max(1, len(items)//3)]
        a = items[len(m):len(m)+max(1, len(items)//3)]
        e = items[len(m)+len(a):]

        blocks = [Block(time="morning", items=m), Block(time="afternoon", items=a)]
        if e:
            blocks.append(Block(time="evening", items=e))

        days_list.append(DayPlan(date=cur, blocks=blocks, weather_note=note))
        cur += timedelta(days=1)

    itin = Itinerary(
        city=city,
        date_range=DateRange(start=start, end=end),
        preferences=Preference(pace=pace),
        days=days_list,
        alternatives={"bad_weather": []},
    )
    if not validate_schema(itin) or not basic_feasibility(itin):
        raise RuntimeError("生成的行程未通过校验，请调整参数或稍后重试。")
    return itin
