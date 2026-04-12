"""
routers/symptoms.py — AI Symptom Checker Engine
Uses rule-based logic with confidence scoring
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional

from database import get_db
from models.user_model import User
from models.all_models import SymptomLog
from routers.auth import get_current_user

router = APIRouter()


# ── Symptom-Disease Rule Engine ───────────────────────────────
#
# DESIGN: Each disease has a list of associated symptoms.
# Confidence = (matched symptoms / total disease symptoms) * 100
# Beginner-friendly alternative to ML models.
# Can later be replaced with scikit-learn classifier.

DISEASE_RULES = {
    "Common Cold": {
        "symptoms": ["runny nose", "sore throat", "cough", "sneezing", "mild fever", "congestion"],
        "min_match": 2,
        "next_steps": ["Rest and drink fluids", "OTC antihistamines if needed", "Consult doctor if >5 days"],
        "urgency": "low"
    },
    "Influenza (Flu)": {
        "symptoms": ["high fever", "fever", "body ache", "chills", "fatigue", "cough", "headache"],
        "min_match": 3,
        "next_steps": ["Bed rest for 5-7 days", "Plenty of fluids", "Paracetamol for fever", "See doctor if breathing difficulty"],
        "urgency": "medium"
    },
    "Migraine": {
        "symptoms": ["headache", "nausea", "light sensitivity", "throbbing pain", "vomiting", "dizziness"],
        "min_match": 2,
        "next_steps": ["Rest in dark quiet room", "Pain relievers (Sumatriptan if prescribed)", "Identify triggers"],
        "urgency": "medium"
    },
    "Gastroenteritis": {
        "symptoms": ["stomach pain", "nausea", "vomiting", "diarrhea", "cramping", "fever"],
        "min_match": 2,
        "next_steps": ["ORS (oral rehydration solution)", "BRAT diet", "Avoid dairy for 24-48 hrs", "Doctor if >48 hrs"],
        "urgency": "medium"
    },
    "Hypertension Risk": {
        "symptoms": ["headache", "dizziness", "blurred vision", "chest pain", "shortness of breath"],
        "min_match": 2,
        "next_steps": ["Check blood pressure immediately", "Reduce salt intake", "See cardiologist", "Emergency if chest pain severe"],
        "urgency": "high"
    },
    "Diabetes Symptoms": {
        "symptoms": ["excessive thirst", "frequent urination", "fatigue", "blurred vision", "slow healing cuts", "weight loss"],
        "min_match": 2,
        "next_steps": ["Fasting blood glucose test", "HbA1c test", "See endocrinologist", "Reduce sugar intake now"],
        "urgency": "high"
    },
    "Anemia": {
        "symptoms": ["fatigue", "pale skin", "shortness of breath", "dizziness", "cold hands", "brittle nails"],
        "min_match": 2,
        "next_steps": ["CBC blood test", "Iron-rich foods (spinach, lentils)", "Iron supplements if prescribed"],
        "urgency": "medium"
    },
    "Anxiety / Stress": {
        "symptoms": ["palpitations", "chest tightness", "shortness of breath", "sweating", "trembling", "dizziness", "nausea"],
        "min_match": 2,
        "next_steps": ["Deep breathing exercises", "Reduce caffeine", "Talk to a mental health professional", "Yoga / meditation"],
        "urgency": "low"
    },
    "Viral Fever": {
        "symptoms": ["fever", "body ache", "fatigue", "loss of appetite", "headache", "mild cough"],
        "min_match": 2,
        "next_steps": ["Paracetamol 500mg every 6hrs", "Fluid intake 3L/day", "Doctor if >102°F or >3 days"],
        "urgency": "medium"
    },
}

# Symptom normalizations (handle different phrasings)
SYMPTOM_ALIASES = {
    "headache":          ["head ache", "head pain", "migraine"],
    "fever":             ["high temperature", "temperature", "pyrexia", "hot"],
    "fatigue":           ["tired", "weakness", "exhaustion", "lethargy"],
    "cough":             ["coughing", "dry cough", "wet cough"],
    "nausea":            ["feeling sick", "queasy"],
    "stomach pain":      ["abdominal pain", "tummy pain", "belly pain", "cramps"],
    "sore throat":       ["throat pain", "throat ache"],
    "dizziness":         ["dizzy", "lightheaded", "vertigo"],
    "body ache":         ["muscle pain", "myalgia", "body pain"],
    "shortness of breath": ["difficulty breathing", "breathless", "can't breathe"],
}


def normalize_symptoms(input_symptoms: List[str]) -> List[str]:
    """Convert user symptoms to canonical form"""
    normalized = []
    for s in input_symptoms:
        s_lower = s.lower().strip()
        matched = False
        for canonical, aliases in SYMPTOM_ALIASES.items():
            if s_lower == canonical or s_lower in aliases:
                normalized.append(canonical)
                matched = True
                break
        if not matched:
            normalized.append(s_lower)
    return list(set(normalized))  # deduplicate


def run_symptom_engine(symptoms: List[str], severity: int, duration_hours: int) -> dict:
    """
    Core rule-based AI engine.
    Returns: list of possible diseases with confidence + recommendations
    """
    norm_symptoms = normalize_symptoms(symptoms)
    results = []

    for disease, rule in DISEASE_RULES.items():
        disease_symptoms = rule["symptoms"]
        matches = [s for s in norm_symptoms if s in disease_symptoms]
        match_count = len(matches)

        if match_count >= rule["min_match"]:
            confidence = round((match_count / len(disease_symptoms)) * 100, 1)
            # Boost confidence for severity
            if severity >= 7:
                confidence = min(confidence + 10, 99)
            # Boost for longer duration
            if duration_hours > 48:
                confidence = min(confidence + 5, 99)

            results.append({
                "disease":    disease,
                "confidence": confidence,
                "matched_symptoms": matches,
                "urgency":    rule["urgency"],
                "next_steps": rule["next_steps"]
            })

    # Sort by confidence descending
    results.sort(key=lambda x: x["confidence"], reverse=True)
    top_results = results[:3]  # Return top 3

    # Overall urgency
    overall_urgency = "low"
    if any(r["urgency"] == "high" for r in top_results):
        overall_urgency = "high"
    elif any(r["urgency"] == "medium" for r in top_results):
        overall_urgency = "medium"

    return {
        "possible_conditions": top_results,
        "overall_urgency": overall_urgency,
        "general_advice": get_general_advice(overall_urgency, severity),
        "see_doctor_immediately": overall_urgency == "high" or severity >= 8,
    }


def get_general_advice(urgency: str, severity: int) -> str:
    if urgency == "high" or severity >= 8:
        return "⚠️ Your symptoms suggest a potentially serious condition. Please visit a doctor or hospital IMMEDIATELY."
    elif urgency == "medium":
        return "🟡 Monitor your symptoms. If they worsen or persist beyond 48 hours, see a doctor."
    else:
        return "🟢 Your symptoms appear mild. Rest, stay hydrated, and monitor. Consult a doctor if needed."


# ── Schemas ───────────────────────────────────────────────────

class SymptomInput(BaseModel):
    symptoms:         List[str]
    severity:         int = 5         # 1-10 scale
    duration_hours:   int = 24
    additional_notes: Optional[str] = None


# ── Routes ────────────────────────────────────────────────────

@router.post("/analyze")
def analyze_symptoms(
    data: SymptomInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    POST /api/symptoms/analyze
    Input symptoms → AI rule engine → possible diseases + next steps
    """
    if not data.symptoms:
        raise HTTPException(400, "At least one symptom is required.")
    if not 1 <= data.severity <= 10:
        raise HTTPException(400, "Severity must be between 1 and 10.")

    assessment = run_symptom_engine(data.symptoms, data.severity, data.duration_hours)

    # Save to DB
    log = SymptomLog(
        user_id          = current_user.id,
        symptoms         = data.symptoms,
        severity         = data.severity,
        duration_hours   = data.duration_hours,
        additional_notes = data.additional_notes,
        ai_assessment    = assessment
    )
    db.add(log)
    db.commit()

    return {
        "log_id":     log.id,
        "assessment": assessment
    }


@router.get("/history")
def symptom_history(
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """GET /api/symptoms/history — Past symptom logs"""
    logs = (
        db.query(SymptomLog)
        .filter(SymptomLog.user_id == current_user.id)
        .order_by(SymptomLog.logged_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id":          l.id,
            "symptoms":    l.symptoms,
            "severity":    l.severity,
            "assessment":  l.ai_assessment,
            "logged_at":   l.logged_at
        }
        for l in logs
    ]
