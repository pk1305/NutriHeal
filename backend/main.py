"""
NutriHeal Backend — main.py
FastAPI Entry Point
Run: uvicorn main:app --reload --port 8000
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

# ── IMPORTANT: Import all models first so SQLAlchemy can resolve all
#    ORM relationships (HealthReport, DietPlan, FoodLog, etc.) before
#    any router or dependency tries to use them. ──────────────────────
# Import all routers
from routers import auth, users, symptoms, reports, diet, emergency, medicines, food, chatbot, planner

# ── Startup Connectivity Check ──
import os
from database import engine
from sqlalchemy import text
print("\n[DATABASE] Testing connection to MySQL...")
try:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    print(f"[DATABASE] Success: Connected to {os.getenv('DB_NAME', 'nutriheal_db')}\n")
except Exception as e:
    print(f"\n[DATABASE] CRITICAL ERROR: Could not connect to database!")
    print(f"Error Details: {e}\n")
    print("Please ensure MySQL is running and credentials in .env are correct.\n")

app = FastAPI(
    title="NutriHeal API",
    description="Hospital at Home — AI-powered healthcare backend",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ── CORS ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # In prod: put your exact frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static files (uploaded reports) ──
import os
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# ── Register all routers ──
app.include_router(auth.router,      prefix="/api/auth",      tags=["Authentication"])
app.include_router(users.router,     prefix="/api/users",     tags=["User Profile"])
app.include_router(symptoms.router,  prefix="/api/symptoms",  tags=["Symptom Checker"])
app.include_router(reports.router,   prefix="/api/reports",   tags=["Health Reports"])
app.include_router(diet.router,      prefix="/api/diet",      tags=["Diet Planner"])
app.include_router(emergency.router, prefix="/api/emergency", tags=["Emergency"])
app.include_router(medicines.router, prefix="/api/medicines", tags=["Medicine Finder"])
app.include_router(food.router,      prefix="/api/food",      tags=["Food Scanner"])
app.include_router(chatbot.router,   prefix="/api/chat",      tags=["AI Chatbot"])
app.include_router(planner.router,   prefix="/api/planner",   tags=["Smart Planner"])
app.include_router(food.router)
app.include_router(emergency.router)
@app.get("/", tags=["Health Check"])
def root():
    return {"status": "ok", "message": "NutriHeal API — Hospital at Home 🏥", "version": "1.0.0"}

@app.get("/health", tags=["Health Check"])
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
