"""
AgroAI — api/predictions.py
Crop yield prediction endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.utils.database import get_db
from backend.utils.auth_utils import get_current_user
from backend.models.database_models import User, YieldPrediction
from backend.models.schemas import YieldPredictionRequest, YieldPredictionOut
from backend.services.ml_service import predict_yield

router = APIRouter()


@router.post("/yield", response_model=YieldPredictionOut)
def get_yield_prediction(
    request:      YieldPredictionRequest,
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    """Predict crop yield using the trained ML model."""
    result = predict_yield(request)

    # Persist prediction
    pred = YieldPrediction(
        user_id          = current_user.id,
        crop_type        = request.crop_type,
        region           = request.region,
        farm_size        = request.farm_size,
        rainfall_mm      = request.rainfall_mm,
        avg_temp         = request.avg_temp,
        soil_ph          = request.soil_ph,
        soil_moisture    = request.soil_moisture,
        fertilizer_kg_ha = request.fertilizer_kg_ha,
        season           = request.season,
        predicted_kg_ha  = result["predicted_kg_ha"],
        predicted_total  = result["predicted_total"],
        confidence       = result["confidence"],
        lower_bound      = result["lower_bound"],
        upper_bound      = result["upper_bound"],
    )
    db.add(pred)
    db.commit()

    return YieldPredictionOut(**result)


@router.get("/yield/history")
def get_yield_history(
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
    limit:        int = 20,
):
    """Return user's yield prediction history."""
    records = (
        db.query(YieldPrediction)
        .filter(YieldPrediction.user_id == current_user.id)
        .order_by(YieldPrediction.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id":          r.id,
            "date":        r.created_at.strftime("%Y-%m-%d"),
            "crop_type":   r.crop_type,
            "region":      r.region,
            "predicted":   r.predicted_kg_ha,
            "actual":      r.actual_yield,
        }
        for r in records
    ]


@router.put("/yield/{prediction_id}/actual")
def record_actual_yield(
    prediction_id: int,
    actual_yield:  float,
    db:            Session = Depends(get_db),
    current_user:  User    = Depends(get_current_user),
):
    """Record the actual harvested yield against a prediction."""
    pred = db.query(YieldPrediction).filter(
        YieldPrediction.id == prediction_id,
        YieldPrediction.user_id == current_user.id,
    ).first()
    if not pred:
        from fastapi import HTTPException
        raise HTTPException(404, "Prediction not found.")
    pred.actual_yield = actual_yield
    db.commit()
    return {"message": "Actual yield recorded.", "prediction_id": prediction_id}
