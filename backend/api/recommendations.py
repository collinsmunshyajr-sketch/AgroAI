"""
AgroAI — api/recommendations.py
Planting time recommendation endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.utils.database import get_db
from backend.utils.auth_utils import get_current_user
from backend.models.database_models import User, PlantingRecommendation
from backend.models.schemas import (
    PlantingRequest, PlantingRecommendationOut, PlantingHistoryOut
)
from backend.services.planting_service import generate_planting_recommendation

router = APIRouter()


@router.post("/planting", response_model=PlantingRecommendationOut)
def get_planting_recommendation(
    request:      PlantingRequest,
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    """Generate an optimal planting window recommendation."""
    result = generate_planting_recommendation(request, db)

    # Persist to history
    rec = PlantingRecommendation(
        user_id          = current_user.id,
        crop_type        = request.crop_type,
        location         = request.location,
        window_start     = result["window_start_dt"],
        window_end       = result["window_end_dt"],
        confidence       = result["confidence"],
        status           = result["status"],
        avg_temp         = result.get("avg_temp"),
        expected_rainfall= result.get("expected_rainfall"),
        soil_type        = request.soil_type,
        soil_ph          = request.soil_ph,
        gdd_forecast     = result.get("gdd_forecast"),
        advice           = result["advice"],
    )
    db.add(rec)
    db.commit()

    return PlantingRecommendationOut(**result)


@router.get("/planting/history", response_model=list[PlantingHistoryOut])
def get_planting_history(
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
    limit:        int = 20,
):
    """Return the user's planting recommendation history."""
    records = (
        db.query(PlantingRecommendation)
        .filter(PlantingRecommendation.user_id == current_user.id)
        .order_by(PlantingRecommendation.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        PlantingHistoryOut(
            id=r.id,
            date=r.created_at.strftime("%Y-%m-%d"),
            crop_type=r.crop_type,
            location=r.location,
            window_label=f"{r.window_start.strftime('%b %d')} – {r.window_end.strftime('%b %d, %Y')}",
            confidence=r.confidence,
            status=r.status,
        )
        for r in records
    ]
