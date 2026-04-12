"""
routers/medicines.py — Medicine Price Comparison System
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
import re

from database import get_db
from models.user_model import User
from models.all_models import Medicine, MedicinePrice
from routers.auth import get_current_user

router = APIRouter()


@router.get("/search")
def search_medicine(
    q:        str = Query(..., min_length=2, description="Medicine name to search"),
    category: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    GET /api/medicines/search?q=metformin&category=diabetes
    Search medicine database with price comparison
    """
    query = db.query(Medicine).filter(
        Medicine.name.ilike(f"%{q}%")
    )
    if category:
        query = query.filter(Medicine.category == category)

    medicines = query.limit(20).all()

    results = []
    for med in medicines:
        prices = sorted(med.prices, key=lambda p: p.price)
        best_price = prices[0] if prices else None
        results.append({
            "id":           med.id,
            "name":         med.name,
            "generic_name": med.generic_name,
            "category":     med.category,
            "form":         med.form,
            "strength":     med.strength,
            "requires_rx":  med.requires_rx,
            "best_price":   {"store": best_price.store_name, "price": best_price.price} if best_price else None,
            "prices":       [{"store": p.store_name, "price": p.price, "in_stock": p.in_stock} for p in prices],
        })

    return {"total": len(results), "medicines": results}


@router.get("/categories")
def get_categories(db: Session = Depends(get_db)):
    """GET /api/medicines/categories — All available categories"""
    cats = db.query(Medicine.category).distinct().all()
    return [c[0] for c in cats if c[0]]


@router.get("/{medicine_id}")
def get_medicine(
    medicine_id: int,
    db: Session = Depends(get_db)
):
    """GET /api/medicines/{id} — Medicine detail with all prices"""
    med = db.query(Medicine).filter(Medicine.id == medicine_id).first()
    if not med:
        from fastapi import HTTPException
        raise HTTPException(404, "Medicine not found.")
    return {
        "id": med.id, "name": med.name, "generic_name": med.generic_name,
        "category": med.category, "description": med.description,
        "requires_rx": med.requires_rx,
        "prices": [{"store": p.store_name, "price": p.price,
                    "pack_size": p.pack_size, "in_stock": p.in_stock} for p in med.prices]
    }


class SeedData(BaseModel):
    """Admin endpoint to seed medicine data"""
    pass


@router.post("/seed", include_in_schema=False)
def seed_medicines(db: Session = Depends(get_db)):
    """
    POST /api/medicines/seed (internal use only — called once at setup)
    Seeds the database with sample medicine data
    """
    medicines_data = [
        {
            "name": "Metformin 500mg", "generic_name": "Metformin HCl",
            "category": "diabetes", "form": "tablet", "strength": "500mg",
            "requires_rx": True, "description": "First-line treatment for Type 2 diabetes",
            "prices": [
                {"store_name": "MedPlus",   "price": 42,  "pack_size": "Strip of 10", "in_stock": True},
                {"store_name": "1mg",        "price": 35,  "pack_size": "Strip of 10", "in_stock": True},
                {"store_name": "PharmEasy",  "price": 39,  "pack_size": "Strip of 10", "in_stock": True},
            ]
        },
        {
            "name": "Vitamin D3 60K IU", "generic_name": "Cholecalciferol",
            "category": "vitamins", "form": "sachet", "strength": "60000 IU",
            "requires_rx": False, "description": "Weekly supplement for Vitamin D deficiency",
            "prices": [
                {"store_name": "MedPlus",  "price": 180, "pack_size": "Sachet × 4", "in_stock": True},
                {"store_name": "1mg",       "price": 148, "pack_size": "Sachet × 4", "in_stock": True},
                {"store_name": "PharmEasy", "price": 162, "pack_size": "Sachet × 4", "in_stock": True},
            ]
        },
        {
            "name": "Paracetamol 650mg", "generic_name": "Acetaminophen",
            "category": "pain", "form": "tablet", "strength": "650mg",
            "requires_rx": False, "description": "Common pain reliever and fever reducer",
            "prices": [
                {"store_name": "MedPlus",  "price": 22, "pack_size": "Strip of 10", "in_stock": True},
                {"store_name": "1mg",       "price": 26, "pack_size": "Strip of 10", "in_stock": True},
                {"store_name": "PharmEasy", "price": 24, "pack_size": "Strip of 10", "in_stock": True},
            ]
        },
        {
            "name": "Atorvastatin 10mg", "generic_name": "Atorvastatin Calcium",
            "category": "cardiac", "form": "tablet", "strength": "10mg",
            "requires_rx": True, "description": "Statin for cholesterol management",
            "prices": [
                {"store_name": "MedPlus",  "price": 68, "pack_size": "Strip of 10", "in_stock": True},
                {"store_name": "1mg",       "price": 52, "pack_size": "Strip of 10", "in_stock": True},
                {"store_name": "PharmEasy", "price": 61, "pack_size": "Strip of 10", "in_stock": False},
            ]
        },
    ]

    for m in medicines_data:
        prices = m.pop("prices")
        med = Medicine(**m)
        db.add(med)
        db.flush()
        for p in prices:
            med.prices.append(MedicinePrice(medicine_id=med.id, **p))

    db.commit()
    return {"message": f"Seeded {len(medicines_data)} medicines."}
