"""
LeetCode ACM Mode Online Editor
Flask 应用入口
"""
import os
from flask import Flask, render_template, request, jsonify
from config import STATIC_FOLDER, TEMPLATE_FOLDER, TEMP_CODE_DIR
from backend.utils.db import init_db, get_problem, get_problems, count_problems, get_submissions, count_submissions
from backend.api.leetcode_api import sync_all_problems, get_problem_data
from backend.executor.judge import judge_submission, run_single_test, save_submission
from backend.executor.language_config import get_language_list, get_template

# 创建 Flask 应用
app = Flask(
    __name__,
    static_folder=STATIC_FOLDER,
    template_folder=TEMPLATE_FOLDER
)

app.secret_key = 'dev-secret-key-change-in-production'

# 确保必要的目录存在
TEMP_CODE_DIR.mkdir(parents=True, exist_ok=True)


@app.before_request
def initialize_database():
    """在首次请求前初始化数据库"""
    if not hasattr(app, '_db_initialized'):
        init_db()
        app._db_initialized = True


# ==================== 页面路由 ====================

@app.route('/')
def index():
    """首页 - 题目列表"""
    page = request.args.get('page', 1, type=int)
    difficulty = request.args.get('difficulty')
    search = request.args.get('search', '')

    per_page = 100
    offset = (page - 1) * per_page

    problems = get_problems(limit=per_page, offset=offset, difficulty=difficulty, search=search)
    total = count_problems(difficulty=difficulty, search=search)
    total_pages = (total + per_page - 1) // per_page

    return render_template(
        'index.html',
        problems=problems,
        page=page,
        total_pages=total_pages,
        total=total,
        difficulty=difficulty,
        search=search
    )


@app.route('/problem/<int:problem_id>')
def problem(problem_id):
    """题目详情 / 编辑器页面"""
    problem_data = get_problem(problem_id)

    if not problem_data:
        return "Problem not found", 404

    languages = get_language_list()

    return render_template(
        'problem.html',
        problem=problem_data,
        languages=languages
    )


@app.route('/submissions')
def submissions():
    """提交历史页面"""
    page = request.args.get('page', 1, type=int)
    problem_id = request.args.get('problem_id', type=int)

    per_page = 20
    offset = (page - 1) * per_page

    submissions_data = get_submissions(limit=per_page, offset=offset, problem_id=problem_id)
    total = count_submissions(problem_id=problem_id)
    total_pages = (total + per_page - 1) // per_page

    return render_template(
        'submissions.html',
        submissions=submissions_data,
        page=page,
        total_pages=total_pages,
        total=total,
        problem_id=problem_id
    )


# ==================== API 路由 ====================

@app.route('/api/problems')
def api_problems():
    """API: 获取题目列表"""
    difficulty = request.args.get('difficulty')
    search = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 100, type=int)

    offset = (page - 1) * per_page

    problems = get_problems(limit=per_page, offset=offset, difficulty=difficulty, search=search)
    total = count_problems(difficulty=difficulty, search=search)

    return jsonify({
        'success': True,
        'data': problems,
        'total': total,
        'page': page,
        'per_page': per_page
    })


@app.route('/api/problems/<int:problem_id>')
def api_problem_detail(problem_id):
    """API: 获取题目详情"""
    problem_data = get_problem_data(problem_id)

    if not problem_data:
        return jsonify({
            'success': False,
            'error': 'Problem not found'
        }), 404

    # 解析标签
    import json
    if isinstance(problem_data.get('tags'), str):
        problem_data['tags'] = json.loads(problem_data['tags'])

    if isinstance(problem_data.get('example_testcases'), str):
        problem_data['example_testcases'] = json.loads(problem_data['example_testcases'])

    return jsonify({
        'success': True,
        'data': problem_data
    })


@app.route('/api/problems/sync', methods=['POST'])
def api_sync_problems():
    """API: 同步题目数据"""
    try:
        result = sync_all_problems()
        return jsonify({
            'success': True,
            'data': result
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/submit', methods=['POST'])
def api_submit():
    """API: 提交代码并判题"""
    data = request.get_json()

    problem_id = data.get('problem_id')
    language = data.get('language')
    code = data.get('code')

    if not all([problem_id, language, code]):
        return jsonify({
            'success': False,
            'error': 'Missing required fields'
        }), 400

    # 判题
    judge_result = judge_submission(problem_id, code, language)

    # 保存提交记录
    submission_id = save_submission(problem_id, language, code, judge_result)

    return jsonify({
        'success': True,
        'data': {
            'submission_id': submission_id,
            'status': judge_result.status,
            'passed': judge_result.passed,
            'total': judge_result.total,
            'runtime': judge_result.runtime,
            'memory': judge_result.memory,
            'test_cases': judge_result.test_cases,
            'error_message': judge_result.error_message
        }
    })


@app.route('/api/run', methods=['POST'])
def api_run():
    """API: 运行代码（不提交）"""
    data = request.get_json()

    language = data.get('language')
    code = data.get('code')
    input_data = data.get('input', '')

    if not all([language, code]):
        return jsonify({
            'success': False,
            'error': 'Missing required fields'
        }), 400

    # 运行代码
    result = run_single_test(code, language, input_data)

    return jsonify({
        'success': True,
        'data': result
    })


@app.route('/api/submissions')
def api_submissions():
    """API: 获取提交历史"""
    problem_id = request.args.get('problem_id', type=int)
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    offset = (page - 1) * per_page

    submissions_data = get_submissions(limit=per_page, offset=offset, problem_id=problem_id)
    total = count_submissions(problem_id=problem_id)

    return jsonify({
        'success': True,
        'data': submissions_data,
        'total': total,
        'page': page,
        'per_page': per_page
    })


@app.route('/api/languages')
def api_languages():
    """API: 获取支持的语言列表"""
    return jsonify({
        'success': True,
        'data': get_language_list()
    })


@app.route('/api/template/<language>')
def api_template(language):
    """API: 获取语言模板代码"""
    template_code = get_template(language)
    if not template_code:
        return jsonify({
            'success': False,
            'error': 'Language not supported'
        }), 400

    return jsonify({
        'success': True,
        'data': {
            'language': language,
            'code': template_code
        }
    })


# ==================== 错误处理 ====================

@app.errorhandler(404)
def not_found(error):
    """404 错误处理"""
    return render_template('base.html', error='Page not found'), 404


@app.errorhandler(500)
def internal_error(error):
    """500 错误处理"""
    return render_template('base.html', error='Internal server error'), 500


if __name__ == '__main__':
    # 初始化数据库
    init_db()

    # 启动应用
    app.run(debug=True, host='0.0.0.0', port=5000)
