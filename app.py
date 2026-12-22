import os
import re
import sqlite3
from pathlib import Path

import psycopg
from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_ADS = [
    ("technology", "Buy the latest laptop with an AI processor"),
    ("technology", "Explore practical programming courses online"),
    ("fashion", "Discover the latest fashion trends"),
    ("fashion", "Find deals on everyday footwear"),
    ("gaming", "Explore gaming laptops and accessories"),
    ("gaming", "Discover gaming gear and accessories"),
    ("finance", "Learn the basics of personal finance"),
    ("finance", "Explore beginner-friendly finance courses"),
]
ALLOWED_INTERESTS = {"technology", "fashion", "gaming", "finance"}

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY") or "local-development-key-change-before-deploy",
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=bool(os.environ.get("VERCEL")),
    PERMANENT_SESSION_LIFETIME=60 * 60 * 8,
    WTF_CSRF_TIME_LIMIT=60 * 60,
    DB_READY=False,
)
csrf = CSRFProtect(app)


def get_db():
    """Use PostgreSQL in deployment and a local SQLite file for development."""
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        if database_url.startswith("postgres://"):
            database_url = database_url.replace("postgres://", "postgresql://", 1)
        return psycopg.connect(database_url, connect_timeout=10)

    sqlite_path = os.environ.get("SQLITE_PATH", str(BASE_DIR / "ads.db"))
    connection = sqlite3.connect(sqlite_path, timeout=10)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    """Create the schema and seed sample ads once per warm function instance."""
    connection = get_db()
    try:
        cursor = connection.cursor()
        if isinstance(connection, sqlite3.Connection):
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    interest TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS ads (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    ad TEXT NOT NULL,
                    UNIQUE(category, ad)
                )
                """
            )
            placeholder = "?"
        else:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id BIGSERIAL PRIMARY KEY,
                    username TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    interest TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS ads (
                    id BIGSERIAL PRIMARY KEY,
                    category TEXT NOT NULL,
                    ad TEXT NOT NULL,
                    UNIQUE(category, ad)
                )
                """
            )
            placeholder = "%s"

        cursor.executemany(
            f"INSERT INTO ads(category, ad) VALUES ({placeholder}, {placeholder}) "
            "ON CONFLICT(category, ad) DO NOTHING",
            DEFAULT_ADS,
        )
        connection.commit()
        app.config["DB_READY"] = True
    finally:
        connection.close()


@app.before_request
def prepare_application():
    # Never silently fall back to ephemeral SQLite or a predictable key on Vercel.
    if os.environ.get("VERCEL") and (
        not os.environ.get("SECRET_KEY") or not os.environ.get("DATABASE_URL")
    ):
        return (
            "Deployment configuration required: set SECRET_KEY and DATABASE_URL "
            "in the Vercel project environment variables.",
            503,
        )

    if not app.config["DB_READY"]:
        try:
            init_db()
        except Exception:
            app.logger.exception("Database initialization failed")
            return "The application database is unavailable. Check server configuration.", 503


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("name", "").strip().lower()
        password = request.form.get("password", "")
        interest = request.form.get("interest", "").strip().lower()

        if not re.fullmatch(r"[a-z0-9_.-]{3,40}", username):
            flash("Use 3–40 characters: letters, numbers, dots, underscores or hyphens.", "error")
            return render_template("register.html"), 400
        if len(password) < 10 or len(password) > 128:
            flash("Your password must contain between 10 and 128 characters.", "error")
            return render_template("register.html"), 400
        if interest not in ALLOWED_INTERESTS:
            flash("Please choose a valid interest.", "error")
            return render_template("register.html"), 400

        connection = get_db()
        try:
            cursor = connection.cursor()
            placeholder = "?" if isinstance(connection, sqlite3.Connection) else "%s"
            cursor.execute(
                f"INSERT INTO users(username, password_hash, interest) VALUES ({placeholder}, {placeholder}, {placeholder})",
                (username, generate_password_hash(password), interest),
            )
            cursor.execute(
                f"SELECT id FROM users WHERE username = {placeholder}",
                (username,),
            )
            user = cursor.fetchone()
            connection.commit()
        except (sqlite3.IntegrityError, psycopg.IntegrityError):
            connection.rollback()
            flash("That username is already registered. Please sign in instead.", "error")
            return render_template("register.html"), 409
        finally:
            connection.close()

        session.clear()
        session["user_id"] = user[0]
        session["username"] = username
        session.permanent = True
        return redirect(url_for("dashboard"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("name", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db()
        try:
            cursor = connection.cursor()
            placeholder = "?" if isinstance(connection, sqlite3.Connection) else "%s"
            cursor.execute(
                f"SELECT id, username, password_hash FROM users WHERE username = {placeholder}",
                (username,),
            )
            user = cursor.fetchone()
        finally:
            connection.close()

        if not user or not check_password_hash(user[2], password):
            flash("Invalid username or password.", "error")
            return render_template("login.html"), 401

        session.clear()
        session["user_id"] = user[0]
        session["username"] = user[1]
        session.permanent = True
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    user_id = session.get("user_id")
    if not user_id:
        flash("Please sign in to view your dashboard.", "error")
        return redirect(url_for("login"))

    connection = get_db()
    try:
        cursor = connection.cursor()
        placeholder = "?" if isinstance(connection, sqlite3.Connection) else "%s"
        cursor.execute(
            f"SELECT username, interest FROM users WHERE id = {placeholder}",
            (user_id,),
        )
        user = cursor.fetchone()
        if not user:
            session.clear()
            flash("Please sign in again.", "error")
            return redirect(url_for("login"))

        cursor.execute(
            f"SELECT ad FROM ads WHERE category = {placeholder} ORDER BY id",
            (user[1],),
        )
        ads = [row[0] for row in cursor.fetchall()]
    finally:
        connection.close()

    return render_template("dashboard.html", username=user[0], interest=user[1], ads=ads)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("home"))


@app.route("/healthz")
def health():
    return {"status": "ok", "database": "connected"}


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
