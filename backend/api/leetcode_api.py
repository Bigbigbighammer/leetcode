"""
LeetCode API 封装模块
使用 LeetCode CN GraphQL API 作为主要数据源
"""
from typing import List, Dict, Any, Optional
from backend.utils.db import init_db, insert_problem, get_problem, count_problems, get_problems
from backend.utils.db import insert_test_case, delete_test_cases
from backend.utils.db import get_test_cases
from backend.api.test import get_leetcode_cn_problems, get_leetcode_cn_problem, extract_testcases_from_description
from backend.api.acm_formatter import format_problem_acm

# 确保数据库已初始化
init_db()


def parse_problem_list_data(problem_data: Dict[str, Any]) -> Dict[str, Any]:
    """解析题目列表数据（兼容 GraphQL 返回格式）"""
    # GraphQL 返回 questionFrontendId 为字符串，如 "1"
    frontend_id = (
        problem_data.get('questionFrontendId') or
        problem_data.get('frontendQuestionId') or
        problem_data.get('questionId') or
        problem_data.get('id') or 0
    )
    try:
        frontend_id = int(frontend_id)
    except (TypeError, ValueError):
        frontend_id = 0

    return {
        'id': frontend_id,
        'title': problem_data.get('translatedTitle') or problem_data.get('title', ''),
        'title_slug': problem_data.get('titleSlug', ''),
        'difficulty': problem_data.get('difficulty', 'Medium').lower(),
        'tags': [tag.get('name', '') for tag in problem_data.get('topicTags', [])],
        'is_paid_only': problem_data.get('isPaidOnly', problem_data.get('paidOnly', False))
    }


def parse_problem_detail_data(detail_data: Dict[str, Any]) -> Dict[str, Any]:
    """解析题目详情数据"""
    content = detail_data.get('translatedContent', detail_data.get('content', ''))

    # 从题目内容中提取测试用例
    example_testcases = extract_testcases_from_description(content)

    # 如果没有从内容中提取到测试用例，尝试使用 exampleTestcases 字段
    if not example_testcases and detail_data.get('exampleTestcases'):
        example_testcases_raw = detail_data.get('exampleTestcases', '')
        if isinstance(example_testcases_raw, str) and example_testcases_raw.strip():
            example_testcases = [{'input': example_testcases_raw, 'expected_output': ''}]

    formatted = format_problem_acm(detail_data, content, example_testcases)

    return {
        'title': detail_data.get('translatedTitle', detail_data.get('title', '')),
        'title_slug': detail_data.get('titleSlug', ''),
        'content': formatted.get('content', content),
        'difficulty': detail_data.get('difficulty', 'medium').lower(),
        'tags': [tag.get('name', '') for tag in detail_data.get('topicTags', [])],
        'example_testcases': formatted.get('example_testcases', example_testcases)
    }


def sync_problems(limit: int = None) -> Dict[str, int]:
    """同步题目数据到数据库"""
    print("开始从 LeetCode CN API 获取题目列表...")

    # 从 LeetCode CN API 获取题目列表
    try:
        problems_data = get_leetcode_cn_problems()
    except Exception as e:
        print(f"LeetCode CN API 请求失败: {e}")
        problems_data = []

    # 如果获取失败，使用示例数据
    if not problems_data:
        print("API 获取失败，使用内置示例数据")
        problems_data = _create_sample_problems()

    # 应用限制
    if limit and len(problems_data) > limit:
        problems_data = problems_data[:limit]
        print(f"限制同步前 {limit} 个题目")

    # 同步到数据库
    added = 0
    updated = 0
    failed = 0

    for problem_data in problems_data:
        try:
            parsed = parse_problem_list_data(problem_data)

            # 先检查是否已存在
            existing = get_problem(parsed['id'])

            if existing:
                updated += 1
            else:
                added += 1

            # 使用 insert_problem 函数来插入
            insert_problem(parsed)

            # 每10个输出一次进度
            if (added + updated + failed) % 10 == 0:
                print(f"  已处理 {added + updated + failed}/{len(problems_data)} 个题目...")

        except Exception as e:
            print(f"Error syncing problem {problem_data.get('title', 'unknown')}: {e}")
            failed += 1

    print(f'同步完成: 新增={added}, 更新={updated}, 失败={failed}')
    return {'added': added, 'updated': updated, 'failed': failed}


