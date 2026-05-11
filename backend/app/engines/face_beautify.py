"""Face beautify engine — uses OpenCV + MediaPipe locally."""

from io import BytesIO
import cv2
import numpy as np
from PIL import Image

from app.engines.base import BaseEngine


class FaceBeautifyEngine(BaseEngine):
    """人像美化引擎 (OpenCV)。"""

    @property
    def name(self) -> str:
        return "face_beautify"

    @property
    def engine_type(self) -> str:
        return "local"

    async def execute(self, image_bytes: bytes, params: dict) -> bytes:
        mode = params.get("mode", "auto_beauty")

        # Convert bytes to cv2 image
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if mode in ("smooth_skin", "auto_beauty"):
            img = self._smooth_skin(img)

        if mode in ("whiten", "auto_beauty"):
            img = self._whiten(img)

        # Encode back to bytes
        _, buffer = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 95])
        return buffer.tobytes()

    def _smooth_skin(self, img: np.ndarray, strength: int = 10) -> np.ndarray:
        """双边滤波磨皮。"""
        return cv2.bilateralFilter(img, d=9, sigmaColor=75, sigmaSpace=75)

    def _whiten(self, img: np.ndarray, factor: float = 1.15) -> np.ndarray:
        """亮度提升美白。"""
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 2] = np.clip(hsv[:, :, 2] * factor, 0, 255)
        return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
