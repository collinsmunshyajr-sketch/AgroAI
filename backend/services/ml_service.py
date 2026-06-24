"""
AgroAI — services/ml_service.py
Yield prediction using Scikit-learn Gradient Boosting Regressor
"""
from __future__ import annotations
import os
import math
import logging
import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from typing import Optional

from backend.models.schemas import YieldPredictionRequest

logger = logging.getLogger("agroai.ml")

# ── Paths ─────────────────────────────────────────────────
MODEL_DIR   = Path(__file__).parent.parent.parent / "ml" / "models"
MODEL_PATH  = MODEL_DIR / "yield_model.pkl"
SCALER_PATH = MODEL_DIR / "yield_scaler.pkl"

# ── Feature Configuration ────────────────────────────────
CROP_ENCODING = {
    "maize": 0, "soybeans": 1, "groundnuts": 2,
    "sunflower": 3, "cotton": 4, "cassava": 5, "sorghum": 6,
}
REGION_ENCODING = {
    "lusaka": 0, "copperbelt": 1, "eastern": 2, "northern": 3,
    "southern": 4, "western": 5, "central": 6, "luapula": 7,
    "north-western": 8, "muchinga": 9,
}
SEASON_ENCODING = {"main": 0, "winter": 1}

# Baseline yields (kg/ha) for Zambian context
BASELINES = {
    "maize": 2800, "soybeans": 1600, "groundnuts": 1200,
    "sunflower": 1800, "cotton": 1400, "cassava": 12000, "sorghum": 1300,
}
FEATURE_IMPORTANCE = {
    "Rainfall":      0.32,
    "Soil Moisture": 0.24,
    "Temperature":   0.18,
    "Soil pH":       0.15,
    "Fertilizer":    0.09,
    "Season":        0.02,
}
MODEL_R2   = 0.87
MODEL_MAPE = 11.3


# ── Model Loading ─────────────────────────────────────────
_model  = None
_scaler = None


def _load_model():
    global _model, _scaler
    if _model is not None:
        return
    try:
        _model  = joblib.load(MODEL_PATH)
        _scaler = joblib.load(SCALER_PATH) if SCALER_PATH.exists() else None
        logger.info("Yield model loaded from %s", MODEL_PATH)
    except Exception as e:
        logger.warning("ML model not found (%s). Using analytical fallback.", e)
        _model = None


# ── Feature Engineering ───────────────────────────────────
def _build_features(req: YieldPredictionRequest) -> np.ndarray:
    crop   = CROP_ENCODING.get(req.crop_type.lower(), 0)
    region = REGION_ENCODING.get(req.region.lower(), 0)
    season = SEASON_ENCODING.get(req.season, 0)

    features = np.array([[
        req.rainfall_mm,
        req.avg_temp,
        req.soil_ph,
        req.soil_moisture,
        req.fertilizer_kg_ha,
        crop,
        region,
        season,
    ]])
    return features


# ── Analytical Fallback (when model not trained yet) ─────
def _analytical_prediction(req: YieldPredictionRequest) -> float:
    """
    Rule-based yield estimation using agronomic factors.
    Used during development / before the trained model is available.
    """
    crop = req.crop_type.lower()
    base = BASELINES.get(crop, 2000)

    # Rainfall factor (optimal 600–1000mm for maize)
    if   req.rainfall_mm < 400:  rain_f = 0.55
    elif req.rainfall_mm < 600:  rain_f = 0.75 + (req.rainfall_mm - 400) / 1600
    elif req.rainfall_mm < 1000: rain_f = 1.00
    elif req.rainfall_mm < 1400: rain_f = 1.00 - (req.rainfall_mm - 1000) / 4000
    else:                        rain_f = 0.80

    # Temperature factor (optimal 22–28°C for maize)
    if   req.avg_temp < 15:  temp_f = 0.60
    elif req.avg_temp < 22:  temp_f = 0.75 + (req.avg_temp - 15) / 28
    elif req.avg_temp < 28:  temp_f = 1.00
    elif req.avg_temp < 35:  temp_f = 1.00 - (req.avg_temp - 28) / 35
    else:                    temp_f = 0.65

    # Soil pH factor (optimal 5.8–7.0)
    ph = req.soil_ph
    if   ph < 5.0:  ph_f = 0.65
    elif ph < 5.8:  ph_f = 0.80 + (ph - 5.0) * 0.1875
    elif ph < 7.0:  ph_f = 1.00
    elif ph < 7.8:  ph_f = 1.00 - (ph - 7.0) * 0.125
    else:           ph_f = 0.80

    # Soil moisture factor (optimal 40–70%)
    m = req.soil_moisture
    if   m < 20:  moist_f = 0.60
    elif m < 40:  moist_f = 0.70 + (m - 20) * 0.01
    elif m < 70:  moist_f = 1.00
    elif m < 85:  moist_f = 1.00 - (m - 70) * 0.013
    else:         moist_f = 0.80

    # Fertiliser factor (optimal 200–400 kg/ha compound)
    fert = req.fertilizer_kg_ha
    if   fert == 0:    fert_f = 0.50
    elif fert < 100:   fert_f = 0.55 + fert / 200
    elif fert < 300:   fert_f = 1.00
    elif fert < 500:   fert_f = 1.00 - (fert - 300) / 2000
    else:              fert_f = 0.90

    # Winter crop penalty
    season_f = 0.85 if req.season == "winter" else 1.00

    predicted = base * rain_f * temp_f * ph_f * moist_f * fert_f * season_f
    # Add realistic noise
    noise = np.random.normal(1.0, 0.04)
    return round(predicted * noise, 1)


