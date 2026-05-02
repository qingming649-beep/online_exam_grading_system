from typing import Dict, List, Optional
import uuid
from datetime import datetime


class ExamService:
    def __init__(self, data_service, question_service):
        self.data_service = data_service
        self.question_service = question_service

    def get_all_exams(self) -> List[Dict]:
        return self.data_service.get_exams()

    def get_exam_by_id(self, exam_id: str) -> Optional[Dict]:
        exams = self.get_all_exams()
        for e in exams:
            if e.get('id') == exam_id:
                return e
        return None

    def create_exam(self, exam_data: Dict) -> Dict:
        exams = self.get_all_exams()
        exam = {
            'id': str(uuid.uuid4()),
            'title': exam_data.get('title', ''),
            'description': exam_data.get('description', ''),
            'question_ids': exam_data.get('question_ids', []),
            'created_at': datetime.now().isoformat()
        }
        exams.append(exam)
        self.data_service.save_exams(exams)
        return exam

    def get_exam_questions(self, exam_id: str) -> List[Dict]:
        exam = self.get_exam_by_id(exam_id)
        if not exam:
            return []
        questions = []
        for qid in exam.get('question_ids', []):
            q = self.question_service.get_question_by_id(qid)
            if q:
                questions.append(q)
        return questions

    def grade_submission(self, submission: Dict) -> Dict:
        exam = self.get_exam_by_id(submission.get('exam_id'))
        if not exam:
            return {'score': 0, 'total_score': 0, 'correct_answers': [], 'wrong_answers': []}

        questions = self.get_exam_questions(submission.get('exam_id'))
        answers = submission.get('answers', {})
        total_score = 0
        obtained_score = 0
        correct = []
        wrong = []

        for q in questions:
            qid = q.get('id')
            total_score += q.get('score', 0)
            user_answer = answers.get(qid)
            correct_answer = q.get('answer')

            if user_answer == correct_answer:
                obtained_score += q.get('score', 0)
                correct.append(qid)
            else:
                wrong.append({
                    'question_id': qid,
                    'question_content': q.get('content'),
                    'user_answer': user_answer,
                    'correct_answer': correct_answer
                })

        return {
            'score': obtained_score,
            'total_score': total_score,
            'correct_answers': correct,
            'wrong_answers': wrong
        }

    def submit_exam(self, submission_data: Dict) -> Dict:
        submissions = self.data_service.get_submissions()
        submission = {
            'id': str(uuid.uuid4()),
            'exam_id': submission_data.get('exam_id'),
            'student_name': submission_data.get('student_name', ''),
            'answers': submission_data.get('answers', {}),
            'submitted_at': datetime.now().isoformat()
        }

        grading_result = self.grade_submission(submission)
        submission.update(grading_result)
        submissions.append(submission)
        self.data_service.save_submissions(submissions)
        return submission

    def get_all_submissions(self) -> List[Dict]:
        return self.data_service.get_submissions()

    def get_submissions_by_exam(self, exam_id: str) -> List[Dict]:
        return [s for s in self.get_all_submissions() if s.get('exam_id') == exam_id]

    def get_exam_statistics(self, exam_id: str) -> Dict:
        submissions = self.get_submissions_by_exam(exam_id)
        if not submissions:
            return {
                'total_submissions': 0,
                'average_score': 0,
                'wrong_question_rates': {}
            }

        total_score = sum(s.get('score', 0) for s in submissions)
        average_score = total_score / len(submissions) if submissions else 0

        questions = self.get_exam_questions(exam_id)
        wrong_question_rates = {}

        for q in questions:
            qid = q.get('id')
            wrong_count = 0
            for s in submissions:
                if qid in [w.get('question_id') for w in s.get('wrong_answers', [])]:
                    wrong_count += 1
            rate = wrong_count / len(submissions) * 100 if submissions else 0
            wrong_question_rates[qid] = {
                'content': q.get('content'),
                'wrong_rate': round(rate, 2)
            }

        return {
            'total_submissions': len(submissions),
            'average_score': round(average_score, 2),
            'wrong_question_rates': wrong_question_rates
        }
