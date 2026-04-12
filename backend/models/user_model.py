"""
models/user_model.py — PROXY SHIM
All models have been consolidated into models/all_models.py to ensure 
SQLAlchemy mapper stability. This file serves as a shim for existing imports.
"""

from models.all_models import (
    User, 
    UserProfile, 
    HealthLog, 
    EmergencyContact
)
