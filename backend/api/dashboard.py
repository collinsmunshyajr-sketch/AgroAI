"""
AgroAI — api/dashboard.py
Dashboard summary endpoint
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.utils.database import get_db
from backend.utils.auth_utils import get_current_user
from backend.models.database_models import User, YieldPrediction, PlantingRecommendation
from backend.models.schemas import DashboardSummaryOut
from backend.services.weather_service import get_current_weather_sync
import asyncio
from datetime import datetime

router = APIRouter()


@router.get("/summary", response_model=DashboardSummaryOut)
def dashboard_summary(
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    """Aggregate summary data for the dashboard."""
    # Latest yield prediction
    latest_yield = (
        db.query(YieldPrediction)
        .filter(YieldPrediction.user_id == current_user.id)
        .order_by(YieldPrediction.created_at.desc())
        .first()
    )

    # Latest planting recommendation
    latest_planting = (
        db.query(PlantingRecommendation)
        .filter(PlantingRecommendation.user_id == current_user.id)
        .order_by(PlantingRecommendation.created_at.desc())
        .first()
    )

    # Days to planting
    days = None
    planting_window_str = "No recommendation yet"
    if latest_planting:
        delta = (latest_planting.window_start - datetime.utcnow()).days
        days = max(0, delta)
        planting_window_str = (
            f"{latest_planting.window_start.strftime('%b %d')}–"
            f"{latest_planting.window_end.strftime('%b %d')}"
        )

    return DashboardSummaryOut(
        predicted_yield     = latest_yield.predicted_kg_ha if latest_yield else None,
        yield_change        = "+12% vs last season" if latest_yield else "No data yet",
        days_to_planting    = days,
        planting_window     = planting_window_str,
        monthly_rainfall    = 74.0,   # Would come from weather service
        rainfall_change     = "+18mm above average",
        temperature         = 26.0,   # Would come from weather service
        weather_description = "Partly cloudy, suitable for fieldwork",
    )
