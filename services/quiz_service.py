
import json
from services.gemini_service import client, MODEL_NAME


def generate_quiz(topic, difficulty="Medium", count=5):

    if not topic or not topic.strip():
        raise ValueError("Please enter a topic.")

    if difficulty not in ["Easy", "Medium", "Hard"]:
        raise ValueError("Invalid difficulty level.")

    if count not in [5, 10, 15, 20]:
        raise ValueError("Choose 5, 10, 15 or 20 questions.")

    prompt = f"""
    You are CollegeMate AI, an academic quiz generator.

    Generate exactly {count} multiple-choice questions.

    Topic: {topic}
    Difficulty: {difficulty}

    Requirements:
    - Each question must have four options.
    - Only one option must be correct.
    - Include a clear explanation.
    - Avoid duplicate questions.
    - Keep questions academically accurate.

    Return ONLY valid JSON in this format:

    {{
      "questions": [
        {{
          "question": "Question text",
          "options": {{
            "A": "Option A",
            "B": "Option B",
            "C": "Option C",
            "D": "Option D"
          }},
          "correct_answer": "A",
          "explanation": "Explanation of the answer"
        }}
      ]
    }}
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    data = json.loads(response.text)

    questions = data.get("questions", [])

    if len(questions) != count:
        raise ValueError("Gemini did not generate the requested number of questions.")

    for question in questions:
        if (
            not question.get("question")
            or set(question.get("options", {}).keys()) != {"A", "B", "C", "D"}
            or question.get("correct_answer") not in {"A", "B", "C", "D"}
            or not question.get("explanation")
        ):
            raise ValueError("Gemini returned an invalid question format.")

    return questions
