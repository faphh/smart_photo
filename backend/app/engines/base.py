"""Base class for image processing engines."""

from abc import ABC, abstractmethod
from typing import Optional


class BaseEngine(ABC):
    """图像处理引擎抽象基类。"""

    @abstractmethod
    async def execute(self, image_bytes: bytes, params: dict) -> bytes:
        """
        执行图像处理。

        Args:
            image_bytes: 原始图片字节
            params: 操作参数

        Returns:
            处理后的图片字节
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """引擎名称。"""
        pass

    @property
    @abstractmethod
    def engine_type(self) -> str:
        """引擎类型: local / replicate / cloud。"""
        pass