def _create_sample_problems() -> List[Dict[str, Any]]:
    """创建精简的示例题目数据（当 API 不可用时使用）"""
    return [
        {'questionFrontendId': 1, 'title': 'Two Sum', 'titleSlug': 'two-sum', 'difficulty': 'Easy', 'topicTags': [{'name': 'Array'}, {'name': 'Hash Table'}], 'paidOnly': False},
        {'questionFrontendId': 9, 'title': 'Palindrome Number', 'titleSlug': 'palindrome-number', 'difficulty': 'Easy', 'topicTags': [{'name': 'Math'}], 'paidOnly': False},
        {'questionFrontendId': 13, 'title': 'Roman to Integer', 'titleSlug': 'roman-to-integer', 'difficulty': 'Easy', 'topicTags': [{'name': 'String'}, {'name': 'Math'}], 'paidOnly': False},
        {'questionFrontendId': 14, 'title': 'Longest Common Prefix', 'titleSlug': 'longest-common-prefix', 'difficulty': 'Easy', 'topicTags': [{'name': 'String'}], 'paidOnly': False},
        {'questionFrontendId': 20, 'title': 'Valid Parentheses', 'titleSlug': 'valid-parentheses', 'difficulty': 'Easy', 'topicTags': [{'name': 'String'}, {'name': 'Stack'}], 'paidOnly': False},
        {'questionFrontendId': 2, 'title': 'Add Two Numbers', 'titleSlug': 'add-two-numbers', 'difficulty': 'Medium', 'topicTags': [{'name': 'Linked List'}, {'name': 'Math'}], 'paidOnly': False},
        {'questionFrontendId': 3, 'title': 'Longest Substring Without Repeating Characters', 'titleSlug': 'longest-substring-without-repeating-characters', 'difficulty': 'Medium', 'topicTags': [{'name': 'String'}, {'name': 'Sliding Window'}], 'paidOnly': False},
        {'questionFrontendId': 5, 'title': 'Longest Palindromic Substring', 'titleSlug': 'longest-palindromic-substring', 'difficulty': 'Medium', 'topicTags': [{'name': 'String'}, {'name': 'Dynamic Programming'}], 'paidOnly': False},
        {'questionFrontendId': 4, 'title': 'Median of Two Sorted Arrays', 'titleSlug': 'median-of-two-sorted-arrays', 'difficulty': 'Hard', 'topicTags': [{'name': 'Array'}, {'name': 'Binary Search'}], 'paidOnly': False},
        {'questionFrontendId': 10, 'title': 'Regular Expression Matching', 'titleSlug': 'regular-expression-matching', 'difficulty': 'Hard', 'topicTags': [{'name': 'String'}, {'name': 'Dynamic Programming'}], 'paidOnly': False},
    ]


def get_leetcode_problems() -> List[Dict[str, Any]]:
    """获取题目列表"""
    count = count_problems()
    if count == 0:
        print("数据库为空，开始同步题目...")
        result = sync_problems()
        print(f"同步结果: added={result.get('added', 0)}, updated={result.get('updated', 0)}, failed={result.get('failed', 0)}")
    else:
        print(f"数据库已有 {count} 个题目")

    return get_problems()


def sync_all_problems() -> Dict[str, int]:
    """同步所有题目"""
    return sync_problems()


def _refresh_example_testcases(problem_id: int, example_testcases: List[Dict[str, Any]]) -> None:
    """刷新题目的示例测试用例到 test_cases 表"""
    if not example_testcases:
        return

    delete_test_cases(problem_id)

    for tc in example_testcases:
        if isinstance(tc, dict):
            input_data = str(tc.get('input', '')).strip()
            expected_output = str(tc.get('expected_output', '')).strip()
        else:
            input_data = str(tc).strip()
            expected_output = ''

        if input_data or expected_output:
            insert_test_case(problem_id, input_data, expected_output, is_hidden=False)


def get_problem_data(problem_id: int) -> Optional[Dict[str, Any]]:
    """获取题目数据，包括详情和测试用例"""
    problem = get_problem(problem_id)

    if not problem:
        return None

    # 解析示例测试用例（DB 里可能是 JSON 字符串）
    if isinstance(problem.get('example_testcases'), str):
        try:
            import json
            problem['example_testcases'] = json.loads(problem['example_testcases'])
        except Exception:
            problem['example_testcases'] = []

    # 如果已有示例但没有测试用例记录，先写入测试用例表
    if problem.get('example_testcases') and not get_test_cases(problem_id, include_hidden=False):
        _refresh_example_testcases(problem_id, problem.get('example_testcases', []))

    # 如果没有内容或示例，尝试从 API 获取详细信息
    if not problem.get('content') or not problem.get('example_testcases'):
        print(f"从 API 获取题目 {problem_id} 的详细信息...")
        try:
            detail = get_leetcode_cn_problem(problem['title_slug'])
            if detail:
                parsed = parse_problem_detail_data(detail)

                # 更新数据库
                problem['content'] = parsed['content']
                problem['example_testcases'] = parsed['example_testcases']
                problem['tags'] = parsed['tags']

                # 保存到数据库
                insert_problem(problem)

                # 刷新测试用例表
                _refresh_example_testcases(problem_id, parsed.get('example_testcases', []))

                print(f"成功获取题目详情: {problem.get('title')}")
            else:
                print(f"未能从 API 获取题目详情")
        except Exception as e:
            print(f"从 API 获取题目 {problem_id} 详情失败: {e}")

    return problem
