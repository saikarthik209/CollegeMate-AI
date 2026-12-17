from flask import Blueprint, request, jsonify
from services.ai_service import get_ai_response

chat_bp = Blueprint("chat", __name__)

@chat_bp.route("/api/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()

        if not data or not data.get("message"):
            return jsonify({"error": "Please enter a message."}), 400

        message = data["message"].strip()
        reply = get_ai_response(message)

        return jsonify({"response": reply}), 200

    except Exception as e:
        print("Chatbot Error:", repr(e), flush=True)
        return jsonify({"error": str(e)}), 500