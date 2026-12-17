
from flask import Blueprint, render_template, request, session
from services.quiz_service import generate_quiz
import secrets

quiz_bp = Blueprint("quiz", __name__)

# Temporary server-side storage for generated quizzes
active_quizzes = {}


@quiz_bp.route("/quiz", methods=["GET", "POST"])
def quiz_home():

    questions = None
    topic = ""
    error = None

    if request.method == "POST":

        topic = request.form.get("topic", "").strip()
        difficulty = request.form.get("difficulty", "Medium")

        try:
            count = int(request.form.get("count", 5))

            if not topic or len(topic) > 150:
                raise ValueError("Enter a topic up to 150 characters.")

            questions = generate_quiz(topic, difficulty, count)

            # Store the full quiz on the server
            quiz_id = secrets.token_urlsafe(16)
            active_quizzes[quiz_id] = questions

            # Store only the small ID in the browser session
            session["active_quiz_id"] = quiz_id
            
            print("QUIZ SAVED:", quiz_id)
            print("SESSION AFTER SAVE:", dict(session))

        except ValueError as e:
            error = str(e)

        except Exception as e:
            print("Quiz generation error:", e)
            error = "Unable to generate quiz. Please try again."

    return render_template(
        "quiz.html",
        questions=questions,
        topic=topic,
        error=error
    )


@quiz_bp.route("/quiz/submit", methods=["POST"])
def quiz_submit():

    quiz_id = session.get("active_quiz_id")
    print("QUIZ ID RECEIVED:", quiz_id)
    print("SESSION AT SUBMIT:", dict(session))
    print("QUIZ EXISTS:", quiz_id in active_quizzes if quiz_id else False)
    questions = active_quizzes.get(quiz_id)

    if not questions:
        return "No active quiz found. Generate a new quiz.", 400

    score = 0
    results = []

    for index, question in enumerate(questions):

        selected = request.form.get(f"answer_{index}")
        correct = question["correct_answer"]

        is_correct = selected == correct

        if is_correct:
            score += 1

        results.append({
            "question": question["question"],
            "options": question["options"],
            "selected": selected,
            "correct_answer": correct,
            "is_correct": is_correct,
            "explanation": question["explanation"]
        })

    # Remove the completed quiz
    active_quizzes.pop(quiz_id, None)
    session.pop("active_quiz_id", None)

    return render_template(
        "quiz_result.html",
        score=score,
        total=len(questions),
        results=results
    )
