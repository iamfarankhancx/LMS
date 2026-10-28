# Import jsonify and request functions from Flask framework for returning JSON responses
from flask import jsonify, request

# Import login_required and current_user from Flask-Login
from flask_login import login_required, current_user

# Import db instance and database models
from models import db, Department, Course, Material, Quiz, Question, QuizResult

# Import api blueprint from routes package
from routes import api_bp


# Define API route endpoint '/api/stats' returning institute system statistics as JSON
@api_bp.route('/api/stats')
def get_stats():
    # Count total number of institute departments in database
    dept_count = Department.query.count()
    # Count total number of courses offered across all fields
    course_count = Course.query.count()
    # Count total number of uploaded study materials (PDFs/PPTs)
    material_count = Material.query.count()
    # Count total number of generated quizzes
    quiz_count = Quiz.query.count()

    # Return JSON payload containing calculated system metrics
    return jsonify({
        'departments': dept_count,
        'courses': course_count,
        'materials': material_count,
        'quizzes': quiz_count
    })


# Define API route endpoint '/api/materials/<int:dept_id>' returning materials list for a department
@api_bp.route('/api/materials/<int:dept_id>')
def get_department_materials(dept_id):
    # Query database for materials belonging to specified department ID
    materials = Material.query.filter_by(department_id=dept_id).all()
    # Construct array of material dictionary objects
    materials_list = [
        {
            'id': m.id,
            'title': m.title,
            'description': m.description,
            'filename': m.original_filename,
            'file_type': m.file_type,
            'uploaded_at': m.uploaded_at.strftime('%Y-%m-%d %H:%M')
        }
        for m in materials
    ]
    # Return JSON response containing materials list payload
    return jsonify({'department_id': dept_id, 'materials': materials_list})


# Define API route endpoint '/api/quiz/<int:quiz_id>/submit' for AJAX interactive quiz evaluation
@api_bp.route('/api/quiz/<int:quiz_id>/submit', methods=['POST'])
@login_required
def submit_quiz_api(quiz_id):
    # Retrieve JSON payload from incoming AJAX POST request
    data = request.get_json() or {}
    # Retrieve student answers object map from JSON payload
    answers = data.get('answers', {})

    # Fetch quiz object from database or return error JSON
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        # Return 404 error response if quiz ID does not exist
        return jsonify({'error': 'Quiz not found'}), 404

    # Fetch all questions for this quiz
    questions = Question.query.filter_by(quiz_id=quiz_id).all()
    # Initialize student earned score counter
    score = 0
    # Store total question count
    total_questions = len(questions)

    # Loop through each question to verify student selected choice
    for q in questions:
        # Extract student answer for question string ID
        student_choice = answers.get(str(q.id), '').upper()
        # Compare student choice against correct option answer key
        if student_choice == q.correct_option:
            # Add question marks to earned score
            score += q.marks

    # Calculate status ('PASSED' if score >= 50% threshold)
    status = 'PASSED' if total_questions > 0 and (score / total_questions) >= 0.5 else 'FAILED'

    # Record quiz result in SQL database
    result = QuizResult(
        quiz_id=quiz.id,
        student_id=current_user.id,
        score=score,
        total_marks=total_questions,
        status=status
    )

    # Add and commit result to database
    db.session.add(result)
    db.session.commit()

    # Return calculated score and result status as JSON response payload
    return jsonify({
        'success': True,
        'quiz_id': quiz.id,
        'score': score,
        'total_marks': total_questions,
        'percentage': round((score / total_questions) * 100, 1) if total_questions > 0 else 0,
        'status': status
    })
