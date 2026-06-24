"""Compatibility entry point for running AgroAI from the project root.

This lets both of these commands work from C:\agroai_smart_farming_system\agroai:

    uvicorn main:app --reload --host 127.0.0.1 --port 8000
    uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
"""

from backend.main import app

