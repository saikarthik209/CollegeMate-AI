
from services.gemini_service import client, MODEL_NAME
from services.document_service import split_text_into_chunks


MAX_DOCUMENT_SIZE = 240000


def generate_ai_response(prompt):

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return response.text


def answer_document_question(document_text, question):

    if not document_text or not document_text.strip():
        raise ValueError("No readable document text found.")

    if len(document_text) > MAX_DOCUMENT_SIZE:
        raise ValueError("Document exceeds the 240,000-character limit.")

    if not question or not question.strip():
        raise ValueError("Please enter a question.")

    if len(question) > 2000:
        raise ValueError("Your question is too long.")

    chunks = split_text_into_chunks(document_text)

    answers = []

    for index, chunk in enumerate(chunks):

        prompt = f"""
        You are CollegeMate AI.

        Answer the student's question using ONLY this
        section of the uploaded document.

        If the section does not contain the answer,
        say that the information is not present in this section.

        DOCUMENT SECTION:
        {chunk}

        STUDENT QUESTION:
        {question}
        """

        answer = generate_ai_response(prompt)

        answers.append(
            f"DOCUMENT SECTION {index + 1}:\n{answer}"
        )

    final_prompt = f"""
    Combine the following answers into one clear,
    accurate answer for the student.

    Remove repetition.
    Use headings and bullet points where useful.
    Do not add unsupported information.
    If the document does not contain the answer,
    clearly explain that.

    QUESTION:
    {question}

    SECTION ANSWERS:
    {"".join(answers)}
    """

    return generate_ai_response(final_prompt)


def generate_document_summary(document_text):

    if not document_text or not document_text.strip():
        raise ValueError("No readable document text found.")

    if len(document_text) > MAX_DOCUMENT_SIZE:
        raise ValueError("Document exceeds the 240,000-character limit.")

    chunks = split_text_into_chunks(document_text)
    summaries = []

    for index, chunk in enumerate(chunks):

        prompt = f"""
        Summarize this section of student study material.

        Include:
        1. Main topics
        2. Important concepts
        3. Key definitions
        4. Important examination points

        Use simple language.
        Do not invent information.

        DOCUMENT SECTION:
        {chunk}
        """

        summary = generate_ai_response(prompt)

        summaries.append(
            f"SECTION {index + 1} SUMMARY:\n{summary}"
        )

    final_prompt = f"""
    Create one complete, organized study summary
    from these section summaries.

    Include:
    1. Document overview
    2. Topic-wise summary
    3. Important concepts and definitions
    4. Examination points
    5. Quick revision notes
    6. Conclusion

    Avoid repetition and use simple language.
    Do not add information not supported by the summaries.

    SECTION SUMMARIES:
    {"".join(summaries)}
    """

    return generate_ai_response(final_prompt)


def generate_exam_material(document_text):

    if not document_text or not document_text.strip():
        raise ValueError("No readable document text found.")

    if len(document_text) > MAX_DOCUMENT_SIZE:
        raise ValueError("Document exceeds the 240,000-character limit.")

    chunks = split_text_into_chunks(document_text)
    study_material = []

    for index, chunk in enumerate(chunks):

        prompt = f"""
        Extract important academic concepts, definitions
        and examination topics from this document section.

        DOCUMENT SECTION:
        {chunk}
        """

        material = generate_ai_response(prompt)

        study_material.append(
            f"SECTION {index + 1}:\n{material}"
        )

    final_prompt = f"""
    Based on the following extracted study material,
    prepare examination material.

    Generate:
    1. Five 2-mark questions with answers.
    2. Five 5-mark questions with answers.
    3. Five 10-mark questions with structured answers.
    4. Ten important definitions.
    5. Ten last-minute revision points.

    Use simple academic language.
    Avoid repetition.
    Do not invent facts.

    STUDY MATERIAL:
    {"".join(study_material)}
    """

    return generate_ai_response(final_prompt)
