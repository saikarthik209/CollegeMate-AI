
import pymupdf
from docx import Document
import os


def extract_pdf_text(file_path):
    text = []

    with pymupdf.open(file_path) as pdf:
        for page in pdf:
            page_text = page.get_text()

            if page_text.strip():
                text.append(page_text)

    return "\n".join(text).strip()


def extract_docx_text(file_path):
    document = Document(file_path)

    text = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text.append(paragraph.text)

    # Extract tables
    for table in document.tables:
        for row in table.rows:
            text.append(
                " | ".join(cell.text.strip() for cell in row.cells)
            )

    return "\n".join(text).strip()


def extract_document_text(file_path):

    if not os.path.isfile(file_path):
        raise ValueError("File not found.")

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        return extract_pdf_text(file_path)

    elif extension == ".docx":
        return extract_docx_text(file_path)

    else:
        raise ValueError("Only PDF and DOCX files are supported.")


def split_text_into_chunks(text, chunk_size=12000, overlap=500):

    if not text or not text.strip():
        raise ValueError("Document contains no readable text.")

    chunks = []
    start = 0

    while start < len(text):

        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks
