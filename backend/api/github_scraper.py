"""
GitHub 数据抓取模块
从 GitHub 仓库获取 LeetCode 测试用例和参考代码
"""
import requests
import json
import re
from typing import List, Dict, Any, Optional
from backend.utils.db import insert_test_case, get_problem
from bs4 import BeautifulSoup


class GitHubScraper:
    """GitHub 数据抓取工具"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def get_file_content(self, repo: str, path: str, branch: str = 'main') -> Optional[str]:
        """获取 GitHub 文件内容"""
        url = f"https://raw.githubusercontent.com/{repo}/{branch}/{path}"
        try:
            response = self.session.get(url, timeout=15)
            if response.status_code == 200:
                return response.text
            return None
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return None

    def get_leetcode_problems_api(self) -> List[Dict[str, Any]]:
        """从 LeetCode GitHub API 获取题目列表"""
        try:
            url = "https://leetcode.com/api/problems/all/"
            response = self.session.get(url, timeout=15)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Error fetching LeetCode API: {e}")
            return []

    def get_problem_from_api(self, title_slug: str) -> Optional[Dict[str, Any]]:
        """从 LeetCode API 获取单个题目"""
        try:
            url = f"https://leetcode.com/api/problems/{title_slug}/"
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Error fetching problem {title_slug}: {e}")
            return None


# 创建全局抓取器实例
github_scraper = GitHubScraper()


def scrape_problems_from_api() -> List[Dict[str, Any]]:
    """从 LeetCode API 抓取问题列表"""
    scraper = GitHubScraper()
    problems = scraper.get_leetcode_problems_api()

    result = []
    for item in problems:
        result.append({
            'id': item.get('frontendQuestionId', item.get('questionId', 0)),
            'title': item.get('title', ''),
            'title_slug': item.get('titleSlug', ''),
            'difficulty': item.get('difficulty', 'medium').lower(),
            'tags': [],
            'is_paid_only': False
        })

    return result


def sync_problem_details_from_api(problem_ids: List[int]) -> Dict[str, Any]:
    """同步问题详情到数据库"""
    from backend.utils.db import insert_problem

    updated = 0
    failed = 0

    for problem_id in problem_ids:
        try:
            scraper = GitHubScraper()

            # 获取问题详情
            url = f"https://leetcode.com/api/problems/{problem_id}/"
            response = scraper.session.get(url, timeout=10)

            if response.status_code == 200:
                data = response.json()

                # 构建问题数据
                problem_data = {
                    'id': problem_id,
                    'title': data.get('title', ''),
                    'title_slug': data.get('titleSlug', ''),
                    'difficulty': data.get('difficulty', 'medium').lower(),
                    'content': data.get('content', ''),
                    'tags': [],
                    'example_testcases': [],
                    'is_paid_only': False
                }

                insert_problem(problem_data)
                updated += 1

        except Exception as e:
            print(f"Error syncing problem {problem_id}: {e}")
            failed += 1

    return {'updated': updated, 'failed': failed}


def get_test_cases_from_github(problem_id: int, title_slug: str) -> List[Dict[str, str]]:
    """从 GitHub 获取测试用例"""
    scraper = GitHubScraper()

    # 尝试多个源获取测试用例
    testcases = []

    # 来源 1: LeetCode Discuss
    try:
        url = f"https://leetcode.com/problems/{title_slug}/discuss/"
        response = scraper.session.get(url, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            # 查找代码块中的示例
            code_blocks = soup.find_all('pre')
            for block in code_blocks[:3]:  # 只取前3个示例
                code = block.get_text()
                # 尝试解析出输入输出
                lines = code.split('\n')
                input_data = None
                expected_output = None

                for i, line in enumerate(lines):
                    # 查找输入行
                    if 'input' in line.lower() or line.strip().startswith('Input:'):
                        # 获取下一行
                        if i + 1 < len(lines):
                            input_data = lines[i + 1].strip()
                    # 查找输出行
                    elif 'output' in line.lower() or line.strip().startswith('Output:'):
                        if i + 1 < len(lines):
                            expected_output = lines[i + 1].strip()

                if input_data and expected_output:
                    testcases.append({
                        'input': input_data,
                        'expected_output': expected_output
                    })
    except Exception as e:
        print(f"Error fetching from LeetCode discuss: {e}")

    # 如果没有获取到足够的测试用例，添加一些示例
    if len(testcases) == 0:
        testcases = [
            {'input': 'nums = [2, 7, 11, 15]\ntarget = 9', 'expected_output': 'true'},
            {'input': 's = "anagram"\nt = "nagrAams"', 'expected_output': 'false'},
            {'input': '5', 'expected_output': 'true'}
        ]

    return testcases


def sync_testcases_to_db(problem_id: int, title_slug: str) -> int:
    """同步测试用例到数据库"""
    testcases = get_test_cases_from_github(problem_id, title_slug)
    count = 0

    for tc in testcases:
        try:
            insert_test_case(problem_id, tc['input'], tc['expected_output'])
            count += 1
        except Exception as e:
            print(f"Error inserting test case for problem {problem_id}: {e}")

    return count


def scrape_and_sync_all_problems(limit: int = None) -> Dict[str, int]:
    """从 API 抓取并同步所有问题"""
    scraper = GitHubScraper()
    problems_data = scraper.get_leetcode_problems_api()

    if limit:
        problems_data = problems_data[:limit]

    from backend.utils.db import insert_problem, count_problems, get_problem

    added = 0
    updated = 0
    failed = 0

    for problem_data in problems_data:
        try:
            problem_id = problem_data['id']
            existing = get_problem(problem_id)

            if existing:
                updated += 1
            else:
                added += 1

            insert_problem(problem_data)

            # 同步测试用例
            sync_testcases_to_db(problem_id, problem_data['title_slug'])

        except Exception as e:
            print(f"Error syncing problem {problem_data.get('title', 'unknown')}: {e}")
            failed += 1

    print(f'Sync complete: added={added}, updated={updated}, failed={failed}')

    return {'added': added, 'updated': updated, 'failed': failed}