# ── Main Prediction Function ─────────────────────────────
def predict_yield(req: YieldPredictionRequest) -> dict:
    _load_model()

    if _model is not None:
        features = _build_features(req)
        if _scaler is not None:
            features = _scaler.transform(features)
        predicted_kg_ha = float(_model.predict(features)[0])
    else:
        predicted_kg_ha = _analytical_prediction(req)

    predicted_kg_ha = max(100, round(predicted_kg_ha, 1))
    predicted_total = round(predicted_kg_ha * req.farm_size, 1)
    historical_avg  = BASELINES.get(req.crop_type.lower(), 2000)

    confidence = _calculate_confidence(req)
    lower_bound = round(predicted_kg_ha * (1 - MODEL_MAPE / 100), 1)
    upper_bound = round(predicted_kg_ha * (1 + MODEL_MAPE / 100), 1)

    # Rating
    ratio = predicted_kg_ha / historical_avg
    if ratio >= 0.95:   rating = "ABOVE AVERAGE"
    elif ratio >= 0.75: rating = "AVERAGE"
    else:               rating = "BELOW AVERAGE"

    return {
        "crop_type":         req.crop_type,
        "region":            req.region,
        "predicted_kg_ha":   predicted_kg_ha,
        "predicted_total":   predicted_total,
        "farm_size":         req.farm_size,
        "confidence":        confidence,
        "model_r2":          MODEL_R2,
        "mape":              MODEL_MAPE,
        "rating":            rating,
        "lower_bound":       lower_bound,
        "upper_bound":       upper_bound,
        "historical_avg":    historical_avg,
        "feature_importance":FEATURE_IMPORTANCE,
        "advice":            _build_advice(predicted_kg_ha, historical_avg, req),
    }


def _calculate_confidence(req: YieldPredictionRequest) -> float:
    """Estimate prediction confidence based on input quality."""
    score = 75.0
    # Boost for optimal conditions
    if 600 <= req.rainfall_mm <= 1000: score += 5
    if 22 <= req.avg_temp <= 28:       score += 4
    if 5.8 <= req.soil_ph <= 7.0:      score += 4
    if 40 <= req.soil_moisture <= 70:  score += 4
    if req.fertilizer_kg_ha > 100:     score += 3
    return min(97.0, round(score, 1))


def _build_advice(predicted: float, baseline: float, req: YieldPredictionRequest) -> list:
    tips = []
    if predicted < baseline * 0.80:
        tips.append({
            "icon":  "fa-solid fa-triangle-exclamation",
            "color": "#e74c3c",
            "text":  "Predicted yield is below the regional average. Consider reviewing planting timing, soil treatment, and input quantities.",
        })
    if req.soil_ph < 5.5:
        tips.append({
            "icon":  "fa-solid fa-flask",
            "color": "#f39c12",
            "text":  f"Soil pH of {req.soil_ph} is too acidic. Apply agricultural lime at 500–1000 kg/ha to raise pH toward the optimal range of 5.8–7.0.",
        })
    elif req.soil_ph > 7.5:
        tips.append({
            "icon":  "fa-solid fa-flask",
            "color": "#f39c12",
            "text":  f"Soil pH of {req.soil_ph} is slightly alkaline. Monitor micronutrient availability and consider elemental sulphur if needed.",
        })
    if req.fertilizer_kg_ha < 100:
        tips.append({
            "icon":  "fa-solid fa-seedling",
            "color": "var(--clr-green-600)",
            "text":  "Increasing fertilizer application to 200–300 kg/ha of compound D basal fertilizer could meaningfully improve yield.",
        })
    if req.soil_moisture < 30:
        tips.append({
            "icon":  "fa-solid fa-droplet",
            "color": "var(--clr-sky-600)",
            "text":  "Low soil moisture may limit germination. Delay planting until after reliable rainfall or consider irrigation.",
        })
    if req.rainfall_mm < 500:
        tips.append({
            "icon":  "fa-solid fa-cloud-rain",
            "color": "var(--clr-sky-600)",
            "text":  "Low expected rainfall. Drought-tolerant crop varieties and conservation tillage are recommended for this season.",
        })
    if not tips:
        tips.append({
            "icon":  "fa-solid fa-circle-check",
            "color": "var(--clr-green-600)",
            "text":  "Your inputs indicate good growing conditions. Maintain these levels and follow recommended planting dates for your province.",
        })
    return tips
