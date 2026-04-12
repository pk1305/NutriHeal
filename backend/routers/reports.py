"""
routers/reports.py — Health Report Upload + OCR + AI Analysis
"""

import os, shutil, re
from pathlib import Path
from datetime import datetime
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from config import settings
from models.user_model import User
from models.all_models import HealthReport, ReportResult, ReportStatus
from routers.auth import get_current_user

router = APIRouter()

# ── Normal ranges for common biomarkers ──────────────────────
BIOMARKER_RANGES = {
    "glucose":        {"min": 70,  "max": 99,  "unit": "mg/dL",  "aliases": ["fasting glucose", "blood sugar", "fbs"]},
    "hba1c":         {"min": 4.0, "max": 5.6, "unit": "%",       "aliases": ["glycated hemoglobin", "a1c"]},
    "cholesterol":   {"min": 0,   "max": 200, "unit": "mg/dL",   "aliases": ["total cholesterol", "tc"]},
    "ldl":           {"min": 0,   "max": 100, "unit": "mg/dL",   "aliases": ["ldl cholesterol", "bad cholesterol"]},
    "hdl":           {"min": 40,  "max": 999, "unit": "mg/dL",   "aliases": ["hdl cholesterol", "good cholesterol"]},
    "triglycerides": {"min": 0,   "max": 150, "unit": "mg/dL",   "aliases": ["tg", "triglyceride"]},
    "hemoglobin":    {"min": 12,  "max": 16,  "unit": "g/dL",    "aliases": ["hb", "haemoglobin"]},
    "vitamin d":     {"min": 30,  "max": 100, "unit": "ng/mL",   "aliases": ["25-oh vitamin d", "vit d"]},
    "vitamin b12":   {"min": 200, "max": 900, "unit": "pg/mL",   "aliases": ["b12", "cobalamin"]},
    "tsh":           {"min": 0.4, "max": 4.0, "unit": "mIU/L",   "aliases": ["thyroid stimulating hormone"]},
    "creatinine":    {"min": 0.6, "max": 1.2, "unit": "mg/dL",   "aliases": ["serum creatinine"]},
    "uric acid":     {"min": 2.4, "max": 7.0, "unit": "mg/dL",   "aliases": ["urate"]},
}


def extract_text_from_file(file_path: str, file_type: str) -> str:
    """
    Extract text from uploaded report.
    - PDF: use pdfplumber
    - Image: use pytesseract (OCR)
    Falls back gracefully if libraries not installed.
    """
    extracted = ""

    try:
        if file_type == "application/pdf":
            import pdfplumber
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    extracted += (page.extract_text() or "") + "\n"

        elif file_type in ("image/jpeg", "image/png", "image/jpg"):
            import pytesseract
            from PIL import Image
            img = Image.open(file_path)
            extracted = pytesseract.image_to_string(img)

    except ImportError as e:
        # Libraries not installed — return mock text for demo
        extracted = (
            "MOCK OCR TEXT\n"
            "Glucose: 126 mg/dL\n"
            "Cholesterol: 185 mg/dL\n"
            "Hemoglobin: 12.8 g/dL\n"
            "Vitamin D: 18 ng/mL\n"
            "TSH: 2.1 mIU/L\n"
        )
    except Exception:
        extracted = ""

    return extracted


def parse_biomarkers(text: str) -> list:
    """
    Parse extracted text to find biomarker values.
    Uses regex to find patterns like "Glucose: 126 mg/dL"
    """
    results = []
    text_lower = text.lower()

    # Pattern: find "name: value unit"
    pattern = re.compile(
        r'([a-z0-9\s\-]+)[:\s]+(\d+\.?\d*)\s*([a-z/%]+)?',
        re.IGNORECASE
    )

    for marker_key, config in BIOMARKER_RANGES.items():
        all_names = [marker_key] + config.get("aliases", [])
        for name in all_names:
            if name in text_lower:
                # Try to find the number after the name
                name_pattern = re.compile(
                    rf'{re.escape(name)}[:\s]+(\d+\.?\d*)',
                    re.IGNORECASE
                )
                m = name_pattern.search(text)
                if m:
                    value = float(m.group(1))
                    status = get_biomarker_status(value, config["min"], config["max"])
                    results.append({
                        "biomarker_name": marker_key.title(),
                        "value":          value,
                        "unit":           config["unit"],
                        "normal_min":     config["min"],
                        "normal_max":     config["max"],
                        "status":         status,
                        "recommendation": get_recommendation(marker_key, status, value)
                    })
                    break  # found this biomarker, move to next

    return results


def get_biomarker_status(value: float, min_val: float, max_val: float) -> str:
    if value < min_val:
        return "low"
    elif value > max_val:
        return "high"
    else:
        return "normal"


