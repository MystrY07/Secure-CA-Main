from flask import Flask
from database import init_db

app = Flask(__name__)


@app.route("/")
def home():
    return "To-Do Application"


if __name__ == "__main__":
    init_db()
    app.run()
