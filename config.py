"""
应用配置文件
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# 基础路径
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')

# Flask 配置
SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
DEBUG = True

# 数据库配置
DATABASE_PATH = BASE_DIR / 'database' / 'leetcode.db'
DATA_CACHE_PATH = BASE_DIR / 'data' / 'problems.json'

# LeetCode API 配置
LEETCODE_API_URL = 'https://leetcode.com/graphql'
LEETCODE_CN_API_URL = 'https://leetcode.cn/graphql'

# ACM AI 格式化配置
ACM_AI_ENDPOINT = os.environ.get('ACM_AI_ENDPOINT', '')
ACM_AI_API_KEY = os.environ.get('ACM_AI_API_KEY', '')
ACM_AI_MODEL = os.environ.get('ACM_AI_MODEL', 'gpt-4o-mini')

# GitHub 数据源配置
GITHUB_PROBLEMS_REPO = 'https://github.com/LeetCode-OpenSource/leetcode-problems'
GITHUB_SOLUTIONS_REPO = 'https://github.com/azl397985856/leetcode'

# 代码执行配置
EXECUTION_TIMEOUT = 10  # 秒
EXECUTION_OUTPUT_LIMIT = 65536  # 字节
TEMP_CODE_DIR = BASE_DIR / 'data' / 'temp_code'

# 分页配置
PROBLEMS_PER_PAGE = 20
SUBMISSIONS_PER_PAGE = 50

# 前端静态文件配置
STATIC_FOLDER = 'frontend/static'
TEMPLATE_FOLDER = 'frontend/templates'

# 缓存配置
CACHE_TTL = 3600  # 缓存时间（秒）

# 支持的编程语言
SUPPORTED_LANGUAGES = {
    'python': {
        'id': 'python3',
        'name': 'Python 3',
        'extension': '.py',
        'command': ['python'],
        'template': '''# ACM 模式 - 从标准输入读取
import sys

def main():
    # 读取所有输入
    data = sys.stdin.read().strip().split()
    # TODO: 根据题目要求处理输入

    # 输出结果
    print("")

if __name__ == "__main__":
    main()
'''
    },
    'java': {
        'id': 'java',
        'name': 'Java',
        'extension': '.java',
        'command': ['javac'],
        'run_command': ['java', '-cp', '.', 'Solution'],
        'template': '''import java.util.*;

public class Solution {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        // TODO: 根据题目要求处理输入

        // 输出结果
        System.out.println();
        sc.close();
    }
}
'''
    },
    'cpp': {
        'id': 'cpp',
        'name': 'C++',
        'extension': '.cpp',
        'command': ['g++'],
        'run_command': ['./solution'],
        'template': '''#include <iostream>
#include <vector>
#include <string>
using namespace std;

int main() {
    // TODO: 根据题目要求处理输入

    // 输出结果
    cout << "" << endl;
    return 0;
}
'''
    },
    'javascript': {
        'id': 'javascript',
        'name': 'JavaScript (Node.js)',
        'extension': '.js',
        'command': ['node'],
        'template': '''// ACM 模式 - 从标准输入读取
const readline = require('readline');

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout
});

let input = [];
rl.on('line', (line) => {
    input.push(line);
}).on('close', () => {
    // TODO: 根据题目要求处理输入

    // 输出结果
    console.log();
});
'''
    },
    'go': {
        'id': 'go',
        'name': 'Go',
        'extension': '.go',
        'command': ['go', 'run'],
        'template': '''package main

import (
    "bufio"
    "fmt"
    "os"
)

func main() {
    scanner := bufio.NewScanner(os.Stdin)
    // TODO: 根据题目要求处理输入

    // 输出结果
    fmt.Println("")
}
'''
    }
}
