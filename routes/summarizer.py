
import os
import uuid

from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename

from services.document_service import extract_document_text
from services.summarizer_service import generate_summary

summarizer_bp = Blueprint("summarizer", __name__)


@summarizer_bp.route("/api/summarize/upload", methods=["POST"])
def summarize_upload():

    file_path = None

    try:
        if "file" not in request.files:
            return jsonify({
                "success": False,
                "error": "Please select a file."
            }), 400

        file = request.files["file"]

        if not file.filename:
            return jsonify({
                "success": False,
                "error": "No file selected."
            }), 400

        filename = secure_filename(file.filename)
        extension = os.path.splitext(filename)[1].lower()

        if extension not in [".pdf", ".docx"]:
            return jsonify({
                "success": False,
                "error": "Only PDF and DOCX files are supported."
            }), 400

        os.makedirs("uploads", exist_ok=True)

        # Generate a unique filename to avoid overwriting uploads
        unique_filename = uuid.uuid4().hex + extension
        file_path = os.path.join("uploads", unique_filename)

        file.save(file_path)

        # Extract document text
        document_text = extract_document_text(file_path)

        if not document_text.strip():
            return jsonify({
                "success": False,
                "error": "No readable text found in this document."
            }), 400

        # Generate AI summary
        summary = generate_summary(document_text, filename)

        return jsonify({
            "success": True,
            "filename": filename,
            "summary": summary
        })

    except ValueError as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception:
        import traceback
        traceback.print_exc()

        return jsonify({
            "success": False,
            "error": "Unable to process the uploaded document."
        }), 500

    finally:
        # Remove temporary uploaded file after processing
        if file_path and os.path.exists(file_path):
            os.remove(file_path)

@summarizer_bp.route("/api/summarize", methods=["POST"])
def summarize_text():

    try:
        data = request.get_json(silent=True) or {}
        notes = data.get("notes", "").strip()

        if not notes:
            return jsonify({
                "success": False,
                "error": "Please enter your notes."
            }), 400

        if len(notes) > 50000:
            return jsonify({
                "success": False,
                "error": "Notes are too long. Please enter less than 50,000 characters."
            }), 400

        summary = generate_summary(notes, "Pasted Notes")

        return jsonify({
            "success": True,
            "summary": summary
        })

    except Exception:
        import traceback
        traceback.print_exc()

        return jsonify({
            "success": False,
            "error": "Unable to generate summary."
        }), 500
