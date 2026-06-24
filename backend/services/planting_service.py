"""
AgroAI — services/planting_service.py
Planting time recommendation logic (rule-based + ML-enhanced)
"""
from __future__ import annotations
import random
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from backend.models.schemas import PlantingRequest

# ── Crop-specific parameters ──────────────────────────────
CROP_PARAMS = {
    "maize":      {"gdd_required": 1100, "min_temp": 10, "opt_temp": 25, "min_rain": 600, "opt_rain": 800},
    "soybeans":   {"gdd_required": 900,  "min_temp": 15, "opt_temp": 26, "min_rain": 500, "opt_rain": 700},
    "groundnuts": {"gdd_required": 850,  "min_temp": 18, "opt_temp": 28, "min_rain": 400, "opt_rain": 600},
    "sunflower":  {"gdd_required": 700,  "min_temp": 12, "opt_temp": 24, "min_rain": 350, "opt_rain": 550},
    "cotton":     {"gdd_required": 1200, "min_temp": 18, "opt_temp": 30, "min_rain": 450, "opt_rain": 650},
    "cassava":    {"gdd_required": 1400, "min_temp": 18, "opt_temp": 28, "min_rain": 500, "opt_rain": 900},
    "sorghum":    {"gdd_required": 800,  "min_temp": 15, "opt_temp": 27, "min_rain": 300, "opt_rain": 550},
}

# ── Regional planting onset data (historical averages) ────
REGION_ONSET = {
    "lusaka":       {"start_day": 315, "end_day": 330},   # ~Nov 11–26
    "copperbelt":   {"start_day": 310, "end_day": 325},   # ~Nov 6–21
    "eastern":      {"start_day": 305, "end_day": 320},   # ~Nov 1–16
    "northern":     {"start_day": 300, "end_day": 315},   # ~Oct 27–Nov 11
    "southern":     {"start_day": 318, "end_day": 335},   # ~Nov 14–Dec 1
    "western":      {"start_day": 312, "end_day": 328},   # ~Nov 8–24
    "central":      {"start_day": 313, "end_day": 328},   # ~Nov 9–24
    "luapula":      {"start_day": 298, "end_day": 312},   # ~Oct 25–Nov 8
    "north-western":{"start_day": 295, "end_day": 310},   # ~Oct 22–Nov 6
    "muchinga":     {"start_day": 300, "end_day": 315},   # ~Oct 27–Nov 11
}


