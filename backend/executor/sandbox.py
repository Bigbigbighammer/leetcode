"""
代码沙箱执行器
使用 subprocess 实现代码执行，带超时和资源限制
"""
import subprocess
import os
import tempfile
import shutil
import signal
import sys
from pathlib import Path
from typing import Tuple, Optional
from config import EXECUTION_TIMEOUT, EXECUTION_OUTPUT_LIMIT, TEMP_CODE_DIR
from backend.executor.language_config import (
    get_file_extension, get_execution_command
)


# 确保临时代码目录存在
TEMP_CODE_DIR.mkdir(parents=True, exist_ok=True)


class ExecutionResult:
    """执行结果"""
    def __init__(self):
        self.success = False
        self.output = ''
        self.error = ''
        self.runtime = 0  # 毫秒
        self.memory = 0  # KB
        self.exit_code = None


class Sandbox:
    """代码沙箱执行器"""

    def __init__(self, timeout: int = EXECUTION_TIMEOUT):
        self.timeout = timeout
        self.temp_dir = None

    def _create_temp_dir(self):
        """创建临时工作目录"""
        self.temp_dir = tempfile.mkdtemp(dir=TEMP_CODE_DIR)

    def _cleanup_temp_dir(self):
        """清理临时目录"""
        if self.temp_dir and os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
            self.temp_dir = None

    def _write_code_file(self, code: str, lang_key: str) -> str:
        """写入代码文件"""
        extension = get_file_extension(lang_key)
        if lang_key == 'java':
            filename = 'Solution.java'
        elif lang_key == 'cpp':
            filename = 'solution.cpp'
        elif lang_key == 'go':
            filename = 'main.go'
        else:
            filename = f'solution{extension}'

        filepath = os.path.join(self.temp_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(code)

        return filepath

    def _run_command(
        self,
        command: list,
        input_data: str = None,
        timeout: int = None
    ) -> Tuple[bool, str, str, int]:
        """执行命令"""
        timeout = timeout or self.timeout

        try:
            # Windows 下设置环境变量限制内存
            env = os.environ.copy()
            env.setdefault('PYTHONIOENCODING', 'utf-8')
            env.setdefault('PYTHONUTF8', '1')
            env.setdefault('LANG', 'C.UTF-8')
            env.setdefault('JAVA_TOOL_OPTIONS', '-Dfile.encoding=UTF-8')

            input_bytes = input_data.encode('utf-8') if input_data is not None else None

            # 执行命令
            result = subprocess.run(
                command,
                input=input_bytes,
                capture_output=True,
                text=False,
                timeout=timeout,
                cwd=self.temp_dir,
                env=env
            )

            success = result.returncode == 0
            output = result.stdout.decode('utf-8', errors='replace') if result.stdout is not None else ''
            error = result.stderr.decode('utf-8', errors='replace') if result.stderr is not None else ''
            exit_code = result.returncode

            return success, output, error, exit_code

        except subprocess.TimeoutExpired:
            return False, '', f'Execution timed out after {timeout} seconds', -1
        except Exception as e:
            return False, '', str(e), -1

    def execute(
        self,
        code: str,
        language: str,
        input_data: str = None
    ) -> ExecutionResult:
        """
        执行代码

        Args:
            code: 代码内容
            language: 语言标识
            input_data: 输入数据

        Returns:
            ExecutionResult: 执行结果
        """
        result = ExecutionResult()

        try:
            # 创建临时目录
            self._create_temp_dir()

            # 写入代码文件
            filepath = self._write_code_file(code, language)

            import time
            start_time = time.time()

            # 获取执行命令
            compile_cmd, run_cmd = get_execution_command(language, filepath)

            # 如果需要编译（C++, Java）
            if compile_cmd:
                success, output, error, exit_code = self._run_command(
                    compile_cmd, timeout=5
                )
                if not success:
                    result.error = f'Compilation Error:\n{error}'
                    result.success = False
                    return result

            # 运行代码
            success, output, error, exit_code = self._run_command(
                run_cmd, input_data=input_data
            )

            end_time = time.time()
            result.runtime = int((end_time - start_time) * 1000)  # 毫秒

            if success:
                result.success = True
                result.output = output
                result.exit_code = 0
            else:
                result.success = False
                result.output = output
                result.error = error or f'Exit code: {exit_code}'
                result.exit_code = exit_code

        except Exception as e:
            result.success = False
            result.error = str(e)

        finally:
            # 清理临时目录
            self._cleanup_temp_dir()

        return result

    def execute_with_testcases(
        self,
        code: str,
        language: str,
        test_cases: list
    ) -> list:
        """
        使用多个测试用例执行代码

        Args:
            code: 代码内容
            language: 语言标识
            test_cases: 测试用例列表，每个元素是 {'input': str, 'expected_output': str}

        Returns:
            list: 测试结果列表
        """
        results = []

        for i, tc in enumerate(test_cases, 1):
            execution_result = self.execute(code, language, tc['input'])

            test_result = {
                'test_case_id': i,
                'input': tc['input'],
                'expected_output': tc['expected_output'],
                'actual_output': execution_result.output.strip(),
                'status': 'Accepted' if execution_result.output.strip() == tc['expected_output'].strip() else 'Wrong Answer',
                'runtime': execution_result.runtime,
                'error': execution_result.error if not execution_result.success else None
            }

            if not execution_result.success:
                if 'timed out' in execution_result.error:
                    test_result['status'] = 'Time Limit Exceeded'
                elif 'exit code' in execution_result.error:
                    test_result['status'] = 'Runtime Error'

            results.append(test_result)

        return results


# 创建全局沙箱实例
sandbox = Sandbox()
