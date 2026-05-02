from flask import Blueprint, request, jsonify, render_template, current_app

exam_bp = Blueprint('exam', __name__)


@exam_bp.route('/')
def index():
    return render_template('index.html')


@exam_bp.route('/exams')
def exams_page():
    return render_template('exams.html')


@exam_bp.route('/exam/<exam_id>')
def exam_take_page(exam_id):
    return render_template('take_exam.html', exam_id=exam_id)


@exam_bp.route('/statistics/<exam_id>')
def statistics_page(exam_id):
    return render_template('statistics.html', exam_id=exam_id)


@exam_bp.route('/api/exams', methods=['GET'])
def get_exams():
    exams = current_app.exam_service.get_all_exams()
    return jsonify(exams)


@exam_bp.route('/api/exams', methods=['POST'])
def create_exam():
    data = request.get_json()
    exam = current_app.exam_service.create_exam(data)
    return jsonify(exam), 201


@exam_bp.route('/api/exams/<exam_id>/questions', methods=['GET'])
def get_exam_questions(exam_id):
    questions = current_app.exam_service.get_exam_questions(exam_id)
    for q in questions:
        q.pop('answer', None)
    return jsonify(questions)


@exam_bp.route('/api/exams/<exam_id>/submit', methods=['POST'])
def submit_exam(exam_id):
    data = request.get_json()
    data['exam_id'] = exam_id
    submission = current_app.exam_service.submit_exam(data)
    return jsonify(submission)


@exam_bp.route('/api/submissions', methods=['GET'])
def get_submissions():
    submissions = current_app.exam_service.get_all_submissions()
    return jsonify(submissions)


@exam_bp.route('/api/exams/<exam_id>/statistics', methods=['GET'])
def get_exam_statistics(exam_id):
    stats = current_app.exam_service.get_exam_statistics(exam_id)
    return jsonify(stats)
