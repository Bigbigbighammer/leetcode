"""
题目模型
"""
from dataclasses import dataclass, asdict
from typing import List, Optional


@dataclass
class Problem:
    """题目数据模型"""
    id: int
    title: str
    title_slug: str
    difficulty: Optional[str] = None
    content: Optional[str] = None
    tags: List[str] = None
    example_testcases: List[str] = None
    is_paid_only: bool = False

    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if self.example_testcases is None:
            self.example_testcases = []

    def to_dict(self) -> dict:
        """转换为字典"""
        data = asdict(self)
        # 转换列表为 JSON 兼容格式
        data['tags'] = self.tags
        data['example_testcases'] = self.example_testcases
        return data

    @classmethod
    def from_dict(cls, data: dict) -> 'Problem':
        """从字典创建实例"""
        return cls(
            id=data['id'],
            title=data['title'],
            title_slug=data['title_slug'],
            difficulty=data.get('difficulty'),
            content=data.get('content'),
            tags=data.get('tags', []),
            example_testcases=data.get('example_testcases', []),
            is_paid_only=data.get('is_paid_only', False)
        )
