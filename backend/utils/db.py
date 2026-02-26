"""
数据库工具模块
"""
import sqlite3
import json
from pathlib import Path
from typing import List, Dict, Optional, Any
from contextlib import contextmanager
from config import DATABASE_PATH

# 确保数据库目录存在
DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)


@contextmanager
def get_db_connection():
    """获取数据库连接上下文管理器"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def init_db():
    """初始化数据库表结构"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # 创建题目表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS problems (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                title_slug TEXT NOT NULL UNIQUE,
                difficulty TEXT,
                content TEXT,
                tags TEXT,
                example_testcases TEXT,
                is_paid_only INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 创建测试用例表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS test_cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                problem_id INTEGER NOT NULL,
                input_data TEXT NOT NULL,
                expected_output TEXT NOT NULL,
                is_hidden INTEGER DEFAULT 0,
                FOREIGN KEY (problem_id) REFERENCES problems(id) ON DELETE CASCADE
            )
        ''')

        # 创建提交记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                problem_id INTEGER NOT NULL,
                language TEXT NOT NULL,
                code TEXT NOT NULL,
                status TEXT NOT NULL,
                runtime INTEGER,
                memory INTEGER,
                error_message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (problem_id) REFERENCES problems(id) ON DELETE CASCADE
            )
        ''')

        # 创建索引
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_problems_title_slug ON problems(title_slug)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_problems_difficulty ON problems(difficulty)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_test_cases_problem_id ON test_cases(problem_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_submissions_problem_id ON submissions(problem_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_submissions_created_at ON submissions(created_at)')


# ==================== Problem CRUD 操作 ====================

def insert_problem(problem_data: Dict[str, Any]) -> int:
    """插入或更新题目"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # 序列化列表字段
        tags = json.dumps(problem_data.get('tags', []))

        # 先尝试更新
        cursor.execute('''
            UPDATE problems
            SET title=?, title_slug=?, difficulty=?, content=?, tags=?, example_testcases=?, is_paid_only=?, updated_at=CURRENT_TIMESTAMP
            WHERE id=?
        ''', (
            problem_data['title'],
            problem_data['title_slug'],
            problem_data.get('difficulty'),
            problem_data.get('content', ''),
            tags,
            json.dumps(problem_data.get('example_testcases', [])),
            problem_data.get('is_paid_only', 0),
            problem_data['id']
        ))

        # 如果更新了行数，返回
        if cursor.rowcount > 0:
            return problem_data['id']

        # 否则插入新行
        cursor.execute('''
            INSERT INTO problems
            (id, title, title_slug, difficulty, content, tags, example_testcases, is_paid_only, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ''', (
            problem_data['id'],
            problem_data['title'],
            problem_data['title_slug'],
            problem_data.get('difficulty'),
            problem_data.get('content', ''),
            tags,
            json.dumps(problem_data.get('example_testcases', [])),
            problem_data.get('is_paid_only', 0)
        ))

        return cursor.lastrowid


def get_problem(problem_id: int) -> Optional[Dict[str, Any]]:
    """根据 ID 获取题目"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM problems WHERE id = ?', (problem_id,))
        row = cursor.fetchone()

        if row:
            return dict(row)
        return None


def get_problem_by_slug(slug: str) -> Optional[Dict[str, Any]]:
    """根据 title_slug 获取题目"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM problems WHERE title_slug = ?', (slug,))
        row = cursor.fetchone()

        if row:
            return dict(row)
        return None


def get_problems(
    limit: int = None,
    offset: int = 0,
    difficulty: str = None,
    search: str = None
) -> List[Dict[str, Any]]:
    """获取题目列表"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        query = 'SELECT id, title, title_slug, difficulty FROM problems WHERE 1=1'
        params = []

        if difficulty:
            query += ' AND difficulty = ?'
            params.append(difficulty)

        if search:
            query += ' AND title LIKE ?'
            params.append(f'%{search}%')

        query += ' ORDER BY id ASC'

        if limit:
            query += ' LIMIT ?'
            params.append(limit)
            if offset:
                query += ' OFFSET ?'
                params.append(offset)

        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]


def count_problems(difficulty: str = None, search: str = None) -> int:
    """统计题目数量"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        query = 'SELECT COUNT(*) as count FROM problems WHERE 1=1'
        params = []

        if difficulty:
            query += ' AND difficulty = ?'
            params.append(difficulty)

        if search:
            query += ' AND title LIKE ?'
            params.append(f'%{search}%')

        cursor.execute(query, params)
        return cursor.fetchone()['count']


# ==================== TestCase CRUD 操作 ====================

def delete_test_cases(problem_id: int) -> None:
    """删除题目的所有测试用例"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM test_cases WHERE problem_id = ?', (problem_id,))


def insert_test_case(problem_id: int, input_data: str, expected_output: str, is_hidden: bool = False) -> int:
    """插入测试用例"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO test_cases (problem_id, input_data, expected_output, is_hidden)
            VALUES (?, ?, ?, ?)
        ''', (problem_id, input_data, expected_output, 1 if is_hidden else 0))
        return cursor.lastrowid


def get_test_cases(problem_id: int, include_hidden: bool = False) -> List[Dict[str, Any]]:
    """获取题目的测试用例"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        query = 'SELECT * FROM test_cases WHERE problem_id = ?'
        if not include_hidden:
            query += ' AND is_hidden = 0'
        query += ' ORDER BY id ASC'

        cursor.execute(query, (problem_id,))
        return [dict(row) for row in cursor.fetchall()]


# ==================== Submission CRUD 操作 ====================

def insert_submission(submission_data: Dict[str, Any]) -> int:
    """插入提交记录"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO submissions
            (problem_id, language, code, status, runtime, memory, error_message)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            submission_data['problem_id'],
            submission_data['language'],
            submission_data['code'],
            submission_data['status'],
            submission_data.get('runtime'),
            submission_data.get('memory'),
            submission_data.get('error_message')
        ))
        return cursor.lastrowid


def get_submission(submission_id: int) -> Optional[Dict[str, Any]]:
    """根据 ID 获取提交记录"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM submissions WHERE id = ?', (submission_id,))
        row = cursor.fetchone()

        if row:
            return dict(row)
        return None


def get_submissions(
    problem_id: int = None,
    limit: int = None,
    offset: int = 0
) -> List[Dict[str, Any]]:
    """获取提交记录列表"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        query = 'SELECT * FROM submissions WHERE 1=1'
        params = []

        if problem_id:
            query += ' AND problem_id = ?'
            params.append(problem_id)

        query += ' ORDER BY created_at DESC'

        if limit:
            query += ' LIMIT ?'
            params.append(limit)
            if offset:
                query += ' OFFSET ?'
                params.append(offset)

        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]


def get_recent_submissions(limit: int = 10) -> List[Dict[str, Any]]:
    """获取最近的提交记录"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.*, p.title as problem_title
            FROM submissions s
            LEFT JOIN problems p ON s.problem_id = p.id
            ORDER BY s.created_at DESC
            LIMIT ?
        ''', (limit,))
        return [dict(row) for row in cursor.fetchall()]


def count_submissions(problem_id: int = None) -> int:
    """统计提交记录数量"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        query = 'SELECT COUNT(*) as count FROM submissions WHERE 1=1'
        params = []

        if problem_id:
            query += ' AND problem_id = ?'
            params.append(problem_id)

        cursor.execute(query, params)
        return cursor.fetchone()['count']
