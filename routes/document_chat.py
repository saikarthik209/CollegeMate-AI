from flask import send_file
from services.pdf_service import create_study_pdf
import tempfile
import os
import uuid

from flask import Blueprint, render_template, request, jsonify, session
from werkzeug.utils import secure_filename

from services.document_service import extract_document_text
from services.document_chat_service import (
    answer_document_question,
    generate_document_summary,
    generate_exam_material
)

from services.document_db_service import (
    save_document,
    get_document,
    save_chat,
    get_chat_history,
    delete_document
)



document_chat_bp = Blueprint("document_chat", __name__)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {".pdf", ".docx"}


@document_chat_bp.route("/document-chat")
def document_chat_home():
    return render_template("document_chat.html")


@document_chat_bp.route("/api/document-chat/upload", methods=["POST"])
def upload_document():

    if "file" not in request.files:
        return jsonify({"success": False, "error": "Please select a document."}), 400

    file = request.files["file"]

    if not file.filename:
        return jsonify({"success": False, "error": "No file selected."}), 400

    filename = secure_filename(file.filename)
    extension = os.path.splitext(filename)[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        return jsonify({
            "success": False,
            "error": "Only PDF and DOCX files are supported."
        }), 400

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    unique_filename = uuid.uuid4().hex + extension
    file_path = os.path.join(UPLOAD_FOLDER, unique_filename)

    try:
        file.save(file_path)

        document_text = extract_document_text(file_path)

        if not document_text or not document_text.strip():
            os.remove(file_path)
            return jsonify({
                "success": False,
                "error": "No readable text found."
            }), 400

        if len(document_text) > 240000:
             return jsonify({
                 "success": False,
                 "error": "Document exceeds the 240,000-character limit."
            }), 400

        document_id = save_document(
            title=os.path.splitext(filename)[0],
            filename=filename,
            file_path=os.path.abspath(file_path),
            document_text=document_text
        )

        session["active_document_id"] = document_id

        return jsonify({
            "success": True,
            "document_id": document_id,
            "filename": filename,
            "message": "Document uploaded successfully. You can now ask questions."
        })

    except Exception:
        import traceback
        traceback.print_exc()

        if os.path.exists(file_path):
            os.remove(file_path)

        return jsonify({
            "success": False,
            "error": "Unable to process document."
        }), 500


def get_active_document():

    document_id = session.get("active_document_id")

    if not document_id:
        return None

    return get_document(document_id)


@document_chat_bp.route("/api/document-chat/ask", methods=["POST"])
def ask_document():

    document = get_active_document()

    if not document:
        return jsonify({
            "success": False,
            "error": "Please upload your document again."
        }), 400

    document_text = document["document_text"]

    data = request.get_json(silent=True) or {}
    question = data.get("question", "").strip()

    try:
        answer = answer_document_question(document_text, question)

        save_chat(document["id"], question, answer)

        return jsonify({
            "success": True,
            "answer": answer
        })

    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400

    except Exception:
        import traceback
        traceback.print_exc()

        return jsonify({
            "success": False,
            "error": "Unable to generate an answer. Please try again."
        }), 500


@document_chat_bp.route("/api/document-chat/summary", methods=["POST"])
def document_summary():

    document = get_active_document()

    if not document:
        return jsonify({
            "success": False,
            "error": "Please upload your document again."
        }), 400

    try:
        summary = generate_document_summary(document["document_text"])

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


@document_chat_bp.route("/api/document-chat/exam", methods=["POST"])
def document_exam():

    document = get_active_document()

    if not document:
        return jsonify({
            "success": False,
            "error": "Please upload your document again."
        }), 400

    try:
        material = generate_exam_material(document["document_text"])

        return jsonify({
            "success": True,
            "material": material
        })

    except Exception:
        import traceback
        traceback.print_exc()

        return jsonify({
            "success": False,
            "error": "Unable to generate exam material."
        }), 500


@document_chat_bp.route("/api/document-chat/history", methods=["GET"])
def document_history():

    document = get_active_document()

    if not document:
        return jsonify({
            "success": False,
            "error": "Please upload your document again."
        }), 400

    history = get_chat_history(document["id"])

    for item in history:
      if item.get("created_at"):
        item["created_at"] = item["created_at"].isoformat()

    return jsonify({
        "success": True,
        "history": history
    })


@document_chat_bp.route("/api/document-chat/delete", methods=["POST"])
def delete_active_document():

    document = get_active_document()

    if not document:
        return jsonify({
            "success": False,
            "error": "No active document found."
        }), 400

    try:
        file_path = delete_document(document["id"])

        if not file_path:
            return jsonify({
                "success": False,
                "error": "Document not found."
            }), 404

        # Delete uploaded file only if it is inside uploads/
        upload_folder = os.path.realpath(UPLOAD_FOLDER)
        actual_path = os.path.realpath(file_path)

        if (
            os.path.commonpath([upload_folder, actual_path]) == upload_folder
            and os.path.isfile(actual_path)
        ):
            os.remove(actual_path)

        session.pop("active_document_id", None)

        return jsonify({
            "success": True,
            "message": "Document deleted successfully."
        })

    except Exception:
        import traceback
        traceback.print_exc()

        return jsonify({
            "success": False,
            "error": "Unable to delete document."
        }), 500

@document_chat_bp.route("/api/document-chat/documents", methods=["GET"])
def list_documents():

    from database.db import get_db_connection

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT id, title, filename, category, status, created_at
            FROM documents
            ORDER BY created_at DESC
        """)

        documents = cursor.fetchall()

        for doc in documents:
            if doc.get("created_at"):
                doc["created_at"] = doc["created_at"].isoformat()

        return jsonify({
            "success": True,
            "documents": documents
        })

    finally:
        cursor.close()
        connection.close()


@document_chat_bp.route("/api/document-chat/download", methods=["POST"])
def download_study_material():

    data = request.get_json(silent=True) or {}

    title = data.get("title", "CollegeMate AI Study Notes")
    content = data.get("content", "").strip()

    if not content:
        return jsonify({
            "success": False,
            "error": "No content available to download."
        }), 400

    if len(content) > 200000:
        return jsonify({
            "success": False,
            "error": "Content is too large to export."
        }), 400

    try:
        temp_file = tempfile.NamedTemporaryFile(
            suffix=".pdf",
            delete=False
        )
        temp_path = temp_file.name
        temp_file.close()

        create_study_pdf(title, content, temp_path)

        return send_file(
            temp_path,
            as_attachment=True,
            download_name="CollegeMate_AI_Study_Notes.pdf",
            mimetype="application/pdf"
        )

    except Exception:
        import traceback
        traceback.print_exc()

        return jsonify({
            "success": False,
            "error": "Unable to create PDF."
        }), 500
