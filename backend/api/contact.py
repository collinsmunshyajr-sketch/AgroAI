"""
AgroAI — api/contact.py
Contact form submission endpoint
"""
from fastapi import APIRouter
from backend.models.schemas import ContactMessage
import logging

router  = APIRouter()
logger  = logging.getLogger("agroai")


@router.post("", status_code=201)
def submit_contact(payload: ContactMessage):
    """Accept a contact form submission."""
    logger.info(
        "Contact form: name=%s email=%s role=%s",
        payload.name, payload.email, payload.role
    )
    # In production: send email via SMTP / SendGrid / AWS SES
    return {"message": "Message received. We will respond within 2 business days."}
