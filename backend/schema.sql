-- ============================================================
-- NutriHeal Database Schema — MySQL
-- Run this file ONCE to create your database:
--   mysql -u root -p < schema.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS nutriheal_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE nutriheal_db;

-- ── 1. USERS ─────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    email         VARCHAR(150) NOT NULL UNIQUE,
    phone         VARCHAR(20),
    password_hash VARCHAR(255) NOT NULL,
    blood_group   VARCHAR(5),
    is_active     BOOLEAN DEFAULT TRUE,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email)
) ENGINE=InnoDB;

-- ── 2. USER PROFILES ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS user_profiles (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT NOT NULL UNIQUE,
    age          INT,
    gender       ENUM('male', 'female', 'other'),
    height_cm    FLOAT,
    weight_kg    FLOAT,
    bmi          FLOAT,
    bmi_category VARCHAR(30),
    goal         VARCHAR(50),    -- lose_weight / maintain / build_muscle
    conditions   JSON,           -- ["diabetes", "hypertension"]
    allergies    JSON,           -- ["gluten", "nuts"]
    location     VARCHAR(200),
    updated_at   TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ── 3. HEALTH LOGS (daily metrics) ──────────────────────────
CREATE TABLE IF NOT EXISTS health_logs (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    user_id       INT NOT NULL,
    date          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    steps         INT,
    water_ml      INT,
    heart_rate    INT,
    calories_in   INT,
    calories_out  INT,
    sleep_hours   FLOAT,
    mood          ENUM('great', 'good', 'fair', 'poor'),
    health_score  INT,           -- 0–100 computed score
    INDEX idx_user_date (user_id, date),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ── 4. EMERGENCY CONTACTS ────────────────────────────────────
CREATE TABLE IF NOT EXISTS emergency_contacts (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT NOT NULL,
    name       VARCHAR(100) NOT NULL,
    phone      VARCHAR(20) NOT NULL,
    relation   VARCHAR(50),
    is_primary BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user (user_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ── 5. HEALTH REPORTS ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS health_reports (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NOT NULL,
    file_name   VARCHAR(255) NOT NULL,
    file_path   VARCHAR(500) NOT NULL,
    file_type   VARCHAR(20),
    report_type VARCHAR(100),
    status      ENUM('pending', 'analyzed', 'failed') DEFAULT 'pending',
    raw_text    LONGTEXT,
    analysis    JSON,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    analyzed_at TIMESTAMP,
    INDEX idx_user (user_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ── 6. REPORT RESULTS (individual biomarkers) ────────────────
CREATE TABLE IF NOT EXISTS report_results (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    report_id      INT NOT NULL,
    biomarker_name VARCHAR(100) NOT NULL,
    value          FLOAT,
    unit           VARCHAR(30),
    normal_min     FLOAT,
    normal_max     FLOAT,
    status         ENUM('normal', 'high', 'low', 'critical'),
    recommendation TEXT,
    FOREIGN KEY (report_id) REFERENCES health_reports(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ── 7. SYMPTOM LOGS ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS symptom_logs (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    user_id          INT NOT NULL,
    symptoms         JSON NOT NULL,    -- ["headache", "fever"]
    severity         INT,              -- 1-10
    duration_hours   INT,
    additional_notes TEXT,
    ai_assessment    JSON,             -- { diseases, confidence, next_steps }
    logged_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user (user_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ── 8. DIET PLANS ────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS diet_plans (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    user_id        INT NOT NULL,
    plan_date      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    goal           VARCHAR(50),
    total_calories INT,
    meals          JSON NOT NULL,    -- Full meal plan JSON
    generated_by   VARCHAR(30) DEFAULT 'ai',
    is_active      BOOLEAN DEFAULT TRUE,
    notes          TEXT,
    INDEX idx_user_date (user_id, plan_date),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ── 9. FOOD LOGS ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS food_logs (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT NOT NULL,
    food_name  VARCHAR(150) NOT NULL,
    meal_type  VARCHAR(30),          -- breakfast/lunch/dinner/snack
    calories   INT,
    protein_g  FLOAT,
    carbs_g    FLOAT,
    fat_g      FLOAT,
    fiber_g    FLOAT,
    image_path VARCHAR(500),
    method     VARCHAR(20) DEFAULT 'manual',   -- manual / scan / voice
    logged_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_date (user_id, logged_at),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ── 10. MEDICINES ────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS medicines (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    name         VARCHAR(200) NOT NULL,
    generic_name VARCHAR(200),
    category     VARCHAR(50),      -- diabetes/cardiac/vitamins/pain/antibiotics
    form         VARCHAR(50),      -- tablet/syrup/capsule/injection
    strength     VARCHAR(50),      -- "500mg"
    requires_rx  BOOLEAN DEFAULT FALSE,
    description  TEXT,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_name (name),
    INDEX idx_category (category)
) ENGINE=InnoDB;

-- ── 11. MEDICINE PRICES ──────────────────────────────────────
CREATE TABLE IF NOT EXISTS medicine_prices (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    medicine_id INT NOT NULL,
    store_name  VARCHAR(100) NOT NULL,   -- "1mg", "MedPlus", "PharmEasy"
    price       DECIMAL(10, 2) NOT NULL,
    pack_size   VARCHAR(50),
    in_stock    BOOLEAN DEFAULT TRUE,
    store_url   VARCHAR(500),
    updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (medicine_id) REFERENCES medicines(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ── 12. SMART PLANNER ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS planner_items (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    user_id        INT NOT NULL,
    type           ENUM('meal', 'medicine', 'exercise') NOT NULL,
    title          VARCHAR(200) NOT NULL,
    description    TEXT,
    scheduled_at   TIMESTAMP NOT NULL,
    is_completed   BOOLEAN DEFAULT FALSE,
    completed_at   TIMESTAMP,
    reminder_sent  BOOLEAN DEFAULT FALSE,
    metadata       JSON,
    INDEX idx_user_schedule (user_id, scheduled_at),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ============================================================
-- Sample Data (for testing)
-- ============================================================
INSERT INTO medicines (name, generic_name, category, form, strength, requires_rx, description) VALUES
('Metformin 500mg',    'Metformin HCl',       'diabetes', 'tablet', '500mg',    1, 'First-line treatment for Type 2 Diabetes'),
('Vitamin D3 60K IU', 'Cholecalciferol',      'vitamins', 'sachet', '60000 IU', 0, 'Weekly supplement for Vitamin D deficiency'),
('Paracetamol 650mg', 'Acetaminophen',        'pain',     'tablet', '650mg',    0, 'Pain reliever and fever reducer'),
('Atorvastatin 10mg', 'Atorvastatin Calcium', 'cardiac',  'tablet', '10mg',     1, 'Statin for cholesterol management'),
('Azithromycin 500mg','Azithromycin',         'antibiotics','tablet','500mg',   1, 'Macrolide antibiotic for bacterial infections'),
('Omeprazole 20mg',   'Omeprazole',           'gastro',   'capsule','20mg',     0, 'Proton pump inhibitor for acid reflux');

INSERT INTO medicine_prices (medicine_id, store_name, price, pack_size, in_stock) VALUES
(1, 'MedPlus',   42,  'Strip of 10', 1),
(1, '1mg',       35,  'Strip of 10', 1),
(1, 'PharmEasy', 39,  'Strip of 10', 1),
(2, 'MedPlus',  180,  'Sachet × 4',  1),
(2, '1mg',      148,  'Sachet × 4',  1),
(2, 'PharmEasy',162,  'Sachet × 4',  1),
(3, 'MedPlus',   22,  'Strip of 10', 1),
(3, '1mg',       26,  'Strip of 10', 1),
(3, 'PharmEasy', 24,  'Strip of 10', 1),
(4, 'MedPlus',   68,  'Strip of 10', 1),
(4, '1mg',       52,  'Strip of 10', 1),
(4, 'PharmEasy', 61,  'Strip of 10', 0);

-- Verify tables
SHOW TABLES;
SELECT COUNT(*) AS medicine_count FROM medicines;
