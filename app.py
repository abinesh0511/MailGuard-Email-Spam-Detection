
import os
import sqlite3
from datetime import datetime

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

    confidence = float(
        probabilities[classes.index(prediction)]
    ) * 100

    if prediction == "spam":
        result = "Spam"
    else:
        result = "Legitimate"

    return result, round(confidence, 2)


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

    if not email_text:

        return jsonify({
            "success": False,
            "message": "Please enter an email message."
        }), 400

    if len(email_text) > 50000:

        return jsonify({
            "success": False,
            "message": "Email text is too long. Maximum 50,000 characters."
        }), 400

    result, confidence = predict_email(email_text)

    save_history(email_text, result, confidence)

    return jsonify({
        "success": True,
        "prediction": result,
        "confidence": confidence,
        "message": (
            "Spam email detected."
            if result == "Spam"
            else "This email appears legitimate."
        )
    })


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
