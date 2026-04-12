"""
routers/chatbot.py — AI Chatbot with Context-Aware Responses
routers/planner.py — Smart Planner for Meals, Medicines & Exercises
"""

# ══════════════════════════════════════════════════════════════════
# CHATBOT ROUTER
# ══════════════════════════════════════════════════════════════════

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta

from database import get_db
from models.user_model import User
from models.all_models import PlannerItem
from routers.auth import get_current_user

router = APIRouter()

# ── Intent + Response Rules ──────────────────────────────────
# Beginner-friendly rule-based NLP. Zero external dependencies.
# Production upgrade: OpenAI GPT-4 / Gemini API / local LLM

INTENT_RULES = {
    "greeting": {
        "keywords": ["hi", "hello", "hey", "good morning", "good evening", "namaste"],
        "responses": [
            "Hello! 👋 I'm your NutriHeal health assistant. How can I help you today?",
            "Hi there! I'm here to help you with your health questions. What's on your mind?",
        ]
    },
    "bmi_question": {
        "keywords": ["bmi", "body mass", "weight check", "am i overweight", "am i obese"],
        "responses": [
            "Your BMI tells you if your weight is healthy. Go to your Profile page and I'll calculate it for you! "
            "BMI = weight(kg) / height(m)². Normal range: 18.5–24.9.",
        ]
    },
    "diet_question": {
        "keywords": ["diet", "food", "eat", "meal", "calories", "nutrition", "healthy eating", "what to eat"],
        "responses": [
            "🥗 Visit the Diet Planner to see your personalized meal plan! "
            "It's built based on your BMI, health conditions, and goals. "
            "Tip: Drink 8 glasses of water daily and avoid processed foods.",
            "Good nutrition is the foundation of health! Check your Diet Plan for today's recommended meals. "
            "Some universal tips: more fiber, less sugar, and stay hydrated!",
        ]
    },
    "symptom_question": {
        "keywords": ["symptom", "sick", "pain", "fever", "cough", "headache", "feeling unwell", "not well"],
        "responses": [
            "⚠️ If you're feeling unwell, use the Symptom Checker for AI-guided assessment. "
            "Remember: this is not a medical diagnosis. Always consult a real doctor for serious concerns.",
        ]
    },
    "emergency": {
        "keywords": ["emergency", "urgent", "help", "sos", "ambulance", "hospital", "critical", "dying"],
        "responses": [
            "🚨 If this is an emergency, please go to the EMERGENCY screen immediately and press the SOS button! "
            "Or call 108 (Ambulance) or 100 (Police) right now.",
        ]
    },
    "medicine_question": {
        "keywords": ["medicine", "tablet", "drug", "pharmacy", "prescription", "dosage", "medication"],
        "responses": [
            "💊 Use the Medicine Finder to search for medications and compare prices across pharmacies. "
            "Always consult your doctor before starting or changing any medication.",
        ]
    },
    "sleep_question": {
        "keywords": ["sleep", "insomnia", "tired", "rest", "sleeping"],
        "responses": [
            "😴 Good sleep (7-9 hours) is essential for health! Tips:\n"
            "• Keep a consistent sleep schedule\n"
            "• Avoid screens 30 min before bed\n"
            "• Keep your room cool and dark\n"
            "• Avoid caffeine after 3 PM"
        ]
    },
    "stress_question": {
        "keywords": ["stress", "anxiety", "mental health", "depression", "worried", "panic"],
        "responses": [
            "🧘 Mental health is just as important as physical health! Try:\n"
            "• 5-minute deep breathing (inhale 4s, hold 4s, exhale 6s)\n"
            "• Short walks outside\n"
            "• Journaling your thoughts\n"
            "Please consider speaking to a mental health professional if feelings persist."
        ]
    },
    "water_question": {
        "keywords": ["water", "hydration", "drink", "dehydrated"],
        "responses": [
            "💧 Aim for 2-3 liters of water per day! Tips to stay hydrated:\n"
            "• Drink a glass of water first thing in the morning\n"
            "• Keep a water bottle at your desk\n"
            "• Set hourly reminders to drink water"
        ]
    },
    "exercise_question": {
        "keywords": ["exercise", "workout", "yoga", "walk", "gym", "fitness", "running"],
        "responses": [
            "🏃 Regular exercise is medicine! For beginners:\n"
            "• Start with 30-minute walks daily\n"
            "• Yoga is great for flexibility and mental health\n"
            "• Aim for 150 minutes of moderate activity per week\n"
            "Check the Smart Planner to schedule your exercise routine."
        ]
    },
    "thanks": {
        "keywords": ["thank", "thanks", "great", "awesome", "perfect", "helpful"],
        "responses": [
            "You're welcome! 😊 Stay healthy, Pooja! Is there anything else I can help with?",
            "Happy to help! 💙 Remember, small healthy habits every day make a big difference!",
        ]
    },
}

FALLBACK_RESPONSES = [
    "I'm not sure I understood that. Could you try rephrasing, or use the specific screens for Symptoms, Diet, or Reports?",
    "Hmm, I'm still learning! Try asking about diet, symptoms, medicines, sleep, or exercise. 🤔",
    "I couldn't find a match for that query. Head to the relevant section of the app, or type 'help' for a list of topics!",
]

