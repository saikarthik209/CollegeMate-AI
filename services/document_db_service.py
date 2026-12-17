
from database.db import get_db_connection


def save_document(title, filename, file_path, document_text, uploaded_by=None):
    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
            INSERT INTO documents
            (title, filename, file_path, document_text, uploaded_by, status)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        cursor.execute(query, (
            title,
            filename,
            file_path,
            document_text,
            uploaded_by,
            "completed"
        ))

        document_id = cursor.lastrowid
        connection.commit()
        return document_id

    finally:
        cursor.close()
        connection.close()


def get_document(document_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM documents WHERE id = %s",
            (document_id,)
        )
        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


def save_chat(document_id, question, answer):
    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = """
            INSERT INTO document_chat_history
            (document_id, question, answer)
            VALUES (%s, %s, %s)
        """

        cursor.execute(query, (document_id, question, answer))
        connection.commit()

    finally:
        cursor.close()
        connection.close()


def get_chat_history(document_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT question, answer, created_at
            FROM document_chat_history
            WHERE document_id = %s
            ORDER BY created_at ASC
            """,
            (document_id,)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def delete_document(document_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT file_path FROM documents WHERE id = %s",
            (document_id,)
        )
        document = cursor.fetchone()

        if not document:
            return False

        cursor.execute(
            "DELETE FROM documents WHERE id = %s",
            (document_id,)
        )
        connection.commit()

        return document["file_path"]

    finally:
        cursor.close()
        connection.close()

