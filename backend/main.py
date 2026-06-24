"""
AgroAI — main.py
FastAPI application entry point
"""
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles

from backend.api import auth, recommendations, predictions, weather, farm_data, dashboard, notifications, contact
from backend.utils.database import init_db

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

app = FastAPI(
    title="AgroAI API",
    description="AI-Powered Agricultural Advisory System — Zambia",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── Middleware ────────────────────────────────────────────
allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]

app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins or ["*"],
    allow_credentials=bool(allowed_origins),
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Startup: initialise database ─────────────────────────
@app.on_event("startup")
async def startup():
    init_db()

# ── Routers ───────────────────────────────────────────────
app.include_router(auth.router,            prefix="/auth",             tags=["Authentication"])
app.include_router(recommendations.router, prefix="/recommendations",  tags=["Recommendations"])
app.include_router(predictions.router,     prefix="/predictions",      tags=["Predictions"])
app.include_router(weather.router,         prefix="/weather",          tags=["Weather"])
app.include_router(farm_data.router,       prefix="/farm-data",        tags=["Farm Data"])
app.include_router(dashboard.router,       prefix="/dashboard",        tags=["Dashboard"])
app.include_router(notifications.router,   prefix="/notifications",    tags=["Notifications"])
app.include_router(contact.router,         prefix="/contact",          tags=["Contact"])

# ── Health Check ──────────────────────────────────────────
@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok", "service": "AgroAI API", "version": "1.0.0"}


if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