HELP_RESPONSE = """
Here's what I can help you with:
• 🥗 **Diet** — Ask about food, calories, or meal plans
• 🤒 **Symptoms** — Describe symptoms for AI assessment  
• 💊 **Medicines** — Find and compare medicine prices
• 🚨 **Emergency** — Get SOS help instantly
• 😴 **Sleep** — Tips for better sleep
• 🧘 **Stress** — Mental wellness advice
• 💧 **Water** — Hydration reminders
• 🏃 **Exercise** — Fitness routines
"""

import random


def get_ai_response(user_message: str, user_name: str = "there") -> str:
    """
    Intent detection + response selection.
    Returns the most relevant canned response.
    """
    msg = user_message.lower().strip()

    # Special case: help
    if msg in ["help", "commands", "what can you do", "?", "options"]:
        return HELP_RESPONSE

    # Intent matching
    for intent, config in INTENT_RULES.items():
        if any(kw in msg for kw in config["keywords"]):
            response = random.choice(config["responses"])
            # Personalize
            return response.replace("there", user_name)

    # Fallback
    return random.choice(FALLBACK_RESPONSES)


# ── Schemas ──────────────────────────────────────────────────

class ChatMessage(BaseModel):
    message: str
    context: Optional[str] = None   # optional: "diet", "symptoms", "emergency"


class ChatResponse(BaseModel):
    reply:          str
    intent:         Optional[str]
    timestamp:      str
    suggested_action: Optional[str]


# ── Routes ───────────────────────────────────────────────────

chatbot_router = APIRouter()

@chatbot_router.post("/message", response_model=ChatResponse)
def chat(
    data: ChatMessage,
    current_user: User = Depends(get_current_user)
):
    """
    POST /api/chat/message
    Send a message to the AI chatbot and receive a response.
    """
    if not data.message.strip():
        raise HTTPException(400, "Message cannot be empty.")

    reply = get_ai_response(data.message, current_user.name.split()[0])

    # Detect intent for suggested action
    msg = data.message.lower()
    suggested = None
    if any(k in msg for k in ["symptom", "sick", "pain", "fever"]):
        suggested = "symptom_checker"
    elif any(k in msg for k in ["diet", "eat", "food", "meal"]):
        suggested = "diet_planner"
    elif any(k in msg for k in ["emergency", "help", "sos"]):
        suggested = "emergency"
    elif any(k in msg for k in ["medicine", "drug", "tablet"]):
        suggested = "medicine_finder"

    return ChatResponse(
        reply=reply,
        intent=None,
        timestamp=datetime.utcnow().isoformat(),
        suggested_action=suggested
    )


# ══════════════════════════════════════════════════════════════════
# SMART PLANNER ROUTER
# ══════════════════════════════════════════════════════════════════

planner_router = APIRouter()


class PlannerCreate(BaseModel):
    type:        str          # meal / medicine / exercise
    title:       str
    description: Optional[str] = None
    scheduled_at: str         # ISO format: "2026-04-10T08:00:00"
    extra_data:  Optional[dict] = None


class PlannerUpdate(BaseModel):
    is_completed: bool


@planner_router.post("/")
def create_planner_item(
    data: PlannerCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """POST /api/planner/ — Schedule a new planner item"""
    try:
        scheduled = datetime.fromisoformat(data.scheduled_at)
    except ValueError:
        raise HTTPException(400, "Invalid date format. Use ISO 8601: 2026-04-10T08:00:00")

    item = PlannerItem(
        user_id      = current_user.id,
        type         = data.type,
        title        = data.title,
        description  = data.description,
        scheduled_at = scheduled,
        extra_data   = data.extra_data
    )
    db.add(item)
    db.commit()
    return {"message": "Planned successfully", "id": item.id, "scheduled_at": item.scheduled_at}


@planner_router.get("/today")
def get_today_plan(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """GET /api/planner/today — All items scheduled for today"""
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end   = today_start + timedelta(days=1)

    items = (
        db.query(PlannerItem)
        .filter(
            PlannerItem.user_id == current_user.id,
            PlannerItem.scheduled_at >= today_start,
            PlannerItem.scheduled_at < today_end
        )
        .order_by(PlannerItem.scheduled_at)
        .all()
    )

    return [
        {
            "id":           i.id,
            "type":         i.type,
            "title":        i.title,
            "description":  i.description,
            "scheduled_at": i.scheduled_at,
            "is_completed": i.is_completed,
            "extra_data":    i.extra_data
        }
        for i in items
    ]


@planner_router.patch("/{item_id}/complete")
def mark_complete(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """PATCH /api/planner/{id}/complete — Mark a planner item as done"""
    item = db.query(PlannerItem).filter(
        PlannerItem.id == item_id,
        PlannerItem.user_id == current_user.id
    ).first()
    if not item:
        raise HTTPException(404, "Planner item not found.")

    item.is_completed = True
    item.completed_at = datetime.utcnow()
    db.commit()
    return {"message": "Marked as complete!", "completed_at": item.completed_at}


@planner_router.delete("/{item_id}")
def delete_planner_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    item = db.query(PlannerItem).filter(
        PlannerItem.id == item_id,
        PlannerItem.user_id == current_user.id
    ).first()
    if not item:
        raise HTTPException(404, "Item not found.")
    db.delete(item)
    db.commit()
    return {"message": "Deleted"}
