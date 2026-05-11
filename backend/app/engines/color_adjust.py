"""Color adjustment engine — uses Pillow locally."""

from io import BytesIO
from PIL import Image, ImageEnhance

from app.engines.base import BaseEngine


class ColorAdjustEngine(BaseEngine):
    """色彩调整引擎 (Pillow)。"""

    @property
    def name(self) -> str:
        return "color_adjust"

    @property
    def engine_type(self) -> str:
        return "local"

    async def execute(self, image_bytes: bytes, params: dict) -> bytes:
        img = Image.open(BytesIO(image_bytes)).convert("RGB")

        # Brightness: -100 ~ 100 → 0.0 ~ 2.0
        brightness = params.get("brightness", 0)
        if brightness != 0:
            factor = 1.0 + brightness / 100.0
            img = ImageEnhance.Brightness(img).enhance(factor)

        # Contrast: -100 ~ 100 → 0.0 ~ 2.0
        contrast = params.get("contrast", 0)
        if contrast != 0:
            factor = 1.0 + contrast / 100.0
            img = ImageEnhance.Contrast(img).enhance(factor)

        # Saturation: -100 ~ 100 → 0.0 ~ 2.0
        saturation = params.get("saturation", 0)
        if saturation != 0:
            factor = 1.0 + saturation / 100.0
            img = ImageEnhance.Color(img).enhance(factor)

        # Sharpness
        sharpness = params.get("sharpness", 0)
        if sharpness != 0:
            factor = 1.0 + sharpness / 100.0
            img = ImageEnhance.Sharpness(img).enhance(factor)

        buf = BytesIO()
        img.save(buf, format="JPEG", quality=95)
        return buf.getvalue()
