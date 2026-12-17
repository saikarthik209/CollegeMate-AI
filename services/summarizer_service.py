
from services.gemini_service import summarize_document
from database.db import get_db_connection


def generate_summary(document_text, document_name="Pasted Notes"):

    if not document_text or not document_text.strip():
        raise ValueError("Please provide valid notes.")

    # Generate summary using Gemini
    summary = summarize_document(document_text)

    # Save summary in MySQL
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO summaries
            (document_name, original_text, summary)
            VALUES (%s, %s, %s)
        """

        cursor.execute(
            query,
            (document_name, document_text, summary)
        )

        connection.commit()

        return summary

    except Exception:
        if connection:
            connection.rollback()
        raise

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
