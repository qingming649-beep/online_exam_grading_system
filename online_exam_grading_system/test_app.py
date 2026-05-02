import unittest
import sys
import os
import tempfile
import shutil

sys.path.insert(0, os.path.dirname(__file__))


def create_test_app(temp_dir):
    from flask import Flask
    from app.routes.question_routes import question_bp
    from app.routes.exam_routes import exam_bp
    from app.services.data_service import DataService
    from app.services.question_service import QuestionService
    from app.services.exam_service import ExamService

    test_data_dir = os.path.join(temp_dir, str(id(temp_dir)))
    os.makedirs(test_data_dir, exist_ok=True)

    test_app = Flask(__name__, template_folder='../templates')
    data_service = DataService(test_data_dir)
    question_service = QuestionService(data_service)
    exam_service = ExamService(data_service, question_service)

    test_app.question_service = question_service
    test_app.exam_service = exam_service
    test_app.data_service = data_service

    test_app.register_blueprint(question_bp)
    test_app.register_blueprint(exam_bp)

    client = test_app.test_client()

    data_service.save_questions([])
    data_service.save_exams([])
    data_service.save_submissions([])

    return client, data_service


class TestQuestionAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.mkdtemp()
        print(f"\n{'='*60}")
        print(f"测试数据目录: {cls.temp_dir}")
        print(f"{'='*60}")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.temp_dir, ignore_errors=True)

    def setUp(self):
        self.client, self.data_service = create_test_app(self.temp_dir)

    def test_add_single_choice_question(self):
        print("\n[测试] 新增单选题")
        response = self.client.post('/api/questions', json={
            'type': 'single_choice',
            'content': '1+1=?',
            'options': ['A. 1', 'B. 2', 'C. 3', 'D. 4'],
            'answer': 'B',
            'score': 2,
            'category': '数学'
        })
        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        self.assertEqual(data['content'], '1+1=?')
        self.assertEqual(data['answer'], 'B')
        print(f"  ✓ 题目ID: {data['id']}")
        print(f"  ✓ 题目内容: {data['content']}")
        print(f"  ✓ 正确答案: {data['answer']}")

    def test_add_true_false_question(self):
        print("\n[测试] 新增判断题")
        response = self.client.post('/api/questions', json={
            'type': 'true_false',
            'content': 'Python是一种编程语言',
            'options': [],
            'answer': 'true',
            'score': 1,
            'category': '编程'
        })
        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        self.assertEqual(data['type'], 'true_false')
        self.assertEqual(data['answer'], 'true')
        print(f"  ✓ 题目ID: {data['id']}")
        print(f"  ✓ 题目类型: 判断题")
        print(f"  ✓ 正确答案: {data['answer']}")

    def test_get_all_questions(self):
        print("\n[测试] 获取题目列表")
        self.client.post('/api/questions', json={
            'type': 'single_choice',
            'content': '测试题',
            'options': ['A', 'B'],
            'answer': 'A',
            'score': 1,
            'category': '测试'
        })
        response = self.client.get('/api/questions')
        self.assertEqual(response.status_code, 200)
        questions = response.get_json()
        self.assertEqual(len(questions), 1)
        print(f"  ✓ 题库题目数: {len(questions)}")

    def test_delete_question(self):
        print("\n[测试] 删除题目")
        response = self.client.post('/api/questions', json={
            'type': 'single_choice',
            'content': '删除测试',
            'options': ['A', 'B'],
            'answer': 'A',
            'score': 1,
            'category': '测试'
        })
        qid = response.get_json()['id']
        response = self.client.delete(f'/api/questions/{qid}')
        self.assertEqual(response.status_code, 200)
        response = self.client.get('/api/questions')
        questions = response.get_json()
        ids = [q['id'] for q in questions]
        self.assertNotIn(qid, ids)
        print(f"  ✓ 删除成功")

    def test_get_categories(self):
        print("\n[测试] 获取题目分类")
        self.client.post('/api/questions', json={
            'type': 'single_choice',
            'content': '数学题',
            'options': ['A', 'B'],
            'answer': 'A',
            'score': 1,
            'category': '数学'
        })
        response = self.client.get('/api/categories')
        self.assertEqual(response.status_code, 200)
        categories = response.get_json()
        self.assertIn('数学', categories)
        print(f"  ✓ 分类列表: {categories}")


class TestExamAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.mkdtemp()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.temp_dir, ignore_errors=True)

    def setUp(self):
        self.client, self.data_service = create_test_app(self.temp_dir)

    def test_create_and_get_exam(self):
        print("\n[测试] 创建试卷")
        q_response = self.client.post('/api/questions', json={
            'type': 'single_choice',
            'content': '测试',
            'options': ['A', 'B'],
            'answer': 'A',
            'score': 2,
            'category': '测试'
        })
        qid = q_response.get_json()['id']

        response = self.client.post('/api/exams', json={
            'title': '测试试卷',
            'description': '描述',
            'question_ids': [qid]
        })
        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        self.assertEqual(data['title'], '测试试卷')
        exam_id = data['id']
        print(f"  ✓ 试卷ID: {exam_id}")
        print(f"  ✓ 试卷标题: {data['title']}")

        response = self.client.get('/api/exams')
        exams = response.get_json()
        self.assertEqual(len(exams), 1)
        print(f"  ✓ 试卷总数: {len(exams)}")

    def test_get_exam_questions_hides_answer(self):
        print("\n[测试] 获取试卷题目（验证答案已隐藏）")
        q_response = self.client.post('/api/questions', json={
            'type': 'single_choice',
            'content': '测试',
            'options': ['A', 'B'],
            'answer': 'A',
            'score': 2,
            'category': '测试'
        })
        qid = q_response.get_json()['id']

        exam_response = self.client.post('/api/exams', json={
            'title': '测试',
            'description': '',
            'question_ids': [qid]
        })
        exam_id = exam_response.get_json()['id']

        response = self.client.get(f'/api/exams/{exam_id}/questions')
        self.assertEqual(response.status_code, 200)
        questions = response.get_json()
        self.assertEqual(len(questions), 1)
        for q in questions:
            self.assertNotIn('answer', q)
        print(f"  ✓ 答案已隐藏（不返回 answer 字段）")


class TestSubmissionAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.mkdtemp()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.temp_dir, ignore_errors=True)

    def setUp(self):
        self.client, self.data_service = create_test_app(self.temp_dir)

    def test_submit_all_correct(self):
        print("\n[测试] 学生提交答案 - 全部正确")
        q1_response = self.client.post('/api/questions', json={
            'type': 'single_choice',
            'content': '1+1=?',
            'options': ['A. 1', 'B. 2', 'C. 3', 'D. 4'],
            'answer': 'B',
            'score': 2,
            'category': '数学'
        })
        q1_id = q1_response.get_json()['id']

        q2_response = self.client.post('/api/questions', json={
            'type': 'true_false',
            'content': 'Python是编程语言',
            'options': [],
            'answer': 'true',
            'score': 1,
            'category': '编程'
        })
        q2_id = q2_response.get_json()['id']

        exam_response = self.client.post('/api/exams', json={
            'title': '测试试卷',
            'description': '测试',
            'question_ids': [q1_id, q2_id]
        })
        exam_id = exam_response.get_json()['id']

        response = self.client.post(f'/api/exams/{exam_id}/submit', json={
            'student_name': '张三',
            'answers': {q1_id: 'B', q2_id: 'true'}
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print(f"  学生: 张三")
        print(f"  得分: {data['score']} / {data['total_score']}")
        self.assertEqual(data['score'], 3)
        self.assertEqual(data['total_score'], 3)
        self.assertEqual(len(data['correct_answers']), 2)
        self.assertEqual(len(data['wrong_answers']), 0)
        print(f"  ✓ 自动判分正确（满分）")

    def test_submit_partial_correct(self):
        print("\n[测试] 学生提交答案 - 部分正确")
        q_response = self.client.post('/api/questions', json={
            'type': 'single_choice',
            'content': '1+1=?',
            'options': ['A. 1', 'B. 2', 'C. 3', 'D. 4'],
            'answer': 'B',
            'score': 2,
            'category': '数学'
        })
        q_id = q_response.get_json()['id']

        exam_response = self.client.post('/api/exams', json={
            'title': '测试',
            'description': '',
            'question_ids': [q_id]
        })
        exam_id = exam_response.get_json()['id']

        response = self.client.post(f'/api/exams/{exam_id}/submit', json={
            'student_name': '李四',
            'answers': {q_id: 'A'}
        })
        data = response.get_json()
        print(f"  学生: 李四")
        print(f"  得分: {data['score']} / {data['total_score']}")
        print(f"  错题详情: ")
        for w in data['wrong_answers']:
            print(f"    - 正确答案: {w['correct_answer']}, 学生答案: {w['user_answer']}")
        self.assertEqual(data['score'], 0)
        self.assertEqual(len(data['wrong_answers']), 1)
        print(f"  ✓ 自动判分正确")

    def test_submit_all_wrong(self):
        print("\n[测试] 学生提交答案 - 全部错误")
        q1_response = self.client.post('/api/questions', json={
            'type': 'single_choice',
            'content': '题1',
            'options': ['A', 'B'],
            'answer': 'A',
            'score': 2,
            'category': '测试'
        })
        q1_id = q1_response.get_json()['id']

        q2_response = self.client.post('/api/questions', json={
            'type': 'true_false',
            'content': '题2',
            'options': [],
            'answer': 'true',
            'score': 1,
            'category': '测试'
        })
        q2_id = q2_response.get_json()['id']

        exam_response = self.client.post('/api/exams', json={
            'title': '测试',
            'description': '',
            'question_ids': [q1_id, q2_id]
        })
        exam_id = exam_response.get_json()['id']

        response = self.client.post(f'/api/exams/{exam_id}/submit', json={
            'student_name': '王五',
            'answers': {q1_id: 'B', q2_id: 'false'}
        })
        data = response.get_json()
        print(f"  学生: 王五")
        print(f"  得分: {data['score']} / {data['total_score']}")
        print(f"  错题数: {len(data['wrong_answers'])}")
        self.assertEqual(data['score'], 0)
        self.assertEqual(len(data['wrong_answers']), 2)
        print(f"  ✓ 自动判分正确")

    def test_get_submissions(self):
        print("\n[测试] 获取提交记录")
        q_response = self.client.post('/api/questions', json={
            'type': 'single_choice',
            'content': '测试',
            'options': ['A', 'B'],
            'answer': 'A',
            'score': 1,
            'category': '测试'
        })
        q_id = q_response.get_json()['id']

        exam_response = self.client.post('/api/exams', json={
            'title': '测试',
            'description': '',
            'question_ids': [q_id]
        })
        exam_id = exam_response.get_json()['id']

        self.client.post(f'/api/exams/{exam_id}/submit', json={
            'student_name': '学生1',
            'answers': {q_id: 'A'}
        })
        self.client.post(f'/api/exams/{exam_id}/submit', json={
            'student_name': '学生2',
            'answers': {q_id: 'A'}
        })

        response = self.client.get('/api/submissions')
        submissions = response.get_json()
        print(f"  提交记录数: {len(submissions)}")
        for s in submissions:
            print(f"  - {s['student_name']}: {s['score']}/{s['total_score']}")
        self.assertEqual(len(submissions), 2)
        print(f"  ✓ 提交记录正确")


class TestStatisticsAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.mkdtemp()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.temp_dir, ignore_errors=True)

    def setUp(self):
        self.client, self.data_service = create_test_app(self.temp_dir)

    def test_exam_statistics(self):
        print("\n[测试] 按试卷统计平均分和错题率")
        q1_response = self.client.post('/api/questions', json={
            'type': 'single_choice',
            'content': '题目1',
            'options': ['A', 'B'],
            'answer': 'A',
            'score': 2,
            'category': '测试'
        })
        q1_id = q1_response.get_json()['id']

        q2_response = self.client.post('/api/questions', json={
            'type': 'true_false',
            'content': '题目2',
            'options': [],
            'answer': 'true',
            'score': 1,
            'category': '测试'
        })
        q2_id = q2_response.get_json()['id']

        exam_response = self.client.post('/api/exams', json={
            'title': '统计测试',
            'description': '',
            'question_ids': [q1_id, q2_id]
        })
        exam_id = exam_response.get_json()['id']

        self.client.post(f'/api/exams/{exam_id}/submit', json={
            'student_name': '学生1',
            'answers': {q1_id: 'A', q2_id: 'true'}
        })
        self.client.post(f'/api/exams/{exam_id}/submit', json={
            'student_name': '学生2',
            'answers': {q1_id: 'B', q2_id: 'true'}
        })
        self.client.post(f'/api/exams/{exam_id}/submit', json={
            'student_name': '学生3',
            'answers': {q1_id: 'B', q2_id: 'false'}
        })

        response = self.client.get(f'/api/exams/{exam_id}/statistics')
        self.assertEqual(response.status_code, 200)
        stats = response.get_json()
        print(f"  总提交次数: {stats['total_submissions']}")
        print(f"  平均分: {stats['average_score']}")
        print(f"  错题率:")
        for qid, info in stats['wrong_question_rates'].items():
            print(f"    - {info['content']}: {info['wrong_rate']}%")

        self.assertEqual(stats['total_submissions'], 3)
        self.assertAlmostEqual(stats['average_score'], 1.33, places=2)
        self.assertIn(q1_id, stats['wrong_question_rates'])
        self.assertIn(q2_id, stats['wrong_question_rates'])

        q1_wrong_rate = stats['wrong_question_rates'][q1_id]['wrong_rate']
        self.assertEqual(q1_wrong_rate, 66.67)
        print(f"  ✓ 平均分和错题率计算正确")


if __name__ == '__main__':
    unittest.main(verbosity=2)
