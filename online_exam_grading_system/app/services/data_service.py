import json
import os
from typing import Dict, List, Any


class DataService:
    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)

    def _get_file_path(self, filename: str) -> str:
        return os.path.join(self.data_dir, filename)

    def _read_json(self, filename: str, default: Any = None) -> Any:
        filepath = self._get_file_path(filename)
        if not os.path.exists(filepath):
            return default or {}
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return default or {}

    def _write_json(self, filename: str, data: Any) -> bool:
        filepath = self._get_file_path(filename)
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except IOError:
            return False

    def get_questions(self) -> List[Dict]:
        return self._read_json('questions.json', [])

    def save_questions(self, questions: List[Dict]) -> bool:
        return self._write_json('questions.json', questions)

    def get_exams(self) -> List[Dict]:
        return self._read_json('exams.json', [])

    def save_exams(self, exams: List[Dict]) -> bool:
        return self._write_json('exams.json', exams)

    def get_submissions(self) -> List[Dict]:
        return self._read_json('submissions.json', [])

    def save_submissions(self, submissions: List[Dict]) -> bool:
        return self._write_json('submissions.json', submissions)