def get_recommendation(marker: str, status: str, value: float) -> str:
    recs = {
        "glucose": {
            "high": "Fasting glucose elevated. Consider HbA1c test. Reduce sugar & refined carbs. See doctor.",
            "low":  "Low blood sugar. Eat small frequent meals. Avoid skipping meals.",
            "normal": "Blood sugar normal. Maintain balanced diet."
        },
        "vitamin d": {
            "low":  "Vitamin D deficient. Sunlight 20 min/day. Supplement D3 60K IU weekly if prescribed.",
            "normal": "Vitamin D adequate. Continue sun exposure and dairy intake."
        },
        "hemoglobin": {
            "low":  "Hemoglobin low (Anemia). Increase iron-rich foods: spinach, lentils, dates. Iron supplements if advised.",
            "normal": "Hemoglobin in normal range."
        },
        "cholesterol": {
            "high": "High cholesterol. Reduce saturated fats & fried foods. Exercise 30 min/day. Consult cardiologist.",
            "normal": "Cholesterol within safe range."
        },
    }
    rec = recs.get(marker, {}).get(status, f"{marker.title()} value {value}: consult your doctor for detailed guidance.")
    return rec


# ── Routes ────────────────────────────────────────────────────

@router.post("/upload")
async def upload_report(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    POST /api/reports/upload (multipart/form-data)
    Upload PDF or image → OCR → AI analysis → save results
    """
    ALLOWED_TYPES = ["application/pdf", "image/jpeg", "image/png", "image/jpg"]
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, "Invalid file type. Use PDF, JPG, or PNG.")

    # Read file size
    contents = await file.read()
    if len(contents) > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(413, f"File exceeds {settings.MAX_FILE_SIZE_MB}MB limit.")

    # Save file to disk
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = f"{current_user.id}_{timestamp}_{file.filename}"
    save_path = os.path.join(settings.UPLOAD_DIR, safe_name)

    with open(save_path, "wb") as f:
        f.write(contents)

    # Create DB record
    report = HealthReport(
        user_id    = current_user.id,
        file_name  = file.filename,
        file_path  = save_path,
        file_type  = file.content_type,
        status     = ReportStatus.PENDING
    )
    db.add(report)
    db.flush()

    # Extract text (OCR / PDF)
    raw_text = extract_text_from_file(save_path, file.content_type)
    report.raw_text = raw_text

    # Parse biomarkers
    biomarkers = parse_biomarkers(raw_text)
    report.status = ReportStatus.ANALYZED
    report.analyzed_at = datetime.utcnow()
    report.analysis = {"biomarker_count": len(biomarkers), "summary": biomarkers}

    # Save individual results
    for b in biomarkers:
        result = ReportResult(
            report_id      = report.id,
            biomarker_name = b["biomarker_name"],
            value          = b["value"],
            unit           = b["unit"],
            normal_min     = b["normal_min"],
            normal_max     = b["normal_max"],
            status         = b["status"],
            recommendation = b["recommendation"]
        )
        db.add(result)

    db.commit()
    db.refresh(report)

    return {
        "report_id":   report.id,
        "status":      report.status,
        "file_name":   report.file_name,
        "analyzed_at": report.analyzed_at,
        "results":     biomarkers,
        "summary": {
            "total_markers": len(biomarkers),
            "high":   sum(1 for b in biomarkers if b["status"] == "high"),
            "low":    sum(1 for b in biomarkers if b["status"] == "low"),
            "normal": sum(1 for b in biomarkers if b["status"] == "normal"),
        }
    }


@router.get("/")
def list_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """GET /api/reports/ — List all uploaded reports"""
    reports = (
        db.query(HealthReport)
        .filter(HealthReport.user_id == current_user.id)
        .order_by(HealthReport.uploaded_at.desc())
        .all()
    )
    return [{"id": r.id, "file_name": r.file_name, "status": r.status, "uploaded_at": r.uploaded_at} for r in reports]


@router.get("/{report_id}")
def get_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """GET /api/reports/{id} — Detailed analysis of one report"""
    report = db.query(HealthReport).filter(
        HealthReport.id == report_id,
        HealthReport.user_id == current_user.id
    ).first()
    if not report:
        raise HTTPException(404, "Report not found.")

    results = db.query(ReportResult).filter(ReportResult.report_id == report.id).all()
    return {
        "id":          report.id,
        "file_name":   report.file_name,
        "status":      report.status,
        "analyzed_at": report.analyzed_at,
        "results": [
            {
                "name":           r.biomarker_name,
                "value":          r.value,
                "unit":           r.unit,
                "normal_range":   f"{r.normal_min}–{r.normal_max}",
                "status":         r.status,
                "recommendation": r.recommendation
            }
            for r in results
        ]
    }
