"""
AgroAI — models/schemas.py
Pydantic v2 request/response schemas
"""
from __future__ import annotations
from datetime import datetime
from typing import Optional, List, Dict
from pydantic import BaseModel, EmailStr, Field, field_validator


# ── Auth ──────────────────────────────────────────────────
class UserRegister(BaseModel):
    first_name:  str = Field(..., min_length=1, max_length=100)
    last_name:   str = Field(..., min_length=1, max_length=100)
    email:       EmailStr
    phone:       Optional[str] = None
    region:      str = Field(..., min_length=1)
    farmer_type: str = Field(..., pattern="^(smallholder|commercial|extension|researcher)$")
    password:    str = Field(..., min_length=8)
    sms_opt_in:  bool = False


class UserLogin(BaseModel):
    username: EmailStr     # FastAPI OAuth2 uses 'username' field
    password: str


class UserOut(BaseModel):
    id:          int
    first_name:  str
    last_name:   str
    email:       str
    phone:       Optional[str]
    region:      str
    farmer_type: str
    sms_opt_in:  bool
    created_at:  datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type:   str = "bearer"
    user:         UserOut


# ── Farm Records ──────────────────────────────────────────
class FarmRecordCreate(BaseModel):
    crop:           str = Field(..., min_length=1)
    area_ha:        float = Field(..., gt=0)
    plot_name:      Optional[str] = None
    planting_date:  Optional[datetime] = None
    notes:          Optional[str] = None


class FarmRecordOut(BaseModel):
    id:             int
    crop:           str
    area_ha:        float
    plot_name:      Optional[str]
    planting_date:  Optional[datetime]
    predicted_yield:Optional[float]
    actual_yield:   Optional[float]
    status:         str
    notes:          Optional[str]
    created_at:     datetime

    model_config = {"from_attributes": True}


# ── Planting Recommendation ───────────────────────────────
class PlantingRequest(BaseModel):
    crop_type:     str = Field(..., min_length=1)
    location:      str = Field(..., min_length=1)
    farm_size:     Optional[float] = Field(None, gt=0)
    soil_type:     Optional[str] = None
    soil_ph:       Optional[float] = Field(None, ge=4.0, le=9.0)
    soil_moisture: Optional[float] = Field(None, ge=0, le=100)


class PlantingRecommendationOut(BaseModel):
    crop_type:        str
    location:         str
    window_start:     str
    window_end:       str
    window_label:     str
    status:           str
    confidence:       float
    avg_temp:         Optional[float]
    expected_rainfall:Optional[float]
    soil_type:        Optional[str]
    soil_ph:          Optional[float]
    gdd_forecast:     Optional[float]
    advice:           str


class PlantingHistoryOut(BaseModel):
    id:           int
    date:         str
    crop_type:    str
    location:     str
    window_label: str
    confidence:   float
    status:       str


# ── Yield Prediction ──────────────────────────────────────
class YieldPredictionRequest(BaseModel):
    crop_type:        str = Field(..., min_length=1)
    region:           str = Field(..., min_length=1)
    farm_size:        float = Field(..., gt=0)
    rainfall_mm:      float = Field(..., ge=0, le=5000)
    avg_temp:         float = Field(..., ge=5,  le=50)
    soil_ph:          float = Field(..., ge=4.0, le=9.0)
    soil_moisture:    float = Field(..., ge=0,  le=100)
    fertilizer_kg_ha: float = Field(..., ge=0,  le=2000)
    season:           str = "main"

    @field_validator("season")
    @classmethod
    def validate_season(cls, v):
        if v not in ("main", "winter"):
            raise ValueError("season must be 'main' or 'winter'")
        return v


class YieldAdviceTip(BaseModel):
    icon:  str
    color: str
    text:  str


class YieldPredictionOut(BaseModel):
    crop_type:          str
    region:             str
    predicted_kg_ha:    float
    predicted_total:    float
    farm_size:          float
    confidence:         float
    model_r2:           float
    mape:               float
    rating:             str
    lower_bound:        float
    upper_bound:        float
    historical_avg:     float
    feature_importance: Dict[str, float]
    advice:             List[YieldAdviceTip]


# ── Weather ───────────────────────────────────────────────
class WeatherOut(BaseModel):
    location:       str
    temperature:    float
    feels_like:     Optional[float]
    humidity:       float
    wind_speed:     float
    rainfall_today: float
    description:    str
    icon:           str
    uv_index:       Optional[float]


class ForecastDay(BaseModel):
    day:      str
    high:     float
    low:      float
    rainfall: float
    icon:     str


class ForecastOut(BaseModel):
    daily: List[ForecastDay]


# ── Soil ─────────────────────────────────────────────────
class SoilRecordCreate(BaseModel):
    plot_name:   str
    sample_date: datetime
    ph:          Optional[float] = Field(None, ge=4.0, le=9.0)
    moisture:    Optional[float] = Field(None, ge=0, le=100)
    nitrogen:    Optional[str] = None
    phosphorus:  Optional[str] = None
    potassium:   Optional[str] = None
    texture:     Optional[str] = None
    notes:       Optional[str] = None


class SoilRecordOut(BaseModel):
    id:          int
    plot_name:   str
    date:        str
    ph:          Optional[float]
    moisture:    Optional[float]
    nitrogen:    Optional[str]
    phosphorus:  Optional[str]
    notes:       Optional[str]

    model_config = {"from_attributes": True}


# ── Notifications ─────────────────────────────────────────
class NotificationOut(BaseModel):
    id:         int
    title:      str
    body:       str
    time:       str
    unread:     bool

    model_config = {"from_attributes": True}


# ── Dashboard ─────────────────────────────────────────────
class DashboardSummaryOut(BaseModel):
    predicted_yield:       Optional[float]
    yield_change:          str
    days_to_planting:      Optional[int]
    planting_window:       str
    monthly_rainfall:      Optional[float]
    rainfall_change:       str
    temperature:           Optional[float]
    weather_description:   str


# ── Contact ───────────────────────────────────────────────
class ContactMessage(BaseModel):
    name:    str = Field(..., min_length=1)
    email:   EmailStr
    role:    Optional[str] = None
    message: str = Field(..., min_length=10)
