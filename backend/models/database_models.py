"""
AgroAI — models/database_models.py
SQLAlchemy ORM models
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime,
    ForeignKey, Text, Enum as SAEnum
)
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id          = Column(Integer, primary_key=True, index=True)
    first_name  = Column(String(100), nullable=False)
    last_name   = Column(String(100), nullable=False)
    email       = Column(String(255), unique=True, index=True, nullable=False)
    phone       = Column(String(20), nullable=True)
    hashed_pw   = Column(String(255), nullable=False)
    region      = Column(String(100), nullable=False)
    farmer_type = Column(
        SAEnum("smallholder","commercial","extension","researcher", name="farmer_type_enum"),
        nullable=False, default="smallholder"
    )
    sms_opt_in  = Column(Boolean, default=False)
    is_active   = Column(Boolean, default=True)
    created_at  = Column(DateTime, default=datetime.utcnow)
    updated_at  = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    farm_records   = relationship("FarmRecord",            back_populates="user", cascade="all, delete-orphan")
    planting_recs  = relationship("PlantingRecommendation",back_populates="user", cascade="all, delete-orphan")
    yield_preds    = relationship("YieldPrediction",       back_populates="user", cascade="all, delete-orphan")
    soil_records   = relationship("SoilRecord",            back_populates="user", cascade="all, delete-orphan")
    notifications  = relationship("Notification",          back_populates="user", cascade="all, delete-orphan")


class FarmRecord(Base):
    __tablename__ = "farm_records"

    id              = Column(Integer, primary_key=True, index=True)
    user_id         = Column(Integer, ForeignKey("users.id"), nullable=False)
    crop            = Column(String(100), nullable=False)
    area_ha         = Column(Float, nullable=False)
    plot_name       = Column(String(100), nullable=True)
    planting_date   = Column(DateTime, nullable=True)
    harvest_date    = Column(DateTime, nullable=True)
    predicted_yield = Column(Float, nullable=True)
    actual_yield    = Column(Float, nullable=True)
    status          = Column(SAEnum("active","harvested","failed", name="record_status"), default="active")
    notes           = Column(Text, nullable=True)
    created_at      = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="farm_records")


class PlantingRecommendation(Base):
    __tablename__ = "planting_recommendations"

    id               = Column(Integer, primary_key=True, index=True)
    user_id          = Column(Integer, ForeignKey("users.id"), nullable=False)
    crop_type        = Column(String(100), nullable=False)
    location         = Column(String(100), nullable=False)
    window_start     = Column(DateTime, nullable=False)
    window_end       = Column(DateTime, nullable=False)
    confidence       = Column(Float, nullable=False)   # 0–100
    status           = Column(String(20), default="OPTIMAL")   # OPTIMAL | CAUTION | ALERT
    avg_temp         = Column(Float, nullable=True)
    expected_rainfall= Column(Float, nullable=True)
    soil_type        = Column(String(50), nullable=True)
    soil_ph          = Column(Float, nullable=True)
    gdd_forecast     = Column(Float, nullable=True)
    advice           = Column(Text, nullable=True)
    created_at       = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="planting_recs")


class YieldPrediction(Base):
    __tablename__ = "yield_predictions"

    id               = Column(Integer, primary_key=True, index=True)
    user_id          = Column(Integer, ForeignKey("users.id"), nullable=False)
    crop_type        = Column(String(100), nullable=False)
    region           = Column(String(100), nullable=False)
    farm_size        = Column(Float, nullable=False)
    rainfall_mm      = Column(Float, nullable=False)
    avg_temp         = Column(Float, nullable=False)
    soil_ph          = Column(Float, nullable=False)
    soil_moisture    = Column(Float, nullable=False)
    fertilizer_kg_ha = Column(Float, nullable=False)
    season           = Column(String(20), default="main")
    predicted_kg_ha  = Column(Float, nullable=False)
    predicted_total  = Column(Float, nullable=False)
    confidence       = Column(Float, nullable=False)
    lower_bound      = Column(Float, nullable=True)
    upper_bound      = Column(Float, nullable=True)
    actual_yield     = Column(Float, nullable=True)    # filled post-harvest
    created_at       = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="yield_preds")


class SoilRecord(Base):
    __tablename__ = "soil_records"

    id          = Column(Integer, primary_key=True, index=True)
    user_id     = Column(Integer, ForeignKey("users.id"), nullable=False)
    plot_name   = Column(String(100), nullable=False)
    sample_date = Column(DateTime, nullable=False)
    ph          = Column(Float, nullable=True)
    moisture    = Column(Float, nullable=True)    # %
    nitrogen    = Column(String(20), nullable=True)   # Low/Medium/High
    phosphorus  = Column(String(20), nullable=True)
    potassium   = Column(String(20), nullable=True)
    texture     = Column(String(50), nullable=True)   # Sandy/Clay/Loam
    notes       = Column(Text, nullable=True)
    created_at  = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="soil_records")


class WeatherData(Base):
    __tablename__ = "weather_data"

    id          = Column(Integer, primary_key=True, index=True)
    location    = Column(String(100), nullable=False, index=True)
    recorded_at = Column(DateTime, default=datetime.utcnow, index=True)
    temperature = Column(Float, nullable=True)
    humidity    = Column(Float, nullable=True)
    wind_speed  = Column(Float, nullable=True)
    rainfall    = Column(Float, nullable=True, default=0.0)
    description = Column(String(200), nullable=True)
    icon        = Column(String(50), nullable=True)


class Notification(Base):
    __tablename__ = "notifications"

    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id"), nullable=False)
    title      = Column(String(200), nullable=False)
    body       = Column(Text, nullable=False)
    type       = Column(String(50), default="info")   # info | warning | success | alert
    channel    = Column(String(20), default="web")    # web | sms | whatsapp
    is_read    = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="notifications")
