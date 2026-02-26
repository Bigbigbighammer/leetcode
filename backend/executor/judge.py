"""
判题逻辑模块
"""
from typing import Dict, Any, List
from backend.executor.sandbox import sandbox, ExecutionResult
from backend.utils.db import get_test_cases, insert_submission
from backend.models.submission import Submission


class JudgeResult:
    """判题结果"""
    def __init__(self):
        self.status = 'Unknown'
        self.passed = 0
        self.total = 0
        self.runtime = 0
        self.memory = 0
        self.test_cases = []
        self.error_message = None


def judge_submission(
    problem_id: int,
    code: str,
    language: str
) -> JudgeResult:
    """
    判题主函数

    Args:
        problem_id: 题目ID
        code: 用户代码
        language: 编程语言

    Returns:
        JudgeResult: 判题结果
    """
    result = JudgeResult()

    try:
        # 获取测试用例
        test_cases = get_test_cases(problem_id, include_hidden=False)

        if not test_cases:
            result.status = 'No Test Cases'
            result.error_message = 'No test cases available for this problem'
            return result

        # 准备测试用例数据
        tc_list = [
            {
                'input': tc['input_data'],
                'expected_output': tc['expected_output']
            }
            for tc in test_cases
        ]

        result.total = len(tc_list)

        # 执行测试用例
        test_results = sandbox.execute_with_testcases(code, language, tc_list)
        result.test_cases = test_results

        # 统计结果
        passed = 0
        failed_status = None
        max_runtime = 0

        for tr in test_results:
            if tr['status'] == 'Accepted':
                passed += 1
            else:
                failed_status = tr['status']

            if tr['runtime']:
                max_runtime = max(max_runtime, tr['runtime'])

        result.passed = passed
        result.runtime = max_runtime

        # 判定最终状态
        if passed == result.total:
            result.status = 'Accepted'
        else:
            result.status = failed_status or 'Wrong Answer'
            result.error_message = f'{passed}/{result.total} test cases passed'

    except Exception as e:
        result.status = 'System Error'
        result.error_message = str(e)

    return result


def run_single_test(
    code: str,
    language: str,
    input_data: str
) -> Dict[str, Any]:
    """
    运行单个测试用例（不比对结果，仅运行）

    Args:
        code: 用户代码
        language: 编程语言
        input_data: 输入数据

    Returns:
        dict: 运行结果
    """
    execution_result = sandbox.execute(code, language, input_data)

    return {
        'success': execution_result.success,
        'output': execution_result.output,
        'error': execution_result.error,
        'runtime': execution_result.runtime,
        'status': 'Accepted' if execution_result.success else 'Runtime Error'
    }


def save_submission(
    problem_id: int,
    language: str,
    code: str,
    judge_result: JudgeResult
) -> int:
    """
    保存提交记录

    Args:
        problem_id: 题目ID
        language: 编程语言
        code: 用户代码
        judge_result: 判题结果

    Returns:
        int: 提交记录ID
    """
    submission_data = {
        'problem_id': problem_id,
        'language': language,
        'code': code,
        'status': judge_result.status,
        'runtime': judge_result.runtime,
        'memory': judge_result.memory,
        'error_message': judge_result.error_message
    }

    return insert_submission(submission_data)


def create_sample_testcases(problem_data: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    从题目数据中创建示例测试用例

    Args:
        problem_data: 题目数据

    Returns:
        list: 测试用例列表
    """
    test_cases = []

    example_testcases = problem_data.get('example_testcases', [])

    # 尝试解析示例
    import json
    for i, example in enumerate(example_testcases, 1):
        if isinstance(example, str):
            # 尝试从示例中提取输入输出
            lines = example.split('\n')
            if len(lines) >= 2:
                test_cases.append({
                    'input': lines[0].strip(),
                    'expected_output': lines[1].strip()
                })

    # 如果没有找到测试用例，创建默认的
    if not test_cases:
        test_cases.append({
            'input': '',
            'expected_output': ''
        })

    return test_cases
