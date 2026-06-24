"""
AgroAI — api/auth.py
Authentication endpoints: register, login, me
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from backend.utils.database import get_db
from backend.utils.auth_utils import (
    hash_password, verify_password,
    create_access_token, get_current_user,
)
from backend.models.database_models import User
from backend.models.schemas import UserRegister, TokenResponse, UserOut

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=201)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    """Register a new farmer account and return a JWT token."""
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email already registered.")

    user = User(
        first_name  = payload.first_name.strip(),
        last_name   = payload.last_name.strip(),
        email       = payload.email.lower().strip(),
        phone       = payload.phone,
        region      = payload.region,
        farmer_type = payload.farmer_type,
        sms_opt_in  = payload.sms_opt_in,
        hashed_pw   = hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/login", response_model=TokenResponse)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db:   Session = Depends(get_db),
):
    """Authenticate with email + password, return JWT token."""
    user = db.query(User).filter(User.email == form.username.lower()).first()
    if not user or not verify_password(form.password, user.hashed_pw):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
        )
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled.")

    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    """Return the currently authenticated user's profile."""
    return current_user


@router.put("/me", response_model=UserOut)
def update_me(
    updates: dict,
    db:          Session = Depends(get_db),
    current_user: User   = Depends(get_current_user),
):
    """Update profile fields (first_name, last_name, phone, region, sms_opt_in)."""
    allowed = {"first_name","last_name","phone","region","sms_opt_in"}
    for key, value in updates.items():
        if key in allowed:
            setattr(current_user, key, value)
    db.commit()
    db.refresh(current_user)
    return current_user
