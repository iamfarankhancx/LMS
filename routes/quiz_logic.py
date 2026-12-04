"""Marking of quizzes, used by the quiz page and by the JSON API."""
from flask_login import current_user
from models import db, QuizResult


def grade_quiz(quiz, answer_of):
    """Return (score, total marks). answer_of(question) gives the answer of the student."""
    score = total = 0
    for q in quiz.questions:
        marks = q.marks or 1
        total += marks
        answer = str(answer_of(q) or '').strip()
        if q.correct_option in ('A', 'B', 'C', 'D'):
            correct = answer.upper() == q.correct_option
        else:
            correct = bool(answer) and answer.lower() == (q.option_a or '').strip().lower()
        if correct:
            score += marks
    return score, total


def save_result(quiz, score, total):
    result = QuizResult(
        quiz_id=quiz.id, student_id=current_user.id, score=score, total_marks=total,
        status='PASSED' if total and score / total >= 0.5 else 'FAILED'
    )
    db.session.add(result)
    db.session.commit()
    return result