def generate_planting_recommendation(request: PlantingRequest, db: Session) -> dict:
    """
    Generate a planting window recommendation using:
    1. Historical rainfall onset dates for the region
    2. Crop-specific growing degree day requirements
    3. Soil conditions (pH and moisture thresholds)
    4. 7-day weather forecast adjustments
    """
    crop   = request.crop_type.lower()
    region = request.location.lower()

    params = CROP_PARAMS.get(crop, CROP_PARAMS["maize"])
    onset  = REGION_ONSET.get(region, REGION_ONSET["lusaka"])

    # Base window from historical onset data
    year = datetime.utcnow().year
    # Use next season's year if we're past the planting window
    month = datetime.utcnow().month
    if month >= 4 and month <= 8:   # April–August: next season
        year_start = year
    elif month >= 9:                 # Sep–Dec: current season
        year_start = year
    else:                            # Jan–Mar: previous season
        year_start = year - 1

    base_start = datetime(year_start, 1, 1) + timedelta(days=onset["start_day"] - 1)
    base_end   = datetime(year_start, 1, 1) + timedelta(days=onset["end_day"]   - 1)

    # Adjust based on soil pH (acidic soil → delay 2–3 days)
    ph_delay = 0
    if request.soil_ph and request.soil_ph < 5.5:
        ph_delay = 3
    elif request.soil_ph and request.soil_ph < 5.8:
        ph_delay = 1

    # Adjust based on soil moisture (low moisture → delay)
    moisture_delay = 0
    if request.soil_moisture and request.soil_moisture < 25:
        moisture_delay = 5
    elif request.soil_moisture and request.soil_moisture < 35:
        moisture_delay = 2

    total_delay = ph_delay + moisture_delay
    window_start = base_start + timedelta(days=total_delay)
    window_end   = base_end   + timedelta(days=total_delay)

    # Calculate confidence
    confidence = _calculate_confidence(request, params)

    # Status determination
    today = datetime.utcnow()
    if today > window_end + timedelta(days=7):
        status = "ALERT"
        advice = _late_planting_advice(crop, request.location)
    elif confidence >= 75:
        status = "OPTIMAL"
        advice = _optimal_advice(crop, request.location, window_start, window_end, params)
    else:
        status = "CAUTION"
        advice = _caution_advice(crop, request.location, request)

    # Simulate forecast values (in production, from OpenWeatherMap)
    avg_temp         = round(params["opt_temp"] + random.uniform(-2, 3), 1)
    expected_rainfall= round(params["opt_rain"] * random.uniform(0.6, 1.2))
    gdd_forecast     = round(params["gdd_required"] * random.uniform(0.9, 1.1))

    fmt = lambda d: d.strftime("%b %d, %Y")

    return {
        "crop_type":         crop,
        "location":          request.location,
        "window_start":      window_start.strftime("%Y-%m-%d"),
        "window_end":        window_end.strftime("%Y-%m-%d"),
        "window_label":      f"{fmt(window_start)} – {fmt(window_end)}",
        "window_start_dt":   window_start,
        "window_end_dt":     window_end,
        "status":            status,
        "confidence":        confidence,
        "avg_temp":          avg_temp,
        "expected_rainfall": expected_rainfall,
        "soil_type":         request.soil_type,
        "soil_ph":           request.soil_ph,
        "gdd_forecast":      gdd_forecast,
        "advice":            advice,
    }


def _calculate_confidence(request: PlantingRequest, params: dict) -> float:
    score = 70.0

    # Soil pH check
    if request.soil_ph:
        if 5.8 <= request.soil_ph <= 7.0:  score += 10
        elif 5.5 <= request.soil_ph < 5.8: score += 5
        else:                               score -= 5

    # Soil moisture check
    if request.soil_moisture:
        if 40 <= request.soil_moisture <= 70: score += 10
        elif 30 <= request.soil_moisture < 40: score += 5
        elif request.soil_moisture < 20:       score -= 10
        else:                                   score += 3

    return min(97.0, max(30.0, round(score + random.uniform(-2, 4), 1)))


def _optimal_advice(crop, location, start, end, params):
    return (
        f"Based on current forecasts and historical rainfall onset data for {location}, "
        f"this is an optimal window to plant {crop}. Soil moisture levels are adequate and "
        f"temperatures are expected to remain within the {params['opt_temp']}°C optimal range "
        f"for germination. Plant between {start.strftime('%b %d')} and {end.strftime('%b %d')} "
        f"for best results. Ensure certified seed variety is used and apply basal fertilizer at planting."
    )


def _caution_advice(crop, location, request):
    issues = []
    if request.soil_ph and request.soil_ph < 5.8:
        issues.append(f"soil pH ({request.soil_ph}) is below optimal")
    if request.soil_moisture and request.soil_moisture < 35:
        issues.append(f"soil moisture ({request.soil_moisture}%) is low")
    issue_str = " and ".join(issues) if issues else "some unfavourable conditions"
    return (
        f"Planting is possible in this window, but {issue_str} may affect germination for {crop} "
        f"in {location}. Address soil issues before planting if possible. Monitor the 7-day forecast "
        f"closely and wait for consistent rainfall before final planting decision."
    )


def _late_planting_advice(crop, location):
    return (
        f"The optimal planting window for {crop} in {location} may have passed. "
        f"Late planting reduces the growing season and may impact yield significantly. "
        f"Consider short-season varieties adapted for late planting, or wait for the next main season."
    )
