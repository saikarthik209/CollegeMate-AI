import os
from flask import Flask, render_template, jsonify
from dotenv import load_dotenv

load_dotenv()

from database.db import get_db_connection
from routes.chat import chat_bp
from routes.summarizer import summarizer_bp
from routes.quiz import quiz_bp
from routes.document_chat import document_chat_bp

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing from .env")

app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024

# Existing chatbot
app.register_blueprint(chat_bp)

# New notes summarizer
app.register_blueprint(summarizer_bp)

# AI Quiz Generator
app.register_blueprint(quiz_bp)

app.register_blueprint(document_chat_bp)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat")
def chat():
    return render_template("chat.html")


@app.route("/summarizer")
def summarizer():
    return render_template("summarizer.html")


@app.route("/api/dashboard/stats")
def dashboard_stats():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT COUNT(*) AS total FROM documents")
        documents = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM document_chat_history")
        questions = cursor.fetchone()["total"]

        return jsonify({
            "success": True,
            "documents": documents,
            "questions": questions
        })

    finally:
        cursor.close()
        connection.close()



if __name__ == "__main__":
    app.run(debug=True)

