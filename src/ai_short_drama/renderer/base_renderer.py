"""渲染器基类"""
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from ..models.prompt import CompiledPrompt


class BaseRenderer(ABC):
    """渲染器抽象接口"""

    @abstractmethod
    def render(
        self,
        prompt: CompiledPrompt,
        output_dir: Path,
        width: int = 1024,
        height: int = 1536,
        seed: Optional[int] = None,
    ) -> list[Path]:
        """渲染图像"""
        pass

    @abstractmethod
    def test_connection(self) -> bool:
        """测试连接"""
        pass
