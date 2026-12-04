from flask import Flask, render_template, request, redirect, url_for, session
from database import init_db, get_db_connection
import sqlite3
import os
import bcrypt

app = Flask(__name__)
app.secret_key = os.urandom(32)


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

            return redirect(url_for("login"))  # redirect to login

        except sqlite3.IntegrityError:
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

            return redirect(url_for("dashboard"))

        return render_template(
            "login.html",
            error="Invalid username or password."
        )

    return render_template("login.html")


@app.route("/dashboard")  # dashboard
def dashboard():
    if "user_id" not in session:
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
    session.clear()  # removes all data stored in users current session. incl. ID and username
    return redirect(url_for("login"))


@app.route("/tasks/create", methods=["POST"])
def create_task():
    if "user_id" not in session:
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
        return redirect(url_for("login"))

    conn = get_db_connection()

    conn.execute(
        # double check auth'd user
        "UPDATE tasks SET completed = 1 WHERE id = ? AND user_id = ?",
        (task_id, session["user_id"])
    )

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))


@app.route("/tasks/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM tasks WHERE id = ? AND user_id = ?",
        (task_id, session["user_id"])
    )

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    init_db()
    app.run()
