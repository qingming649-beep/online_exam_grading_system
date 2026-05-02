# 在线考试自动判分系统

基于 Python Flask 的在线考试系统，支持单选题和判断题，提供自动判分和成绩统计功能。

## 项目结构

```
online_exam_grading_system/
├── app.py                      # Flask 应用入口
├── requirements.txt            # Python 依赖
├── README.md                   # 项目文档
│
├── app/
│   ├── data/                   # JSON 数据文件目录
│   │   ├── questions.json      # 题库数据
│   │   ├── exams.json          # 试卷数据
│   │   └── submissions.json    # 学生提交记录
│   │
│   ├── services/               # 业务逻辑层
│   │   ├── data_service.py     # 数据存储服务（JSON 读写）
│   │   ├── question_service.py # 题库管理服务
│   │   └── exam_service.py     # 考试、判分、统计服务
│   │
│   └── routes/                 # 路由层
│       ├── question_routes.py  # 题库管理 API
│       └── exam_routes.py      # 考试相关 API
│
└── templates/                  # 前端 HTML 模板
    ├── base.html               # 基础模板
    ├── index.html              # 首页
    ├── questions.html          # 题库管理页面
    ├── exams.html              # 试卷管理页面
    ├── take_exam.html          # 在线考试页面
    └── statistics.html         # 成绩统计页面
```

## 快速启动

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动服务

```bash
python app.py
```

访问 http://127.0.0.1:5000

### 3. 运行测试

```bash
python test_app.py
```

**测试说明：**
- 测试使用独立的临时数据目录（`tempfile.mkdtemp()`），不会读写 `app/data/` 目录
- 测试结束后自动清理临时目录
- 每次测试都是独立的数据环境，互不干扰
- 测试输出会打印详细的检查项（新增题目、创建试卷、提交答案、自动判分、平均分、错题率）
- 路由通过 `current_app.question_service` / `current_app.exam_service` 访问服务，此改动仅用于支持测试时注入独立的数据服务实例，不影响正常运行的业务逻辑

## 数据文件

所有数据存储在 `app/data/` 目录下的 JSON 文件中：

| 文件 | 说明 |
|------|------|
| `questions.json` | 题库，保存所有题目 |
| `exams.json` | 试卷，保存所有试卷配置 |
| `submissions.json` | 提交记录，保存学生考试答案和成绩 |

## 使用流程

### 题库管理

1. 访问 **题库管理** 页面
2. 选择题目类型（单选题/判断题）
3. 填写题目内容、选项、正确答案、分值、分类
4. 点击 **添加题目**

**题目类型说明：**
- **单选题**：需要填写选项（每行一个，如 `A. 选项1`），正确答案填写 A/B/C/D
- **判断题**：无需填写选项，正确答案填写 `true`（正确）或 `false`（错误）

### 试卷管理

1. 访问 **试卷管理** 页面
2. 填写试卷标题和描述
3. 从题库中选择要添加到试卷的题目
4. 点击 **创建试卷**

### 在线考试

1. 从试卷列表点击 **参加考试**
2. 输入学生姓名
3. 阅读题目并选择答案
4. 点击 **提交答案**

系统会自动判分并显示：
- 总得分
- 每道错题的正确答案

### 成绩统计

1. 从试卷列表点击 **查看统计**
2. 查看该试卷的统计信息：
   - 总提交次数
   - 平均分
   - 各题目的错题率排行

## API 接口

### 题库接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/questions` | 获取所有题目 |
| POST | `/api/questions` | 添加题目 |
| PUT | `/api/questions/<id>` | 更新题目 |
| DELETE | `/api/questions/<id>` | 删除题目 |

### 试卷接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/exams` | 获取所有试卷 |
| POST | `/api/exams` | 创建试卷 |
| GET | `/api/exams/<id>/questions` | 获取试卷题目 |
| POST | `/api/exams/<id>/submit` | 提交试卷答案 |
| GET | `/api/exams/<id>/statistics` | 获取试卷统计 |

## 后续扩展

- [ ] 学生登录认证
- [ ] 主观题人工评分
- [ ] 接入数据库
- [ ] 考试时间限制
- [ ] 多选题支持
