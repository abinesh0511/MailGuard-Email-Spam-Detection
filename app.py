
import os
import re
import sqlite3
from datetime import datetime
from email.utils import parseaddr

import joblib
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# ==========================================
# CONFIGURATION
# ==========================================

MODEL_PATH = "models/spam_detection_model.pkl"
DATABASE_PATH = "database/history.db"

os.makedirs("database", exist_ok=True)

# Load trained ML model
model = joblib.load(MODEL_PATH)


# ==========================================
# EMAIL FORMAT VALIDATION
# ==========================================

def validate_email_format(email_text):

    email_text = email_text.strip()

    # Check Subject
    subject_match = re.search(
        r"(?im)^Subject\s*:\s*.+$",
        email_text
    )

    if not subject_match:
        return False, "Please enter a valid email with a Subject."

    # Check From and To
    from_match = re.search(
        r"(?im)^From\s*:\s*(.+)$",
        email_text
    )

    to_match = re.search(
        r"(?im)^To\s*:\s*(.+)$",
        email_text
    )

    if not from_match or not to_match:
        return False, "Please include valid From and To email addresses."

    from_address = parseaddr(from_match.group(1))[1]
    to_address = parseaddr(to_match.group(1))[1]

    email_pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    if not re.match(email_pattern, from_address):
        return False, "Please enter a valid sender email address."

    if not re.match(email_pattern, to_address):
        return False, "Please enter a valid recipient email address."

    # Check email body
    body = email_text[subject_match.end():].strip()

    if len(body) < 15:
        return False, "Please enter a proper email message."

    return True, ""


# ==========================================
# DATABASE SETUP
# ==========================================

def create_database():

    conn = sqlite3.connect(DATABASE_PATH)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS scan_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email_text TEXT NOT NULL,
            prediction TEXT NOT NULL,
            confidence REAL NOT NULL,
            scanned_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


create_database()


# ==========================================
# DATABASE SAVE FUNCTION
# ==========================================

def save_history(email_text, prediction, confidence):

    conn = sqlite3.connect(DATABASE_PATH)

    conn.execute("""
        INSERT INTO scan_history
        (email_text, prediction, confidence, scanned_at)
        VALUES (?, ?, ?, ?)
    """, (
        email_text,
        prediction,
        confidence,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


# ==========================================
# EMAIL PREDICTION FUNCTION
# ==========================================

def predict_email(email_text):

    prediction = model.predict([email_text])[0]

    probabilities = model.predict_proba([email_text])[0]

    classes = list(model.classes_)

    spam_probability = 0.0
    legitimate_probability = 0.0

    for i, class_name in enumerate(classes):

        if str(class_name).lower() == "spam":
            spam_probability = float(probabilities[i]) * 100

        elif str(class_name).lower() == "ham":
            legitimate_probability = float(probabilities[i]) * 100

    confidence = float(
        probabilities[classes.index(prediction)]
    ) * 100

    if str(prediction).lower() == "spam":
        result = "Spam"
    else:
        result = "Legitimate"

    return (
        result,
        round(confidence, 2),
        round(spam_probability, 2),
        round(legitimate_probability, 2)
    )


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():

    return render_template("index.html")


# ==========================================
# EMAIL SCANNING
# ==========================================

@app.route("/predict", methods=["POST"])
def predict():

    email_text = request.form.get("email", "").strip()

    # Empty input validation
    if not email_text:

        return jsonify({
            "success": False,
            "message": "Please enter an email message."
        }), 400

    # Maximum length validation
    if len(email_text) > 50000:

        return jsonify({
            "success": False,
            "message": "Email text is too long. Maximum 50,000 characters."
        }), 400

    # Email format validation
    is_valid, error_message = validate_email_format(email_text)

    if not is_valid:

        return jsonify({
            "success": False,
            "message": error_message
        }), 400

    # Machine Learning prediction
    try:

        result, confidence, spam_probability, legitimate_probability = predict_email(email_text)

        # Save valid scan to database
        save_history(email_text, result, confidence)

        return jsonify({
            "success": True,
            "prediction": result,
            "confidence": confidence,
            "spam_probability": spam_probability,
            "legitimate_probability": legitimate_probability,
            "message": (
                "Spam email detected."
                if result == "Spam"
                else "This email appears legitimate."
            )
        })

    except Exception as e:

        app.logger.exception("Prediction failed")

        return jsonify({
            "success": False,
            "message": "Unable to analyze this email. Please try again."
        }), 500


# ==========================================
# SCAN HISTORY
# ==========================================

@app.route("/history")
def history():

    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row

    records = conn.execute("""
        SELECT * FROM scan_history
        ORDER BY id DESC
        LIMIT 100
    """).fetchall()

    conn.close()

    return jsonify([
        dict(record) for record in records
    ])


# ==========================================
# DASHBOARD STATISTICS
# ==========================================

@app.route("/stats")
def stats():

    conn = sqlite3.connect(DATABASE_PATH)

    total = conn.execute("""
        SELECT COUNT(*) FROM scan_history
    """).fetchone()[0]

    spam = conn.execute("""
        SELECT COUNT(*) FROM scan_history
        WHERE prediction = 'Spam'
    """).fetchone()[0]

    legitimate = conn.execute("""
        SELECT COUNT(*) FROM scan_history
        WHERE prediction = 'Legitimate'
    """).fetchone()[0]

    conn.close()

    return jsonify({
        "total_scanned": total,
        "spam_detected": spam,
        "legitimate_emails": legitimate
    })


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(debug=True)
