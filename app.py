from flask import Flask, render_template, request, redirect, url_for, session
from database import init_db, get_db_connection
from logging.handlers import RotatingFileHandler
from pathlib import Path
import sqlite3
import os
import bcrypt
import logging

app = Flask(__name__)
app.secret_key = os.urandom(32)

log_path = Path(__file__).resolve().parent / "security.log"

security_logger = logging.getLogger("security")
security_logger.setLevel(logging.INFO)
security_logger.propagate = False

handler = RotatingFileHandler(
    log_path,
    maxBytes=1_000_000,
    backupCount=3,
    encoding="utf-8"
)

handler.setFormatter(logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
))

security_logger.addHandler(handler)


@app.route("/")
def home():
    return "To-Do Application"


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]  # insecure: data exposure
        # user/pass unhashed, stored as plaintext TODO
        password = request.form["password"]

        if not username.strip() or not password.strip():
            return render_template(
                "register.html",
                error="All fields are required."
            )

        if len(password.encode("utf-8")) > 72:  # max byte length
            return render_template(
                "register.html",
                error="Password must not exceed 72 bytes."
            )

        hashed_password = bcrypt.hashpw(  # bcrypt hash
            password.encode("utf-8"),
            bcrypt.gensalt(rounds=12)
        ).decode("utf-8")

        conn = get_db_connection()

        try:
            conn.execute(  # hashed password now passed into query
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hashed_password)
            )
            conn.commit()

            security_logger.info(  # log successful registration
                "Registration successful | username=%r", username
            )

            return redirect(url_for("login"))  # redirect to login

        except sqlite3.IntegrityError:
            security_logger.warning(  # log duplicate username attempt
                "Duplicate username registration | username=%r", username
            )
            return render_template(
                "register.html",
                error="Username already exists."
            )

        finally:
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()

        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        conn.close()

        authenticated = False

        if user and len(password.encode("utf-8")) <= 72:
            try:
                authenticated = bcrypt.checkpw(
                    password.encode("utf-8"),
                    user["password"].encode("utf-8")
                )
            except ValueError:
                authenticated = False

        if authenticated:
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]

            security_logger.info(  # log logins
                "Login successful | user_id=%s", user["id"]
            )

            return redirect(url_for("dashboard"))

        security_logger.warning(
            "Login failed | username=%r", username
        )

        return render_template(
            "login.html",
            error="Invalid username or password."
        )

    return render_template("login.html")


@app.route("/dashboard")  # dashboard
def dashboard():
    if "user_id" not in session:
        security_logger.warning(  # log unauthorised access atempt
            "Unauthenticated access attempt | path=%r",
            request.path
        )
        return redirect(url_for("login"))

    search = request.args.get("search", "").strip()

    conn = get_db_connection()

    if search:
        query = (
            "SELECT * FROM tasks WHERE user_id = ? "
            f"AND title LIKE '%{search}%'"
        )

        tasks = conn.execute(
            query,
            (session["user_id"],)
        ).fetchall()
    else:
        tasks = conn.execute(  # prevents sql injection
            "SELECT * FROM tasks WHERE user_id = ?",
            (session["user_id"],)
        ).fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        tasks=tasks,
        search=search
    )


@app.route("/logout", methods=["POST"])
def logout():
    if "user_id" in session:
        security_logger.info(  # log user id before clearing session
            "User logged out | user_id=%s",
            session["user_id"]
        )
    session.clear()  # removes all data stored in users current session. incl. ID and username
    return redirect(url_for("login"))


@app.route("/tasks/create", methods=["POST"])
def create_task():
    if "user_id" not in session:
        security_logger.warning(
            "Unauthenticated access attempt | path=%r",
            request.path
        )
        return redirect(url_for("login"))

    # retrieve submitted task input
    title = request.form.get("title", "").strip()

    if not title:  # prevent empty tasks
        return redirect(url_for("dashboard"))

    conn = get_db_connection()

    conn.execute(
        "INSERT INTO tasks (user_id, title, completed) VALUES (?, ?, ?)",
        (session["user_id"], title, 0)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))


@app.route("/tasks/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    if "user_id" not in session:
        security_logger.warning(
            "Unauthenticated access attempt | path=%r",
            request.path
        )
        return redirect(url_for("login"))

    conn = get_db_connection()

    cursor = conn.execute(
        "UPDATE tasks SET completed = 1 WHERE id = ? AND user_id = ?",
        (task_id, session["user_id"])
    )
    if cursor.rowcount == 0:
        security_logger.warning(
            "Task completion unsuccessful | user_id=%s | task_id=%s",
            session["user_id"],
            task_id
        )
    conn.commit()
    conn.close()
    return redirect(url_for("dashboard"))


@app.route("/tasks/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    if "user_id" not in session:
        security_logger.warning(
            "Unauthenticated access attempt | path=%r",
            request.path
        )
        return redirect(url_for("login"))

    conn = get_db_connection()

    cursor = conn.execute(
        "DELETE FROM tasks WHERE id = ? AND user_id = ?",
        (task_id, session["user_id"])
    )
    if cursor.rowcount == 0:
        security_logger.warning(
            "Task deletion unsuccessful | user_id=%s | task_id=%s",
            session["user_id"],
            task_id
        )
    conn.commit()
    conn.close()
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    init_db()
    app.run()
