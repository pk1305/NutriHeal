
# NutriHeal
# 🏥 NutriHeal — The AI-Powered "Hospital at Home" Ecosystem

**NutriHeal** is an industry-grade, full-stack healthcare platform designed to bridge the gap between traditional medicine and modern AI. It provides users with a 24/7 medical companion that manages nutrition, analyzes symptoms, tracks medications, and handles emergency situations with zero friction.

---

## ✨ Core Pillars of NutriHeal

### 🧠 Intelligent Diagnostics
*   **Adaptive Symptom Checker**: Features a cognitive chat engine that performs medical triage using severity-weighted logic.
*   **Biomarker Analysis**: Securely digitizes health reports to track chronic trends over time.

### 🍴 Precision Nutrition
*   **Condition-Aware Diet Planner**: One of the few platforms that dynamically pivots nutrition plans based on specific diseases like *Diabetes* or *Hypertension*.
*   **Vision-Based Food Logging**: A state-of-the-art TensorFlow model recognizes food items via the camera to warn users of high-risk ingredients.

### 🛡️ Safety & Reliability
*   **Dynamic SOS Workflow**: Broadcasts location and health status to family and doctors in under 2 seconds.
*   **Medicine Price Optimization**: Real-time pricing comparison across pharmacies to ensure affordable healthcare for all.

---

## 🏗️ System Architecture

NutriHeal is built on a high-availability modular architecture:

*   **Frontend**: A single-page application (SPA) built with vanilla ES6+ for maximum performance and low latency.
*   **API Gateway**: FastAPI handles asynchronous requests with high throughput and auto-generated OpenAPI documentation.
*   **AI Engine**: Separate micro-services handle Food Recognition (Computer Vision) and Symptom Logic (NLP).
*   **Persistence**: MySQL with SQLAlchemy for ACID-compliant health data storage.

---

## 🚀 Quick Deployment Guide

### **Backend Setup**
1.  **Virtual Environment**:
    ```powershell
    python -m venv .venv
    .\.venv\Scripts\activate
    ```
2.  **Install Core Libraries**:
    ```powershell
    pip install -r requirements.txt
    ```
3.  **Database Migration**:
    Configure your `.env` (use `.env.example` as a template) and then run:
    ```powershell
    python main.py  # Automatically initializes SQLAlchemy Schema
    ```

### **Frontend Setup**
1.  Navigate to `/frontend`.
2.  Launch the local server:
    ```powershell
    .\start_frontend.bat
    ```

---

## 🗺️ Future Roadmap
- [ ] **Wearable Integration**: Sync live heart rate and sleep data from Apple Health / Google Fit.
- [ ] **Video Consultations**: Integrated WebRTC-based video calls with verified doctors.
- [ ] **ML Report OCR**: Advanced Tesseract-based OCR to digitize complex, multi-page medical PDFs.
- [ ] **Voice Commands**: Hands-free navigation for elderly or visually impaired users.

---

## 🔒 Security & Privacy
*   **JWT Authentication**: Stateless session management with 24-hour token expiry.
*   **Bcrypt Encryption**: Industry-standard password hashing (12 rounds of salt).
*   **Data Isolation**: User health records are isolated at the database level with strict foreign-key integrity.

---

## 👨‍💻 Contributing
This is an internal project. Please follow the branch-based workflow and ensure all features include appropriate models and route handlers in the `backend/` directory.

---
*Built with ❤️ for a healthier future.*
>>>>>>> 44df2f4676ab8ab4a42ae8a6a9fbd08e76310982
