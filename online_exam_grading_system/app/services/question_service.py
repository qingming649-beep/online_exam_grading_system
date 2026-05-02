from typing import Dict, List, Optional
import uuid
from datetime import datetime


class QuestionService:
    def __init__(self, data_service):
        self.data_service = data_service

    def get_all_questions(self) -> List[Dict]:
        return self.data_service.get_questions()

    def get_question_by_id(self, question_id: str) -> Optional[Dict]:
        questions = self.get_all_questions()
        for q in questions:
            if q.get('id') == question_id:
                return q
        return None

    def add_question(self, question_data: Dict) -> Dict:
        questions = self.get_all_questions()
        question = {
            'id': str(uuid.uuid4()),
            'type': question_data.get('type', 'single_choice'),
            'content': question_data.get('content', ''),
            'options': question_data.get('options', []),
            'answer': question_data.get('answer', ''),
            'score': question_data.get('score', 1),
            'category': question_data.get('category', ''),
            'created_at': datetime.now().isoformat()
        }
        questions.append(question)
        self.data_service.save_questions(questions)
        return question

    def update_question(self, question_id: str, question_data: Dict) -> Optional[Dict]:
        questions = self.get_all_questions()
        for i, q in enumerate(questions):
            if q.get('id') == question_id:
                questions[i].update({
                    'type': question_data.get('type', q['type']),
                    'content': question_data.get('content', q['content']),
                    'options': question_data.get('options', q.get('options', [])),
                    'answer': question_data.get('answer', q['answer']),
                    'score': question_data.get('score', q['score']),
                    'category': question_data.get('category', q.get('category', ''))
                })
                self.data_service.save_questions(questions)
                return questions[i]
        return None

    def delete_question(self, question_id: str) -> bool:
        questions = self.get_all_questions()
        initial_length = len(questions)
        questions = [q for q in questions if q.get('id') != question_id]
        if len(questions) != initial_length:
            self.data_service.save_questions(questions)
            return True
        return False

    def get_questions_by_category(self, category: str) -> List[Dict]:
        return [q for q in self.get_all_questions() if q.get('category') == category]

    def get_categories(self) -> List[str]:
        questions = self.get_all_questions()
        categories = list({q.get('category', '') for q in questions})
        return [c for c in categories if c]
