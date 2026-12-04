from flask import jsonify, request
from flask_login import login_required
from models import Department, Course, Material, Quiz
from routes import api_bp
from routes.helpers import has_department_access, is_staff
from routes.quiz_logic import grade_quiz, save_result


# REST API endpoint for overall university statistics
@api_bp.route('/api/stats')
def get_stats():
    return jsonify({
        'departments': Department.query.count(),
        'courses': Course.query.count(),
        'materials': Material.query.count(),
        'quizzes': Quiz.query.count()
    })


# REST API endpoint to fetch the study material list of one department
@api_bp.route('/api/materials/<int:dept_id>')
@login_required
def get_department_materials(dept_id):
    if not has_department_access(dept_id):
        return jsonify({'error': 'Access denied'}), 403
    materials_list = [
        {
            'id': m.id,
            'title': m.title,
            'description': m.description,
            'filename': m.original_filename,
            'file_type': m.file_type,
            'uploaded_at': m.uploaded_at.strftime('%Y-%m-%d %H:%M')
        }
        for m in Material.query.filter_by(department_id=dept_id).all()
    ]
    return jsonify({'department_id': dept_id, 'materials': materials_list})


# REST API endpoint to submit quiz answers as JSON
@api_bp.route('/api/quiz/<int:quiz_id>/submit', methods=['POST'])
@login_required
def submit_quiz_api(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return jsonify({'error': 'Quiz not found'}), 404
    if is_staff() or not has_department_access(quiz.department_id):
        return jsonify({'error': 'Access denied'}), 403
    data = request.get_json(silent=True) or {}
    answers = data.get('answers') if isinstance(data.get('answers'), dict) else {}
    score, total = grade_quiz(quiz, lambda q: answers.get(str(q.id), ''))
    result = save_result(quiz, score, total)
    return jsonify({
        'success': True,
        'quiz_id': quiz.id,
        'score': score,
        'total_marks': total,
        'percentage': round((score / total) * 100, 1) if total else 0,
        'status': result.status
    })
