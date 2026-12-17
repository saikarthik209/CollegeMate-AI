
import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")

client = genai.Client(api_key=API_KEY)


def summarize_document(document_text):

    if not document_text or not document_text.strip():
        raise ValueError("No readable text found in the document.")

    if len(document_text) > 60000:
        raise ValueError(
            "Document is too large. Please upload a shorter document."
        )

    prompt = f"""
    You are CollegeMate AI, an academic study assistant.

    Summarize the following student study material.

    Include:

    1. Document overview
    2. Important topics
    3. Key concepts and definitions
    4. Important points for examinations
    5. Short conclusion

    Use clear headings and simple language.
    Do not invent information absent from the document.

    STUDY MATERIAL:
    {document_text}
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty summary.")

    return response.text
