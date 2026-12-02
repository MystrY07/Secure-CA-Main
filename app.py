from flask import Flask, render_template, request
from database import init_db, get_db_connection
import sqlite3

app = Flask(__name__)


@app.route("/")
def home():
    return "To-Do Application"


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if not username.strip() or not password.strip():
            return render_template(
                "register.html",
                error="All fields are required."
            )

        conn = get_db_connection()

        try:
            conn.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password)
            )
            conn.commit()

            return "Account created successfully!"

        except sqlite3.IntegrityError:
            return render_template(
                "register.html",
                error="Username already exists."
            )

        finally:
            conn.close()

    return render_template("register.html")


if __name__ == "__main__":
    init_db()
    app.run()
