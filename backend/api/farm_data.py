"""
AgroAI — api/farm_data.py
Farm record and soil analysis endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from backend.utils.database import get_db
from backend.utils.auth_utils import get_current_user
from backend.models.database_models import User, FarmRecord, SoilRecord
from backend.models.schemas import (
    FarmRecordCreate, FarmRecordOut,
    SoilRecordCreate, SoilRecordOut,
)

router = APIRouter()


# ── Farm Records ─────────────────────────────────────────
@router.get("/records", response_model=List[FarmRecordOut])
def list_farm_records(
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    return (
        db.query(FarmRecord)
        .filter(FarmRecord.user_id == current_user.id)
        .order_by(FarmRecord.created_at.desc())
        .all()
    )


@router.post("/records", response_model=FarmRecordOut, status_code=201)
def create_farm_record(
    payload:      FarmRecordCreate,
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    record = FarmRecord(user_id=current_user.id, **payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.put("/records/{record_id}", response_model=FarmRecordOut)
def update_farm_record(
    record_id:    int,
    updates:      dict,
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    record = db.query(FarmRecord).filter(
        FarmRecord.id == record_id,
        FarmRecord.user_id == current_user.id,
    ).first()
    if not record:
        raise HTTPException(404, "Record not found.")

    allowed = {"crop","area_ha","plot_name","planting_date","harvest_date",
               "actual_yield","status","notes"}
    for k, v in updates.items():
        if k in allowed:
            setattr(record, k, v)
    db.commit()
    db.refresh(record)
    return record


@router.delete("/records/{record_id}", status_code=204)
def delete_farm_record(
    record_id:    int,
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    record = db.query(FarmRecord).filter(
        FarmRecord.id == record_id,
        FarmRecord.user_id == current_user.id,
    ).first()
    if not record:
        raise HTTPException(404, "Record not found.")
    db.delete(record)
    db.commit()


# ── Soil Records ─────────────────────────────────────────
@router.get("/soil", response_model=List[SoilRecordOut])
def list_soil_records(
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    records = (
        db.query(SoilRecord)
        .filter(SoilRecord.user_id == current_user.id)
        .order_by(SoilRecord.sample_date.desc())
        .all()
    )
    return [
        SoilRecordOut(
            id=r.id,
            plot_name=r.plot_name,
            date=r.sample_date.strftime("%Y-%m-%d"),
            ph=r.ph,
            moisture=r.moisture,
            nitrogen=r.nitrogen,
            phosphorus=r.phosphorus,
            notes=r.notes,
        )
        for r in records
    ]


@router.post("/soil", response_model=SoilRecordOut, status_code=201)
def create_soil_record(
    payload:      SoilRecordCreate,
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    record = SoilRecord(user_id=current_user.id, **payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return SoilRecordOut(
        id=record.id,
        plot_name=record.plot_name,
        date=record.sample_date.strftime("%Y-%m-%d"),
        ph=record.ph,
        moisture=record.moisture,
        nitrogen=record.nitrogen,
        phosphorus=record.phosphorus,
        notes=record.notes,
    )
