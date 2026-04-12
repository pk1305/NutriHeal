"""
routers/users.py — User Profile & Health Stats
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import date

from database import get_db
from models.user_model import User, UserProfile, HealthLog
from routers.auth import get_current_user

router = APIRouter()


# ── Schemas ───────────────────────────────────────────────────

class ProfileUpdate(BaseModel):
    age:         Optional[int]   = None
    gender:      Optional[str]   = None
    height_cm:   Optional[float] = None
    weight_kg:   Optional[float] = None
    goal:        Optional[str]   = None        # lose_weight / maintain / build_muscle
    conditions:  Optional[List[str]] = None
    allergies:   Optional[List[str]] = None
    blood_group: Optional[str]   = None
    location:    Optional[str]   = None

class HealthLogCreate(BaseModel):
    steps:        Optional[int]   = None
    water_ml:     Optional[int]   = None
    heart_rate:   Optional[int]   = None
    calories_in:  Optional[int]   = None
    calories_out: Optional[int]   = None
    sleep_hours:  Optional[float] = None
    mood:         Optional[str]   = None


# ── BMI Calculator ────────────────────────────────────────────

def calculate_bmi(weight_kg: float, height_cm: float) -> dict:
    """
    Returns BMI value and category
    """
    height_m = height_cm / 100
    bmi = round(weight_kg / (height_m ** 2), 1)

    if bmi < 18.5:
        category = "Underweight"
    elif bmi < 25:
        category = "Normal"
    elif bmi < 30:
        category = "Overweight"
    else:
        category = "Obese"

    return {"bmi": bmi, "category": category}


# ── Routes ────────────────────────────────────────────────────

@router.get("/profile")
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """GET /api/users/profile — Full profile with BMI"""
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(404, "Profile not found.")
    return {
        "id":          current_user.id,
        "name":        current_user.name,
        "email":       current_user.email,
        "phone":       current_user.phone,
        "blood_group": current_user.blood_group,
        "age":         profile.age,
        "gender":      profile.gender,
        "height_cm":   profile.height_cm,
        "weight_kg":   profile.weight_kg,
        "bmi":         profile.bmi,
        "bmi_category": profile.bmi_category,
        "goal":        profile.goal,
        "conditions":  profile.conditions or [],
        "allergies":   profile.allergies or [],
        "location":    profile.location,
    }


@router.put("/profile")
def update_profile(
    data: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """PUT /api/users/profile — Update profile & recalculate BMI"""
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)

    # Update fields if provided
    for field in ["age", "gender", "height_cm", "weight_kg", "goal", "conditions", "allergies", "location"]:
        val = getattr(data, field)
        if val is not None:
            setattr(profile, field, val)

    # Auto recalculate BMI
    if profile.weight_kg and profile.height_cm:
        bmi_data = calculate_bmi(profile.weight_kg, profile.height_cm)
        profile.bmi = bmi_data["bmi"]
        profile.bmi_category = bmi_data["category"]

    # Update blood group on User
    if data.blood_group:
        current_user.blood_group = data.blood_group

    db.commit()
    db.refresh(profile)
    return {"message": "Profile updated successfully", "bmi": profile.bmi, "bmi_category": profile.bmi_category}


@router.post("/health-log")
def log_health(
    data: HealthLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """POST /api/users/health-log — Log daily health metrics"""
    # Simple health score algorithm
    score = 50   # base
    if data.steps:
        score += min(data.steps / 10000 * 20, 20)    # max +20 for steps
    if data.water_ml:
        score += min(data.water_ml / 2000 * 15, 15)  # max +15 for water
    if data.heart_rate and 60 <= data.heart_rate <= 100:
        score += 10                                    # +10 for normal heart rate
    if data.sleep_hours and 7 <= data.sleep_hours <= 9:
        score += 10                                    # +10 for good sleep

    log = HealthLog(
        user_id      = current_user.id,
        steps        = data.steps,
        water_ml     = data.water_ml,
        heart_rate   = data.heart_rate,
        calories_in  = data.calories_in,
        calories_out = data.calories_out,
        sleep_hours  = data.sleep_hours,
        mood         = data.mood,
        health_score = min(int(score), 100)
    )
    db.add(log)
    db.commit()
    return {"message": "Health log saved", "health_score": log.health_score}


@router.get("/health-history")
def get_health_history(
    limit: int = 7,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """GET /api/users/health-history?limit=7 — Last N days of health data"""
    logs = (
        db.query(HealthLog)
        .filter(HealthLog.user_id == current_user.id)
        .order_by(HealthLog.date.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "date":         l.date,
            "steps":        l.steps,
            "water_ml":     l.water_ml,
            "heart_rate":   l.heart_rate,
            "calories_in":  l.calories_in,
            "sleep_hours":  l.sleep_hours,
            "mood":         l.mood,
            "health_score": l.health_score
        }
        for l in logs
    ]
