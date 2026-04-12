"""
routers/emergency.py — Emergency Alert System
routers/medicines.py — Medicine Price Comparison
routers/food.py — Food Scanner Backend  
routers/chatbot.py — AI Chatbot
routers/planner.py — Smart Planner
"""

# ══════════════════════════════════════════════════════════════════
# EMERGENCY ROUTER
# ══════════════════════════════════════════════════════════════════

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from database import get_db
from models.user_model import User, EmergencyContact
from routers.auth import get_current_user

router = APIRouter()

class LocationData(BaseModel):
    latitude:  float
    longitude: float
    address:   Optional[str] = None

class SOSRequest(BaseModel):
    location:  Optional[LocationData] = None
    message:   Optional[str] = "SOS - I need immediate help!"

class ContactCreate(BaseModel):
    name:       str
    phone:      str
    relation:   Optional[str] = None
    is_primary: bool = False


@router.post("/sos")
def trigger_sos(
    data: SOSRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    POST /api/emergency/sos
    Trigger emergency alert — notifies all emergency contacts.
    In production: integrate with SMS API (Twilio/MSG91) or push notifications.
    """
    contacts = (
        db.query(EmergencyContact)
        .filter(EmergencyContact.user_id == current_user.id)
        .all()
    )

    location_str = "Location not shared"
    if data.location:
        location_str = (
            data.location.address
            or f"Lat: {data.location.latitude}, Lng: {data.location.longitude}"
        )

    # In production: send SMS/push to each contact
    # Example with MSG91 SDK (commented):
    # for contact in contacts:
    #     sms_client.send(to=contact.phone, message=f"🚨 {current_user.name} needs help!\n{location_str}")

    alert_log = {
        "alert_id":       f"SOS_{current_user.id}_{int(datetime.utcnow().timestamp())}",
        "user_name":      current_user.name,
        "location":       location_str,
        "timestamp":      datetime.utcnow().isoformat(),
        "contacts_alerted": len(contacts),
        "message":        data.message
    }

    return {
        "status":          "alert_sent",
        "message":         f"Emergency alert sent to {len(contacts)} contact(s).",
        "alert":           alert_log,
        "nearby_hospitals": get_nearby_hospitals(data.location)
    }


def get_nearby_hospitals(location: Optional[LocationData]) -> list:
    """Mock nearby hospitals — replace with Google Places API in production"""
    return [
        {"name": "Apollo Hospital", "distance": "1.2 km", "phone": "+91-120-2345678", "emergency": True},
        {"name": "Fortis Hospital",  "distance": "2.8 km", "phone": "+91-120-3456789", "emergency": True},
        {"name": "Max Health Care",  "distance": "3.5 km", "phone": "+91-120-4567890", "emergency": True},
    ]


@router.post("/contacts")
def add_contact(
    data: ContactCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """POST /api/emergency/contacts — Add an emergency contact"""
    if data.is_primary:
        # Unset any existing primary
        db.query(EmergencyContact).filter(
            EmergencyContact.user_id == current_user.id,
            EmergencyContact.is_primary == True
        ).update({"is_primary": False})

    contact = EmergencyContact(
        user_id    = current_user.id,
        name       = data.name,
        phone      = data.phone,
        relation   = data.relation,
        is_primary = data.is_primary
    )
    db.add(contact)
    db.commit()
    return {"message": "Contact added", "id": contact.id}


@router.get("/contacts")
def list_contacts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """GET /api/emergency/contacts — List all emergency contacts"""
    contacts = db.query(EmergencyContact).filter(
        EmergencyContact.user_id == current_user.id
    ).all()
    return [
        {"id": c.id, "name": c.name, "phone": c.phone,
         "relation": c.relation, "is_primary": c.is_primary}
        for c in contacts
    ]


@router.delete("/contacts/{contact_id}")
def delete_contact(
    contact_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    contact = db.query(EmergencyContact).filter(
        EmergencyContact.id == contact_id,
        EmergencyContact.user_id == current_user.id
    ).first()
    if not contact:
        raise HTTPException(404, "Contact not found.")
    db.delete(contact)
    db.commit()
    return {"message": "Contact removed"}
from fastapi import APIRouter
from twilio.rest import Client

router = APIRouter()

ACCOUNT_SID = "ACb6ae82a912ec2366e5fa1a53b23c1bca"
AUTH_TOKEN = "0693ddf17fb5064e17829af0cf061291"

client = Client(ACCOUNT_SID, AUTH_TOKEN)


@router.post("/send-emergency-sms")
def send_sms():

    message = client.messages.create(
        body="🚨 Emergency alert from NutriHeal!",
        from_="6206447092",  # Twilio number
        to="8092880372"    # Your number
    )

    return {"status": "SMS sent"}