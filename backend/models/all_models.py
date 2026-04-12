"""
all_models.py — CONSOLIDATED MODEL FILE
Contains all Core (User), Health (Reports, Symptoms), and Diet models.
This consolidation ensures SQLAlchemy resolves all relationships correctly.
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, JSON, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import enum


# ═══════════════════════════════════════
# CORE MODELS (Moved from user_model.py)
# ═══════════════════════════════════════

class User(Base):
    """Core user table — registration & authentication"""
    __tablename__ = "users"

    id           = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name         = Column(String(100), nullable=False)
    email        = Column(String(150), unique=True, index=True, nullable=False)
    phone        = Column(String(20), nullable=True)
    password_hash = Column(String(255), nullable=False)   # bcrypt hash
    blood_group  = Column(String(5), nullable=True)       # A+, O-, etc.
    is_active    = Column(Boolean, default=True)
    created_at   = Column(DateTime(timezone=True), server_default=func.now())
    updated_at   = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    profile      = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete")
    health_logs  = relationship("HealthLog", back_populates="user", cascade="all, delete")
    reports      = relationship("HealthReport", back_populates="user", cascade="all, delete")
    diet_plans   = relationship("DietPlan", back_populates="user", cascade="all, delete")
    symptom_logs = relationship("SymptomLog", back_populates="user", cascade="all, delete")
    contacts     = relationship("EmergencyContact", back_populates="user", cascade="all, delete")
    food_logs    = relationship("FoodLog", back_populates="user", cascade="all, delete")
    planner_items = relationship("PlannerItem", back_populates="user", cascade="all, delete")


class UserProfile(Base):
    """Extended health profile (one-to-one with User)"""
    __tablename__ = "user_profiles"

    id           = Column(Integer, primary_key=True, autoincrement=True)
    user_id      = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    age          = Column(Integer, nullable=True)
    gender       = Column(String(10), nullable=True)      # male/female/other
    height_cm    = Column(Float, nullable=True)
    weight_kg    = Column(Float, nullable=True)
    bmi          = Column(Float, nullable=True)           # auto-calculated
    bmi_category = Column(String(30), nullable=True)      # Underweight/Normal/Overweight/Obese
    goal         = Column(String(50), nullable=True)      # lose_weight/gain_muscle/maintain
    conditions   = Column(JSON, nullable=True)            # ["diabetes", "hypertension"]
    allergies    = Column(JSON, nullable=True)            # ["gluten", "lactose"]
    location     = Column(String(200), nullable=True)     # Last known location string
    updated_at   = Column(DateTime(timezone=True), onupdate=func.now())

    user         = relationship("User", back_populates="profile")


class HealthLog(Base):
    """Daily health metric snapshots (steps, water, heart rate, etc.)"""
    __tablename__ = "health_logs"

    id            = Column(Integer, primary_key=True, autoincrement=True)
    user_id       = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    date          = Column(DateTime(timezone=True), server_default=func.now())
    steps         = Column(Integer, nullable=True)
    water_ml      = Column(Integer, nullable=True)
    heart_rate    = Column(Integer, nullable=True)
    calories_in   = Column(Integer, nullable=True)
    calories_out  = Column(Integer, nullable=True)
    sleep_hours   = Column(Float, nullable=True)
    mood          = Column(String(20), nullable=True)     # good/fair/poor
    health_score  = Column(Integer, nullable=True)        # 0-100 computed score

    user          = relationship("User", back_populates="health_logs")


class EmergencyContact(Base):
    """Emergency contacts per user"""
    __tablename__ = "emergency_contacts"

    id            = Column(Integer, primary_key=True, autoincrement=True)
    user_id       = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name          = Column(String(100), nullable=False)
    phone         = Column(String(20), nullable=False)
    relation      = Column(String(50), nullable=True)     # Mother, Doctor, etc.
    is_primary    = Column(Boolean, default=False)
    created_at    = Column(DateTime(timezone=True), server_default=func.now())

    user          = relationship("User", back_populates="contacts")


# ═══════════════════════════════════════
# HEALTH REPORTS
# ═══════════════════════════════════════

class ReportStatus(str, enum.Enum):
    PENDING   = "pending"
    ANALYZED  = "analyzed"
    FAILED    = "failed"


class HealthReport(Base):
    __tablename__ = "health_reports"

    id           = Column(Integer, primary_key=True, autoincrement=True)
    user_id      = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    file_name    = Column(String(255), nullable=False)
    file_path    = Column(String(500), nullable=False)       # stored path
    file_type    = Column(String(20), nullable=True)         # pdf / jpg / png
    report_type  = Column(String(100), nullable=True)        # "Blood Panel", "X-Ray", etc.
    status       = Column(Enum(ReportStatus), default=ReportStatus.PENDING)
    raw_text     = Column(Text, nullable=True)               # OCR extracted text
    analysis     = Column(JSON, nullable=True)               # Structured AI analysis result
    uploaded_at  = Column(DateTime(timezone=True), server_default=func.now())
    analyzed_at  = Column(DateTime(timezone=True), nullable=True)

    user         = relationship("User", back_populates="reports")
    results      = relationship("ReportResult", back_populates="report", cascade="all, delete")


class ReportResult(Base):
    """Individual biomarker results from a report"""
    __tablename__ = "report_results"

    id              = Column(Integer, primary_key=True, autoincrement=True)
    report_id       = Column(Integer, ForeignKey("health_reports.id", ondelete="CASCADE"), index=True)
    biomarker_name  = Column(String(100), nullable=False)
    value           = Column(Float, nullable=True)
    unit            = Column(String(30), nullable=True)
    normal_min      = Column(Float, nullable=True)
    normal_max      = Column(Float, nullable=True)
    status          = Column(String(20), nullable=True)    # normal / high / low / critical
    recommendation  = Column(Text, nullable=True)

    report          = relationship("HealthReport", back_populates="results")


# ═══════════════════════════════════════
# SYMPTOM LOGS
# ═══════════════════════════════════════

class SymptomLog(Base):
    __tablename__ = "symptom_logs"

    id               = Column(Integer, primary_key=True, autoincrement=True)
    user_id          = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    symptoms         = Column(JSON, nullable=False)       # ["headache", "fever"]
    severity         = Column(Integer, nullable=True)     # 1-10
    duration_hours   = Column(Integer, nullable=True)
    additional_notes = Column(Text, nullable=True)
    ai_assessment    = Column(JSON, nullable=True)        # { diseases: [...], confidence: [...], next_steps: [...] }
    logged_at        = Column(DateTime(timezone=True), server_default=func.now())

    user             = relationship("User", back_populates="symptom_logs")


# ═══════════════════════════════════════
# DIET PLAN
# ═══════════════════════════════════════

class DietPlan(Base):
    __tablename__ = "diet_plans"

    id             = Column(Integer, primary_key=True, autoincrement=True)
    user_id        = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    plan_date      = Column(DateTime(timezone=True), server_default=func.now())
    goal           = Column(String(50), nullable=True)        # lose_weight, maintain, build_muscle
    total_calories = Column(Integer, nullable=True)
    meals          = Column(JSON, nullable=False)             # Full meal plan JSON
    generated_by   = Column(String(30), default="ai")        # ai / manual
    is_active      = Column(Boolean, default=True)
    notes          = Column(Text, nullable=True)

    user           = relationship("User", back_populates="diet_plans")


class FoodLog(Base):
    """Log of food items eaten by user (for calorie tracking)"""
    __tablename__ = "food_logs"

    id           = Column(Integer, primary_key=True, autoincrement=True)
    user_id      = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    food_name    = Column(String(150), nullable=False)
    meal_type    = Column(String(30), nullable=True)     # breakfast/lunch/dinner/snack
    calories     = Column(Integer, nullable=True)
    protein_g    = Column(Float, nullable=True)
    carbs_g      = Column(Float, nullable=True)
    fat_g        = Column(Float, nullable=True)
    fiber_g      = Column(Float, nullable=True)
    image_path   = Column(String(500), nullable=True)   # if scanned via camera
    method       = Column(String(20), default="manual") # manual / scan / voice
    logged_at    = Column(DateTime(timezone=True), server_default=func.now())

    user         = relationship("User", back_populates="food_logs")


# ═══════════════════════════════════════
# MEDICINES
# ═══════════════════════════════════════

class Medicine(Base):
    __tablename__ = "medicines"

    id           = Column(Integer, primary_key=True, autoincrement=True)
    name         = Column(String(200), nullable=False, index=True)
    generic_name = Column(String(200), nullable=True)
    category     = Column(String(50), nullable=True)      # diabetes/cardiac/vitamins/pain
    form         = Column(String(50), nullable=True)      # tablet/syrup/capsule/injection
    strength     = Column(String(50), nullable=True)      # "500mg", "10ml"
    requires_rx  = Column(Boolean, default=False)         # prescription required?
    description  = Column(Text, nullable=True)
    created_at   = Column(DateTime(timezone=True), server_default=func.now())

    prices       = relationship("MedicinePrice", back_populates="medicine", cascade="all, delete")


class MedicinePrice(Base):
    """Price from each pharmacy/store"""
    __tablename__ = "medicine_prices"

    id           = Column(Integer, primary_key=True, autoincrement=True)
    medicine_id  = Column(Integer, ForeignKey("medicines.id", ondelete="CASCADE"), index=True)
    store_name   = Column(String(100), nullable=False)    # "1mg", "MedPlus", "PharmEasy"
    price        = Column(Float, nullable=False)
    pack_size    = Column(String(50), nullable=True)      # "Strip of 10"
    in_stock     = Column(Boolean, default=True)
    store_url    = Column(String(500), nullable=True)
    updated_at   = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    medicine     = relationship("Medicine", back_populates="prices")


# ═══════════════════════════════════════
# SMART PLANNER
# ═══════════════════════════════════════

class PlannerItem(Base):
    """Scheduled tasks: meals, medicines, exercises"""
    __tablename__ = "planner_items"

    id            = Column(Integer, primary_key=True, autoincrement=True)
    user_id       = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    type          = Column(String(30), nullable=False)    # meal / medicine / exercise
    title         = Column(String(200), nullable=False)
    description   = Column(Text, nullable=True)
    scheduled_at  = Column(DateTime(timezone=True), nullable=False)
    is_completed  = Column(Boolean, default=False)
    completed_at  = Column(DateTime(timezone=True), nullable=True)
    reminder_sent = Column(Boolean, default=False)
    extra_data    = Column(JSON, nullable=True)           # extra info (dosage, reps, etc.)

    user          = relationship("User", back_populates="planner_items")
