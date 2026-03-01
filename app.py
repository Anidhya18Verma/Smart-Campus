from flask import Flask, render_template, request, redirect, session, g
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = "smartcampus_secret"

DATABASE = "database.db"

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT,
            priority TEXT,
            status TEXT,
            risk_level TEXT,
            created_by TEXT,
            created_at TEXT
        )
    """)
    cursor.execute("SELECT * FROM users WHERE role='admin'")
    if not cursor.fetchone():
        cursor.execute("""
            INSERT INTO users (username, password, role)
            VALUES ('admin', 'admin123', 'admin')
        """)

    db.commit()
    db.close()

@app.route("/")
def home():
    return redirect("/login")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        db = get_db()
        username = request.form["username"]
        password = request.form["password"]

        try:
            db.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                (username, password, "student")
            )
            db.commit()
            return redirect("/login")
        except:
            return "Username already exists!"

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        db = get_db()
        username = request.form["username"]
        password = request.form["password"]

        user = db.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        ).fetchone()

        if user:
            session["user"] = user["username"]
            session["role"] = user["role"]
            return redirect("/dashboard")
        else:
            return "Invalid Credentials"

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")

    db = get_db()

    if session["role"] == "admin":
        incidents = db.execute("SELECT * FROM incidents").fetchall()
    else:
        incidents = db.execute(
            "SELECT * FROM incidents WHERE created_by=?",
            (session["user"],)
        ).fetchall()

    return render_template("dashboard.html",
                           incidents=incidents,
                           role=session["role"])

@app.route("/submit", methods=["GET", "POST"])
def submit_incident():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        db = get_db()

        title = request.form["title"]
        description = request.form["description"]
        priority = request.form["priority"]

        # Risk logic
        if priority == "High":
            risk_level = "Critical"
        elif priority == "Medium":
            risk_level = "Moderate"
        else:
            risk_level = "Low"

        db.execute("""
            INSERT INTO incidents 
            (title, description, priority, status, risk_level, created_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            title,
            description,
            priority,
            "Open",
            risk_level,
            session["user"],
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        db.commit()
        return redirect("/dashboard")

    return render_template("submit_incident.html")

@app.route("/admin")
def admin():
    if "role" not in session or session["role"] != "admin":
        return redirect("/dashboard")

    db = get_db()
    incidents = db.execute("SELECT * FROM incidents").fetchall()

    return render_template("admin.html", incidents=incidents)


@app.route("/resolve/<int:id>")
def resolve_incident(id):
    if "role" not in session or session["role"] != "admin":
        return redirect("/dashboard")

    db = get_db()
    db.execute("UPDATE incidents SET status='Resolved' WHERE id=?", (id,))
    db.commit()

    return redirect("/admin")

@app.route("/risk")
def risk_dashboard():
    if "user" not in session:
        return redirect("/login")

    db = get_db()

    critical = db.execute(
        "SELECT COUNT(*) FROM incidents WHERE risk_level='Critical'"
    ).fetchone()[0]

    moderate = db.execute(
        "SELECT COUNT(*) FROM incidents WHERE risk_level='Moderate'"
    ).fetchone()[0]

    low = db.execute(
        "SELECT COUNT(*) FROM incidents WHERE risk_level='Low'"
    ).fetchone()[0]

    return render_template("risk_dashboard.html",
                           critical=critical,
                           moderate=moderate,
                           low=low)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
