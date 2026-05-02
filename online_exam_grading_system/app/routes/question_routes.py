from flask import Blueprint, request, jsonify, render_template, current_app

question_bp = Blueprint('question', __name__)


@question_bp.route('/questions')
def questions_page():
    return render_template('questions.html')


@question_bp.route('/api/questions', methods=['GET'])
def get_questions():
    questions = current_app.question_service.get_all_questions()
    return jsonify(questions)


@question_bp.route('/api/questions', methods=['POST'])
def add_question():
    data = request.get_json()
    question = current_app.question_service.add_question(data)
    return jsonify(question), 201


@question_bp.route('/api/questions/<question_id>', methods=['PUT'])
def update_question(question_id):
    data = request.get_json()
    question = current_app.question_service.update_question(question_id, data)
    if question:
        return jsonify(question)
    return jsonify({'error': 'Question not found'}), 404


@question_bp.route('/api/questions/<question_id>', methods=['DELETE'])
def delete_question(question_id):
    success = current_app.question_service.delete_question(question_id)
    if success:
        return jsonify({'success': True})
    return jsonify({'error': 'Question not found'}), 404


@question_bp.route('/api/categories', methods=['GET'])
def get_categories():
    categories = current_app.question_service.get_categories()
    return jsonify(categories)
