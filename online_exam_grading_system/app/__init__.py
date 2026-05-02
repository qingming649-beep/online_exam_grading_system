from flask import Flask
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')

from app.services.data_service import DataService
from app.services.question_service import QuestionService
from app.services.exam_service import ExamService

data_service = DataService(DATA_DIR)
question_service = QuestionService(data_service)
exam_service = ExamService(data_service, question_service)

from app.routes.question_routes import question_bp
from app.routes.exam_routes import exam_bp

flask_app = Flask(__name__, template_folder='../templates')
flask_app.data_service = data_service
flask_app.question_service = question_service
flask_app.exam_service = exam_service

flask_app.register_blueprint(question_bp)
flask_app.register_blueprint(exam_bp)

app = flask_app
