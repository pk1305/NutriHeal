"""
routers/diet.py — AI Diet Planner Engine
Generates personalized meal plans based on BMI, conditions, and goals
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from database import get_db
from models.user_model import User, UserProfile
from models.all_models import DietPlan, FoodLog
from routers.auth import get_current_user

router = APIRouter()


# ── Meal Database (rule-based diet engine) ───────────────────
# Each food item: { name, calories, protein, carbs, fat, tags }
FOOD_DB = {
    "breakfast": [
        {"name": "Oats Porridge",          "cal": 250, "p": 8,  "c": 45, "f": 5,  "tags": ["diabetic_safe", "weight_loss", "veg"]},
        {"name": "Poha",                   "cal": 220, "p": 4,  "c": 43, "f": 3,  "tags": ["light", "veg", "indian"]},
        {"name": "Moong Dal Cheela",       "cal": 200, "p": 12, "c": 26, "f": 4,  "tags": ["high_protein", "diabetic_safe", "veg"]},
        {"name": "Whole Wheat Toast + Egg","cal": 280, "p": 14, "c": 30, "f": 9,  "tags": ["high_protein", "weight_loss"]},
        {"name": "Idli + Sambar (3 pcs)",  "cal": 230, "p": 7,  "c": 44, "f": 2,  "tags": ["low_fat", "veg", "south_indian"]},
        {"name": "Banana + Peanut Butter", "cal": 320, "p": 8,  "c": 48, "f": 12, "tags": ["muscle_gain", "quick"]},
        {"name": "Greek Yogurt + Berries", "cal": 180, "p": 15, "c": 20, "f": 4,  "tags": ["high_protein", "diabetic_safe"]},
    ],
    "lunch": [
        {"name": "Brown Rice + Dal Tadka + Salad",  "cal": 550, "p": 18, "c": 90, "f": 8,  "tags": ["veg", "balanced", "diabetic_safe"]},
        {"name": "Veggie Khichdi",                  "cal": 420, "p": 14, "c": 72, "f": 5,  "tags": ["easy_digest", "sick", "veg"]},
        {"name": "Chicken Rice Bowl",               "cal": 580, "p": 38, "c": 68, "f": 10, "tags": ["muscle_gain", "high_protein"]},
        {"name": "Roti + Paneer Sabzi + Raita",     "cal": 500, "p": 20, "c": 65, "f": 16, "tags": ["veg", "balanced", "indian"]},
        {"name": "Quinoa Salad + Greek Yogurt",     "cal": 380, "p": 18, "c": 48, "f": 11, "tags": ["weight_loss", "diabetic_safe"]},
        {"name": "Grilled Fish + Steamed Veggies",  "cal": 400, "p": 40, "c": 20, "f": 12, "tags": ["cardiac_safe", "diabetic_safe", "weight_loss"]},
    ],
    "snack": [
        {"name": "Mixed Nuts (30g)",     "cal": 180, "p": 5,  "c": 7,  "f": 15, "tags": ["quick", "diabetic_safe"]},
        {"name": "Sprouts Chaat",        "cal": 120, "p": 8,  "c": 18, "f": 1,  "tags": ["high_protein", "veg", "light"]},
        {"name": "Fruit Salad (1 bowl)", "cal": 100, "p": 1,  "c": 25, "f": 0,  "tags": ["light", "veg"]},
        {"name": "Masala Chai (no sugar)","cal": 40,  "p": 2,  "c": 5,  "f": 1,  "tags": ["light", "indian"]},
        {"name": "Boiled Egg x2",        "cal": 140, "p": 12, "c": 1,  "f": 9,  "tags": ["high_protein", "weight_loss"]},
        {"name": "Rice Cakes + Hummus",  "cal": 150, "p": 6,  "c": 22, "f": 5,  "tags": ["light", "diabetic_safe"]},
    ],
    "dinner": [
        {"name": "Palak Paneer + 2 Rotis",          "cal": 520, "p": 22, "c": 58, "f": 18, "tags": ["veg", "balanced", "indian"]},
        {"name": "Grilled Chicken + Veggies + Quinoa","cal": 450, "p": 42, "c": 38, "f": 12, "tags": ["muscle_gain", "diabetic_safe"]},
        {"name": "Dalia (Broken Wheat) Khichdi",    "cal": 350, "p": 11, "c": 60, "f": 6,  "tags": ["light", "weight_loss", "diabetic_safe"]},
        {"name": "Lentil Soup + Whole Wheat Bread",  "cal": 380, "p": 18, "c": 56, "f": 6,  "tags": ["cardiac_safe", "weight_loss"]},
        {"name": "Egg Curry + 1 Roti",              "cal": 400, "p": 20, "c": 40, "f": 16, "tags": ["balanced", "indian"]},
        {"name": "Tofu Stir Fry + Brown Rice",      "cal": 380, "p": 18, "c": 52, "f": 10, "tags": ["veg", "high_protein", "weight_loss"]},
    ]
}


def get_calorie_target(bmi: float, goal: str, gender: str = "female") -> int:
    """Simple TDEE estimation based on BMI and goal"""
    # Base metabolic rate estimate
    base = 1600 if gender == "female" else 1900

    # Adjust for BMI
    if bmi < 18.5:
        base += 200
    elif bmi > 27:
        base -= 200

    # Adjust for goal
    if goal == "lose_weight":
        return base - 300
    elif goal == "build_muscle":
        return base + 300
    else:
        return base


def filter_foods(foods: list, conditions: list, tags_required: list = None) -> list:
    """Filter food items based on health conditions"""
    avoid_tags = []
    require_tags = tags_required or []

    for condition in (conditions or []):
        c = condition.lower()
        if "diabet" in c:
            require_tags.append("diabetic_safe")
        if "cardiac" in c or "heart" in c:
            require_tags.append("cardiac_safe")
        if "weight" in c or "obese" in c:
            require_tags.append("weight_loss")

    if require_tags:
        foods = [f for f in foods if any(t in f["tags"] for t in require_tags)]

    return foods if foods else foods[:3]  # fallback: return original if filtering eliminates all


def generate_meal_plan(profile: UserProfile, explicit_disease: str = None) -> dict:
    """
    AI Diet Engine: picks optimal meals per category based on user profile
    """
    bmi = profile.bmi or 22.0
    goal = profile.goal or "maintain"
    conditions = [explicit_disease] if explicit_disease else (profile.conditions or [])
    gender = profile.gender or "female"
    calorie_target = get_calorie_target(bmi, goal, gender)

    # Select meals for each slot
    breakfast_options = filter_foods(FOOD_DB["breakfast"], conditions)
    lunch_options = filter_foods(FOOD_DB["lunch"], conditions)
    snack_options = filter_foods(FOOD_DB["snack"], conditions)
    dinner_options = filter_foods(FOOD_DB["dinner"], conditions)

    # Pick top options (simple: just take first 1 for now; can use scoring in future)
    import random
    breakfast = random.choice(breakfast_options)
    lunch     = random.choice(lunch_options)
    snack     = random.choice(snack_options)
    dinner    = random.choice(dinner_options)

    total_calories = breakfast["cal"] + lunch["cal"] + snack["cal"] + dinner["cal"]

    meals = {
        "breakfast": {"time": "7:30 AM",  "meal": breakfast, "status": "upcoming"},
        "lunch":     {"time": "1:00 PM",  "meal": lunch,     "status": "upcoming"},
        "snack":     {"time": "4:30 PM",  "meal": snack,     "status": "upcoming"},
        "dinner":    {"time": "8:00 PM",  "meal": dinner,    "status": "upcoming"},
    }

    return {
        "calorie_target": calorie_target,
        "total_planned_calories": total_calories,
        "calorie_difference": calorie_target - total_calories,
        "meals": meals,
        "goal": goal,
        "notes": get_diet_notes(conditions, bmi)
    }


def get_diet_notes(conditions: list, bmi: float) -> list:
    notes = ["Drink at least 8 glasses of water daily.", "Eat slowly and mindfully."]
    for c in (conditions or []):
        if "diabet" in c.lower():
            notes.append("Avoid refined sugars and white rice. Choose complex carbs.")
        if "cardiac" in c.lower():
            notes.append("Limit salt to <2g/day. Avoid deep fried foods.")
    if bmi > 27:
        notes.append("Consider a 15-min walk after each meal to aid digestion.")
    return notes


# ── Schemas ───────────────────────────────────────────────────

class FoodLogCreate(BaseModel):
    food_name:  str
    meal_type:  Optional[str] = "snack"
    calories:   Optional[int] = None
    protein_g:  Optional[float] = None
    carbs_g:    Optional[float] = None
    fat_g:      Optional[float] = None


# ── Routes ────────────────────────────────────────────────────

@router.get("/plan")
def get_diet_plan(
    disease: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    GET /api/diet/plan
    Returns today's personalized meal plan based on user profile
    """
    profile = current_user.profile
    if not profile:
        # Auto-create a default profile so user can still get a plan
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)

    # Check if plan exists for today (If 'disease' query passed, always overwrite and generate fresh)
    if not disease:
        today = datetime.utcnow().date()
        existing = next(
            (p for p in current_user.diet_plans
             if p.plan_date.date() == today and p.is_active),
            None
        )

        if existing:
            return {"plan_id": existing.id, "plan": existing.meals, "from_cache": True}

    # Generate new plan explicitly handling disease
    plan_data = generate_meal_plan(profile, explicit_disease=disease)

    plan = DietPlan(
        user_id        = current_user.id,
        goal           = profile.goal,
        total_calories = plan_data["calorie_target"],
        meals          = plan_data,
        generated_by   = "ai"
    )
    db.add(plan)
    db.commit()

    return {"plan_id": plan.id, "plan": plan_data, "from_cache": False}


@router.post("/food-log")
def log_food(
    data: FoodLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """POST /api/diet/food-log — Log a food item eaten"""
    entry = FoodLog(
        user_id   = current_user.id,
        food_name = data.food_name,
        meal_type = data.meal_type,
        calories  = data.calories,
        protein_g = data.protein_g,
        carbs_g   = data.carbs_g,
        fat_g     = data.fat_g,
        method    = "manual"
    )
    db.add(entry)
    db.commit()
    return {"message": "Food logged successfully", "id": entry.id}


@router.get("/food-log/today")
def today_food_log(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """GET /api/diet/food-log/today — What was eaten today"""
    today = datetime.utcnow().date()
    logs = [
        l for l in current_user.food_logs
        if l.logged_at.date() == today
    ]
    total_cals = sum(l.calories or 0 for l in logs)
    return {
        "total_calories_today": total_cals,
        "entries": [
            {"food_name": l.food_name, "meal_type": l.meal_type,
             "calories": l.calories, "logged_at": l.logged_at}
            for l in logs
        ]
    }
