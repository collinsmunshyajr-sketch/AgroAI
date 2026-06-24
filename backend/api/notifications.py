"""
AgroAI — api/notifications.py
Notification endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timezone

from backend.utils.database import get_db
from backend.utils.auth_utils import get_current_user
from backend.models.database_models import User, Notification
from backend.models.schemas import NotificationOut

router = APIRouter()


def _time_ago(dt: datetime) -> str:
    delta = datetime.now(timezone.utc) - dt.replace(tzinfo=timezone.utc)
    seconds = int(delta.total_seconds())
    if seconds < 3600:
        return f"{seconds // 60}m ago"
    if seconds < 86400:
        return f"{seconds // 3600}h ago"
    return f"{seconds // 86400}d ago"


@router.get("", response_model=List[NotificationOut])
def list_notifications(
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
    limit:        int = 20,
):
    records = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        NotificationOut(
            id=n.id,
            title=n.title,
            body=n.body,
            time=_time_ago(n.created_at),
            unread=not n.is_read,
        )
        for n in records
    ]


@router.put("/{notif_id}/read", status_code=204)
def mark_read(
    notif_id:     int,
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    n = db.query(Notification).filter(
        Notification.id == notif_id,
        Notification.user_id == current_user.id,
    ).first()
    if not n:
        raise HTTPException(404, "Notification not found.")
    n.is_read = True
    db.commit()


@router.put("/read-all", status_code=204)
def mark_all_read(
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    db.query(Notification).filter(
        Notification.user_id == current_user.id,
        Notification.is_read == False,
    ).update({"is_read": True})
    db.commit()
