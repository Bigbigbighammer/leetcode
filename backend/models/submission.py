"""
提交记录模型
"""
from dataclasses import dataclass, asdict
from typing import Optional
from datetime import datetime


@dataclass
class Submission:
    """提交记录数据模型"""
    id: Optional[int]
    problem_id: int
    language: str
    code: str
    status: str  # 'Accepted', 'Wrong Answer', 'Runtime Error', 'Time Limit Exceeded'
    runtime: Optional[int] = None  # 毫秒
    memory: Optional[int] = None  # KB
    error_message: Optional[str] = None
    created_at: Optional[str] = None

    def to_dict(self) -> dict:
        """转换为字典"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'Submission':
        """从字典创建实例"""
        return cls(
            id=data.get('id'),
            problem_id=data['problem_id'],
            language=data['language'],
            code=data['code'],
            status=data['status'],
            runtime=data.get('runtime'),
            memory=data.get('memory'),
            error_message=data.get('error_message'),
            created_at=data.get('created_at')
        )
