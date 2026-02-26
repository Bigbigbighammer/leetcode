"""
缓存工具模块
"""
import json
import time
from pathlib import Path
from typing import Any, Optional
from config import DATA_CACHE_PATH, CACHE_TTL

# 确保数据目录存在
DATA_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)


class FileCache:
    """基于文件的简单缓存"""

    def __init__(self, cache_file: Path = DATA_CACHE_PATH, ttl: int = CACHE_TTL):
        self.cache_file = cache_file
        self.ttl = ttl

    def _load_cache(self) -> dict:
        """加载缓存文件"""
        if not self.cache_file.exists():
            return {}

        try:
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}

    def _save_cache(self, cache_data: dict):
        """保存缓存到文件"""
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2)

    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        cache_data = self._load_cache()

        if key not in cache_data:
            return None

        entry = cache_data[key]

        # 检查是否过期
        if time.time() - entry.get('timestamp', 0) > self.ttl:
            del cache_data[key]
            self._save_cache(cache_data)
            return None

        return entry.get('data')

    def set(self, key: str, value: Any, ttl: int = None):
        """设置缓存值"""
        cache_data = self._load_cache()
        cache_data[key] = {
            'data': value,
            'timestamp': time.time(),
            'ttl': ttl or self.ttl
        }
        self._save_cache(cache_data)

    def delete(self, key: str):
        """删除缓存值"""
        cache_data = self._load_cache()
        if key in cache_data:
            del cache_data[key]
            self._save_cache(cache_data)

    def clear(self):
        """清空所有缓存"""
        if self.cache_file.exists():
            self.cache_file.unlink()


# 创建全局缓存实例
cache = FileCache()
