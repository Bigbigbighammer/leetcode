"""
语言配置模块
定义各语言的模板代码和执行命令
"""
from config import SUPPORTED_LANGUAGES


def get_language(lang_key: str) -> dict:
    """获取语言配置"""
    return SUPPORTED_LANGUAGES.get(lang_key)


def get_language_list() -> list:
    """获取所有支持的语言列表"""
    return [
        {
            'id': key,
            'name': value['name'],
            'extension': value['extension']
        }
        for key, value in SUPPORTED_LANGUAGES.items()
    ]


def get_template(lang_key: str) -> str:
    """获取语言模板代码"""
    lang = get_language(lang_key)
    return lang['template'] if lang else ''


def get_execution_command(lang_key: str, file_path: str) -> list:
    """获取执行命令"""
    lang = get_language(lang_key)
    if not lang:
        return []

    if lang_key == 'java':
        # Java 需要先编译
        compile_cmd = ['javac', '-encoding', 'UTF-8', file_path]
        run_cmd = ['java', '-Dfile.encoding=UTF-8', '-cp', '.', 'Solution']
        return compile_cmd, run_cmd
    elif lang_key == 'cpp':
        # C++ 需要先编译
        output_file = file_path.replace('.cpp', '')
        compile_cmd = ['g++', file_path, '-o', output_file, '-O2']
        run_cmd = [output_file]
        return compile_cmd, run_cmd
    elif lang_key == 'go':
        # Go 直接运行
        return None, ['go', 'run', file_path]
    else:
        # Python 和 JavaScript 直接运行
        return None, lang['command'] + [file_path]


def get_file_extension(lang_key: str) -> str:
    """获取语言文件扩展名"""
    lang = get_language(lang_key)
    return lang['extension'] if lang else '.txt'


def get_memory_limit(lang_key: str) -> int:
    """获取语言内存限制 (MB)"""
    limits = {
        'python': 256,
        'java': 512,
        'cpp': 512,
        'javascript': 512,
        'go': 512
    }
    return limits.get(lang_key, 256)
