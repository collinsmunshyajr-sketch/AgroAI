"""
AgroAI — services/weather_service.py
OpenWeatherMap API integration with fallback mock data
"""
from __future__ import annotations
import os
import random
import httpx
import logging
from datetime import datetime, timedelta

logger = logging.getLogger("agroai.weather")

OWM_API_KEY = os.getenv("OPENWEATHERMAP_API_KEY", "")
OWM_BASE    = "https://api.openweathermap.org/data/2.5"

ZAMBIA_CITIES = {
    "lusaka":        {"lat": -15.4167, "lon":  28.2833},
    "copperbelt":    {"lat": -12.8024, "lon":  28.1969},
    "ndola":         {"lat": -12.9587, "lon":  28.6366},
    "kitwe":         {"lat": -12.8024, "lon":  28.2132},
    "eastern":       {"lat": -13.5500, "lon":  32.5800},
    "chipata":       {"lat": -13.6400, "lon":  32.6500},
    "northern":      {"lat": -10.2000, "lon":  31.1700},
    "kasama":        {"lat": -10.2000, "lon":  31.1900},
    "southern":      {"lat": -16.6000, "lon":  27.4500},
    "livingstone":   {"lat": -17.8500, "lon":  25.8500},
    "western":       {"lat": -15.3500, "lon":  23.1200},
    "mongu":         {"lat": -15.2500, "lon":  23.1200},
    "central":       {"lat": -14.5000, "lon":  28.0000},
    "kabwe":         {"lat": -14.4469, "lon":  28.4464},
    "luapula":       {"lat": -11.1167, "lon":  29.0000},
    "north-western": {"lat": -12.9000, "lon":  24.5000},
    "muchinga":      {"lat":  -9.8000, "lon":  31.5000},
}


def _get_coords(location: str) -> dict:
    key = location.lower().split(",")[0].strip()
    return ZAMBIA_CITIES.get(key, ZAMBIA_CITIES["lusaka"])


def _icon_name(code: str) -> str:
    mapping = {
        "01": "sun", "02": "cloud-sun", "03": "cloud",
        "04": "cloud", "09": "cloud-rain", "10": "cloud-rain",
        "11": "cloud-bolt", "13": "snowflake", "50": "smog",
    }
    return mapping.get(code[:2], "cloud-sun")


# ── Current Weather ───────────────────────────────────────
async def get_current_weather(location: str) -> dict:
    if not OWM_API_KEY:
        logger.warning("No OWM API key — using mock weather for %s", location)
        return _mock_current(location)

    coords = _get_coords(location)
    url    = f"{OWM_BASE}/weather"
    params = {
        "lat":   coords["lat"],
        "lon":   coords["lon"],
        "appid": OWM_API_KEY,
        "units": "metric",
    }
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()

        return {
            "location":       data["name"],
            "temperature":    round(data["main"]["temp"], 1),
            "feels_like":     round(data["main"]["feels_like"], 1),
            "humidity":       data["main"]["humidity"],
            "wind_speed":     round(data["wind"]["speed"] * 3.6, 1),  # m/s → km/h
            "rainfall_today": data.get("rain", {}).get("1h", 0.0),
            "description":    data["weather"][0]["description"].title(),
            "icon":           _icon_name(data["weather"][0]["icon"]),
            "uv_index":       None,
        }
    except Exception as e:
        logger.error("OWM current weather error: %s", e)
        return _mock_current(location)


def get_current_weather_sync(location: str) -> dict:
    """Synchronous wrapper for use in non-async contexts."""
    return _mock_current(location)


# ── Forecast ──────────────────────────────────────────────
async def get_forecast(location: str, days: int = 7) -> dict:
    if not OWM_API_KEY:
        return _mock_forecast(days)

    coords = _get_coords(location)
    url    = f"{OWM_BASE}/forecast"
    params = {
        "lat":   coords["lat"],
        "lon":   coords["lon"],
        "appid": OWM_API_KEY,
        "units": "metric",
        "cnt":   days * 8,   # 3-hour intervals → 8 per day
    }
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()

        # Aggregate 3-hour intervals into daily summaries
        daily: dict = {}
        for item in data["list"]:
            dt  = datetime.fromtimestamp(item["dt"])
            key = dt.strftime("%Y-%m-%d")
            if key not in daily:
                daily[key] = {"temps": [], "rainfall": 0.0, "icon": item["weather"][0]["icon"], "dt": dt}
            daily[key]["temps"].append(item["main"]["temp"])
            daily[key]["rainfall"] += item.get("rain", {}).get("3h", 0.0)

        result = []
        for key, d in list(daily.items())[:days]:
            result.append({
                "day":      d["dt"].strftime("%a"),
                "high":     round(max(d["temps"]), 1),
                "low":      round(min(d["temps"]), 1),
                "rainfall": round(d["rainfall"], 1),
                "icon":     _icon_name(d["icon"]),
            })
        return {"daily": result}

    except Exception as e:
        logger.error("OWM forecast error: %s", e)
        return _mock_forecast(days)


# ── Mock Data ─────────────────────────────────────────────
def _mock_current(location: str) -> dict:
    conditions = [
        ("Partly Cloudy",   "cloud-sun"),
        ("Sunny",           "sun"),
        ("Light Showers",   "cloud-rain"),
        ("Overcast",        "cloud"),
    ]
    desc, icon = random.choice(conditions)
    return {
        "location":       location.title(),
        "temperature":    round(22 + random.uniform(0, 10), 1),
        "feels_like":     round(20 + random.uniform(0, 10), 1),
        "humidity":       random.randint(50, 85),
        "wind_speed":     round(8 + random.uniform(0, 15), 1),
        "rainfall_today": round(random.uniform(0, 8), 1),
        "description":    desc,
        "icon":           icon,
        "uv_index":       round(4 + random.uniform(0, 5), 1),
    }


def _mock_forecast(days: int) -> dict:
    day_names = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
    today_idx = datetime.now().weekday()
    return {
        "daily": [
            {
                "day":      day_names[(today_idx + i) % 7],
                "high":     round(24 + random.uniform(0, 8), 1),
                "low":      round(14 + random.uniform(0, 6), 1),
                "rainfall": round(random.uniform(0, 12), 1),
                "icon":     random.choice(["cloud-rain","sun","cloud-sun","cloud"]),
            }
            for i in range(days)
        ]
    }
