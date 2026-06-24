"""
AgroAI — ml/train_model.py
Train and persist the Gradient Boosting yield prediction model.

Run from project root:
    python ml/train_model.py
"""
from __future__ import annotations
import os
import json
import logging
import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from datetime import datetime

from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("agroai.train")

# ── Paths ─────────────────────────────────────────────────
ROOT       = Path(__file__).parent.parent
DATA_PATH  = ROOT / "ml" / "data" / "zambia_farm_data.csv"
MODEL_DIR  = ROOT / "ml" / "models"
MODEL_PATH = MODEL_DIR / "yield_model.pkl"
SCALER_PATH= MODEL_DIR / "yield_scaler.pkl"
METRICS_PATH = MODEL_DIR / "model_metrics.json"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

# ── Feature & Target Columns ─────────────────────────────
FEATURES = [
    "rainfall_mm",
    "avg_temp",
    "soil_ph",
    "soil_moisture",
    "fertilizer_kg_ha",
    "crop_encoded",
    "region_encoded",
    "season_encoded",
]
TARGET = "yield_kg_ha"

CROP_MAP = {
    "maize":0, "soybeans":1, "groundnuts":2,
    "sunflower":3, "cotton":4, "cassava":5, "sorghum":6,
}
REGION_MAP = {
    "lusaka":0, "copperbelt":1, "eastern":2, "northern":3,
    "southern":4, "western":5, "central":6, "luapula":7,
    "north-western":8, "muchinga":9,
}
SEASON_MAP = {"main":0, "winter":1}


# ── Synthetic Dataset Generator ───────────────────────────
def generate_synthetic_data(n: int = 2500, seed: int = 42) -> pd.DataFrame:
    """
    Generate realistic synthetic Zambian farm records for model training.
    In production, replace with actual survey / ZARI data.
    """
    rng = np.random.RandomState(seed)
    crops   = list(CROP_MAP.keys())
    regions = list(REGION_MAP.keys())
    seasons = list(SEASON_MAP.keys())

    BASELINES = {
        "maize":2800,"soybeans":1600,"groundnuts":1200,
        "sunflower":1800,"cotton":1400,"cassava":12000,"sorghum":1300,
    }

    rows = []
    for _ in range(n):
        crop   = rng.choice(crops)
        region = rng.choice(regions)
        season = rng.choice(seasons, p=[0.75, 0.25])
        base   = BASELINES[crop]

        # Simulate correlated inputs
        rainfall     = rng.normal(700, 180)
        avg_temp     = rng.normal(25,  3)
        soil_ph      = rng.normal(6.0, 0.6)
        soil_moisture= rng.normal(52,  15)
        fertilizer   = rng.normal(220, 80)

        rainfall      = float(np.clip(rainfall,      100, 2000))
        avg_temp      = float(np.clip(avg_temp,       15,  42))
        soil_ph       = float(np.clip(soil_ph,       4.0, 8.5))
        soil_moisture = float(np.clip(soil_moisture,  5, 100))
        fertilizer    = float(np.clip(fertilizer,     0, 600))

        # Agronomic yield function
        rain_f  = np.interp(rainfall,     [200,600,900,1200], [0.5,1.0,1.0,0.75])
        temp_f  = np.interp(avg_temp,     [15,22,28,38],      [0.6,1.0,1.0,0.55])
        ph_f    = np.interp(soil_ph,      [4.5,5.8,7.0,8.0], [0.6,1.0,1.0,0.75])
        moist_f = np.interp(soil_moisture,[10,40,70,90],      [0.5,1.0,1.0,0.80])
        fert_f  = np.interp(fertilizer,   [0,100,300,600],    [0.4,0.85,1.0,0.92])
        ssn_f   = 0.82 if season == "winter" else 1.0

        true_yield = base * rain_f * temp_f * ph_f * moist_f * fert_f * ssn_f
        # Add noise (~10%)
        yield_kg_ha = float(np.clip(true_yield * rng.normal(1.0, 0.10), 80, base * 1.55))

        rows.append({
            "crop_type":       crop,
            "region":          region,
            "season":          season,
            "rainfall_mm":     round(rainfall, 1),
            "avg_temp":        round(avg_temp, 1),
            "soil_ph":         round(soil_ph, 2),
            "soil_moisture":   round(soil_moisture, 1),
            "fertilizer_kg_ha":round(fertilizer, 1),
            "crop_encoded":    CROP_MAP[crop],
            "region_encoded":  REGION_MAP[region],
            "season_encoded":  SEASON_MAP[season],
            TARGET:            round(yield_kg_ha, 1),
        })

    return pd.DataFrame(rows)


