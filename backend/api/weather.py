"""
AgroAI — api/weather.py
Weather data endpoints (OpenWeatherMap integration)
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.utils.database import get_db
from backend.utils.auth_utils import get_current_user
from backend.models.database_models import User
from backend.models.schemas import WeatherOut, ForecastOut
from backend.services.weather_service import get_current_weather, get_forecast

router = APIRouter()


@router.get("/current", response_model=WeatherOut)
async def current_weather(
    location:     str = Query("Lusaka", description="City or province name"),
    current_user: User = Depends(get_current_user),
):
    """Fetch current weather conditions for a location."""
    return await get_current_weather(location)


@router.get("/forecast", response_model=ForecastOut)
async def weather_forecast(
    location:     str = Query("Lusaka"),
    days:         int = Query(7, ge=1, le=7),
    current_user: User = Depends(get_current_user),
):
    """Fetch a 7-day weather forecast."""
    return await get_forecast(location, days)
