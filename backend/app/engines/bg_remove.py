"""Background removal engine — uses rembg locally."""

from app.engines.base import BaseEngine


class BgRemoveEngine(BaseEngine):
    """背景移除引擎 (rembg / U²-Net)。"""

    @property
    def name(self) -> str:
        return "bg_remove"

    @property
    def engine_type(self) -> str:
        return "local"

    async def execute(self, image_bytes: bytes, params: dict) -> bytes:
        from rembg import remove
        return remove(image_bytes)