# ── Load or Generate Data ─────────────────────────────────
def load_data() -> pd.DataFrame:
    if DATA_PATH.exists():
        logger.info("Loading dataset from %s", DATA_PATH)
        df = pd.read_csv(DATA_PATH)
        # Encode if not already done
        if "crop_encoded" not in df.columns:
            df["crop_encoded"]   = df["crop_type"].str.lower().map(CROP_MAP).fillna(0).astype(int)
            df["region_encoded"] = df["region"].str.lower().map(REGION_MAP).fillna(0).astype(int)
            df["season_encoded"] = df["season"].str.lower().map(SEASON_MAP).fillna(0).astype(int)
    else:
        logger.info("Generating synthetic dataset (n=2500)")
        df = generate_synthetic_data()
        DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(DATA_PATH, index=False)
        logger.info("Synthetic dataset saved to %s", DATA_PATH)
    return df


# ── Training Pipeline ─────────────────────────────────────
def train():
    logger.info("=== AgroAI Yield Model Training ===")
    df = load_data()
    logger.info("Dataset: %d records, %d features", len(df), len(FEATURES))

    # Drop rows with missing values in key columns
    df = df.dropna(subset=FEATURES + [TARGET])

    X = df[FEATURES].values
    y = df[TARGET].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )

    # Scale features
    scaler  = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s  = scaler.transform(X_test)

    logger.info("Training Gradient Boosting Regressor…")

    # Hyperparameter search (quick grid)
    param_grid = {
        "n_estimators":   [200, 400],
        "max_depth":      [3, 5],
        "learning_rate":  [0.05, 0.1],
        "subsample":      [0.8],
        "min_samples_leaf": [5],
    }
    base_model = GradientBoostingRegressor(random_state=42, loss="huber")
    grid_search = GridSearchCV(
        base_model,
        param_grid,
        cv=5,
        scoring="r2",
        n_jobs=-1,
        verbose=0,
    )
    grid_search.fit(X_train_s, y_train)

    best_model = grid_search.best_estimator_
    logger.info("Best params: %s", grid_search.best_params_)

    # Evaluate
    y_pred = best_model.predict(X_test_s)

    mae  = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2   = r2_score(y_test, y_pred)
    mape = np.mean(np.abs((y_test - y_pred) / np.maximum(y_test, 1))) * 100

    # Cross-validation R²
    cv_scores = cross_val_score(best_model, X_train_s, y_train, cv=5, scoring="r2")

    logger.info("─── Test Set Metrics ───────────────")
    logger.info("  MAE:          %.1f kg/ha", mae)
    logger.info("  RMSE:         %.1f kg/ha", rmse)
    logger.info("  R²:           %.4f",       r2)
    logger.info("  MAPE:         %.2f%%",      mape)
    logger.info("  CV R² (mean): %.4f ± %.4f", cv_scores.mean(), cv_scores.std())
    logger.info("─────────────────────────────────────")

    # Feature importances
    fi = dict(zip(FEATURES, best_model.feature_importances_))
    logger.info("Feature importances:")
    for feat, imp in sorted(fi.items(), key=lambda x: -x[1]):
        logger.info("  %-22s %.4f", feat, imp)

    # Persist model and scaler
    joblib.dump(best_model, MODEL_PATH)
    joblib.dump(scaler,     SCALER_PATH)
    logger.info("Model saved   → %s", MODEL_PATH)
    logger.info("Scaler saved  → %s", SCALER_PATH)

    # Save metrics JSON
    metrics = {
        "trained_at":       datetime.utcnow().isoformat(),
        "n_samples":        int(len(df)),
        "test_mae":         round(mae,  2),
        "test_rmse":        round(rmse, 2),
        "test_r2":          round(r2,   4),
        "test_mape":        round(mape, 2),
        "cv_r2_mean":       round(float(cv_scores.mean()), 4),
        "cv_r2_std":        round(float(cv_scores.std()),  4),
        "best_params":      grid_search.best_params_,
        "feature_importance": {k: round(float(v), 4) for k, v in fi.items()},
    }
    with open(METRICS_PATH, "w") as f:
        json.dump(metrics, f, indent=2)
    logger.info("Metrics saved → %s", METRICS_PATH)
    logger.info("=== Training complete ===")
    return best_model, scaler, metrics


if __name__ == "__main__":
    train()
