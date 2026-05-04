"""
MindPrint — Personality Analyzer
app.py  — Python Flask Backend
================================================
Chalane ka tarika:
  1. pip install flask flask-cors
  2. python app.py
  3. Browser mein kholo: http://localhost:5000
================================================
"""

from flask import Flask, request, jsonify, send_from_directory, session
from flask_cors import CORS
import sqlite3
import hashlib
import os
import json
from datetime import datetime

app = Flask(__name__, static_folder=".")
app.secret_key = "mindprint_secret_key_2024"
CORS(app, supports_credentials=True)

DB = "users.db"  # SQLite database file — automatically ban jaati hai


# ════════════════════════════════════════════
# DATABASE SETUP
# SQLite = ek simple file-based database
# Python mein built-in hai — alag install nahi
# ════════════════════════════════════════════

def init_db():
    """Pehli baar database aur tables banao"""
    conn = sqlite3.connect(DB)
    c    = conn.cursor()

    # Users table — signup/login ke liye
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT    NOT NULL,
            email    TEXT    UNIQUE NOT NULL,
            password TEXT    NOT NULL,
            joined   TEXT    NOT NULL
        )
    """)

    # Results table — har test ka result save karne ke liye
    c.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id           INTEGER NOT NULL,
            personality_type  TEXT,
            openness          INTEGER,
            conscientiousness INTEGER,
            extraversion      INTEGER,
            agreeableness     INTEGER,
            neuroticism       INTEGER,
            taken_at          TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()
    print("Database ready!")


def hash_pw(password):
    """
    Password ko SHA-256 se hash karo
    Plain text store nahi karte — security ke liye
    Example: 'hello123' → '2cf24dba5...'
    """
    return hashlib.sha256(password.encode()).hexdigest()


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row  # column name se access kar sako
    return conn


# ════════════════════════════════════════════
# STATIC FILES — HTML/CSS/JS serve karna
# ════════════════════════════════════════════

@app.route("/login")
def login_page():
    """Login page serve karo"""
    return send_from_directory(".", "login.html")


@app.route("/")
def home():
    """
    Agar logged in hai → index.html (quiz)
    Agar nahi → login page par bhejo
    """
    if "user_id" in session:
        return send_from_directory(".", "index.html")
    return send_from_directory(".", "login.html")


@app.route("/<path:filename>")
def static_files(filename):
    """CSS, JS files serve karo"""
    return send_from_directory(".", filename)


# ════════════════════════════════════════════
# AUTH ROUTES — Signup / Login / Logout
# ════════════════════════════════════════════

@app.route("/api/signup", methods=["POST"])
def signup():
    """
    Naya user register karo aur database mein save karo.

    Aata hai : { name, email, password }
    Jaata hai: { success, message, user }
    """
    data     = request.get_json() or {}
    name     = data.get("name", "").strip()
    email    = data.get("email", "").strip().lower()
    password = data.get("password", "")

    # Basic validation
    if not name or not email or not password:
        return jsonify({"success": False, "message": "Saari fields bharo!"}), 400
    if len(password) < 6:
        return jsonify({"success": False, "message": "Password kam se kam 6 characters ka hona chahiye!"}), 400

    try:
        conn = get_db()

        # Pehle check karo — yeh email already hai toh nahi?
        existing = conn.execute(
            "SELECT id FROM users WHERE email = ?", (email,)
        ).fetchone()

        if existing:
            conn.close()
            return jsonify({"success": False, "message": "Yeh email already registered hai!"}), 409

        # Naya user insert karo
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn.execute(
            "INSERT INTO users (name, email, password, joined) VALUES (?, ?, ?, ?)",
            (name, email, hash_pw(password), now)
        )
        conn.commit()

        # Naya user fetch karo
        user = conn.execute(
            "SELECT id, name, email FROM users WHERE email = ?", (email,)
        ).fetchone()
        conn.close()

        # Session mein save karo — ab yeh logged in hai
        session["user_id"]   = user["id"]
        session["user_name"] = user["name"]

        return jsonify({
            "success": True,
            "message": "Account ban gaya!",
            "user": {"id": user["id"], "name": user["name"], "email": user["email"]}
        })

    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/api/login", methods=["POST"])
def login():
    """
    User ko login karo — email + password check karo.

    Aata hai : { email, password }
    Jaata hai: { success, message, user }
    """
    data     = request.get_json() or {}
    email    = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"success": False, "message": "Email aur password dono bharo!"}), 400

    try:
        conn = get_db()
        user = conn.execute(
            "SELECT id, name, email FROM users WHERE email = ? AND password = ?",
            (email, hash_pw(password))
        ).fetchone()
        conn.close()

        if not user:
            return jsonify({"success": False, "message": "Email ya password galat hai!"}), 401

        # Session mein save karo
        session["user_id"]   = user["id"]
        session["user_name"] = user["name"]

        return jsonify({
            "success": True,
            "message": "Login ho gaya!",
            "user": {"id": user["id"], "name": user["name"], "email": user["email"]}
        })

    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/api/logout", methods=["POST"])
def logout():
    """Session clear karo — user logout"""
    session.clear()
    return jsonify({"success": True})


@app.route("/api/me")
def me():
    """Kaun logged in hai? Check karo."""
    if "user_id" in session:
        return jsonify({
            "logged_in": True,
            "user": {"id": session["user_id"], "name": session["user_name"]}
        })
    return jsonify({"logged_in": False})


# ════════════════════════════════════════════
# PERSONALITY ANALYSIS
# ════════════════════════════════════════════

# Big Five scoring algorithm
# Tumhari existing script.js bhi yahi karta hai
# Python backend bhi same formula use karta hai

TRAIT_MAP = {
    "1":"openness",  "2":"openness",  "3":"openness",
    "4":"conscientiousness", "5":"conscientiousness", "6":"conscientiousness",
    "7":"extraversion", "8":"extraversion", "9":"extraversion",
    "10":"agreeableness", "11":"agreeableness", "12":"agreeableness",
    "13":"neuroticism", "14":"neuroticism", "15":"neuroticism"
}

PROFILES = {
    "openness": {
        "personalityType": "The Creative Visionary", "emoji": "🌟",
        "tagline": "You see the world as a canvas of endless possibilities.",
        "strengths":     ["Highly imaginative", "Intellectually curious", "Open to new experiences", "Original thinker"],
        "weaknesses":    ["Can lose focus easily", "May struggle with routine", "Tendency to overthink"],
        "careerMatches": ["Creative Designer", "Researcher / Scientist", "Entrepreneur"],
        "deepInsight":   "You are a person who thrives on ideas and innovation. Your mind naturally wanders toward the unexplored, and you feel most alive when learning something new or creating something original.",
        "uniqueQuality": "Your imagination allows you to find creative solutions where others see only problems.",
        "growthAdvice":  "Channel your creativity into consistent daily habits — structure is the launchpad for your greatest ideas.",
        "compatibleWith":["The Diligent Achiever", "The Vibrant Connector"]
    },
    "conscientiousness": {
        "personalityType": "The Diligent Achiever", "emoji": "⚡",
        "tagline": "Your dedication turns every ambition into a real accomplishment.",
        "strengths":     ["Highly organized", "Reliable and dependable", "Goal-oriented", "Disciplined"],
        "weaknesses":    ["Can be overly perfectionistic", "Difficulty delegating", "Struggles with change"],
        "careerMatches": ["Project Manager", "Financial Analyst", "Software Engineer"],
        "deepInsight":   "You are the kind of person others depend on. Your strong sense of duty and desire to do things right makes you exceptionally trustworthy.",
        "uniqueQuality": "Your reliability makes you the backbone of every team or project you join.",
        "growthAdvice":  "Allow yourself to embrace imperfection — done is often better than perfect.",
        "compatibleWith":["The Compassionate Soul", "The Creative Visionary"]
    },
    "extraversion": {
        "personalityType": "The Vibrant Connector", "emoji": "🌊",
        "tagline": "Your energy lights up every room and brings people together.",
        "strengths":     ["Natural communicator", "Enthusiastic", "Builds relationships effortlessly", "Inspires others"],
        "weaknesses":    ["May act impulsively", "Can dominate conversations", "Dislikes solitude"],
        "careerMatches": ["Sales & Marketing", "Public Relations", "Team Leader"],
        "deepInsight":   "You are energized by people and thrive in social environments. Your natural charisma draws others to you effortlessly.",
        "uniqueQuality": "Your enthusiasm creates an environment where others feel confident and motivated.",
        "growthAdvice":  "Practice intentional solitude — quiet reflection will sharpen your instincts.",
        "compatibleWith":["The Thoughtful Feeler", "The Compassionate Soul"]
    },
    "agreeableness": {
        "personalityType": "The Compassionate Soul", "emoji": "💛",
        "tagline": "Your warmth and empathy are the greatest gifts you give the world.",
        "strengths":     ["Deeply empathetic", "Excellent listener", "Builds trust naturally", "Collaborative"],
        "weaknesses":    ["Difficulty saying no", "Can neglect own needs", "Avoids conflict"],
        "careerMatches": ["Counselor", "Human Resources", "Teacher / Educator"],
        "deepInsight":   "You have a rare gift for understanding how others feel. People feel safe opening up to you because you listen without judgment.",
        "uniqueQuality": "Your empathy creates safe spaces where people feel truly heard and valued.",
        "growthAdvice":  "Remember that setting boundaries is an act of self-respect — you cannot pour from an empty cup.",
        "compatibleWith":["The Diligent Achiever", "The Vibrant Connector"]
    },
    "neuroticism": {
        "personalityType": "The Thoughtful Feeler", "emoji": "🎭",
        "tagline": "Your emotional depth gives you a rare and powerful sensitivity.",
        "strengths":     ["Deeply self-aware", "Highly empathetic", "Perceptive", "Emotionally authentic"],
        "weaknesses":    ["Prone to anxiety", "Can be self-critical", "Sensitive to criticism"],
        "careerMatches": ["Writer / Artist", "Therapist / Coach", "Research Analyst"],
        "deepInsight":   "You experience the world with great intensity. This gives you extraordinary capacity for empathy, creativity, and authentic human connection.",
        "uniqueQuality": "Your emotional sensitivity gives you insights into human nature that most people simply miss.",
        "growthAdvice":  "Build a mindfulness practice — even 5 minutes daily can transform how you respond to life.",
        "compatibleWith":["The Creative Visionary", "The Compassionate Soul"]
    }
}


def compute_scores(answers: dict) -> dict:
    """
    Scoring formula — same jo script.js mein use kiya hai:
    score% = round(((average - 1) / 4) * 100)
    """
    sums   = {t: 0 for t in PROFILES}
    counts = {t: 0 for t in PROFILES}

    for qid, val in answers.items():
        trait = TRAIT_MAP.get(str(qid))
        if trait:
            sums[trait]   += int(val)
            counts[trait] += 1

    scores = {}
    for t in sums:
        avg      = sums[t] / counts[t] if counts[t] > 0 else 3
        scores[t] = round(((avg - 1) / 4) * 100)
    return scores


@app.route("/api/analyze", methods=["POST"])
def analyze():
    """
    Quiz ke answers receive karo,
    score calculate karo,
    personality profile return karo,
    aur database mein save karo.
    """
    data    = request.get_json() or {}
    answers = data.get("answers", {})

    if not answers:
        return jsonify({"error": "Answers nahi mile!"}), 400

    # Score calculate karo
    scores   = compute_scores(answers)
    dominant = max(scores, key=scores.get)
    profile  = dict(PROFILES[dominant])
    profile["traits"] = scores

    # Result database mein save karo (agar logged in hai)
    if "user_id" in session:
        try:
            conn = get_db()
            conn.execute("""
                INSERT INTO results
                  (user_id, personality_type, openness, conscientiousness,
                   extraversion, agreeableness, neuroticism, taken_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session["user_id"],
                profile["personalityType"],
                scores["openness"],
                scores["conscientiousness"],
                scores["extraversion"],
                scores["agreeableness"],
                scores["neuroticism"],
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))
            conn.commit()
            conn.close()
        except Exception as e:
            print("Save error:", e)

    return jsonify(profile)


@app.route("/api/my-results")
def my_results():
    """Logged in user ke saare purane results lo"""
    if "user_id" not in session:
        return jsonify({"error": "Login karo pehle!"}), 401

    conn    = get_db()
    results = conn.execute("""
        SELECT personality_type, openness, conscientiousness,
               extraversion, agreeableness, neuroticism, taken_at
        FROM results WHERE user_id = ?
        ORDER BY taken_at DESC
    """, (session["user_id"],)).fetchall()
    conn.close()

    return jsonify({"results": [dict(r) for r in results]})


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "db": os.path.exists(DB)})


# ════════════════════════════════════════════
# START SERVER
# ════════════════════════════════════════════

if __name__ == "__main__":
    init_db()
    print()
    print("=" * 48)
    print("  MindPrint — Personality Analyzer")
    print("=" * 48)
    print("  Install : pip install flask flask-cors")
    print("  Website : http://localhost:5000")
    print()
    print("  Routes:")
    print("    /           → Quiz (login required)")
    print("    /login      → Login / Signup page")
    print("    /api/signup → Register user")
    print("    /api/login  → Login user")
    print("    /api/analyze → Analyze personality")
    print("=" * 48)
    print()
    app.run(debug=True, port=5000)