"""Engine registry — maps operation names to engine instances."""

from typing import Dict

from app.engines.base import BaseEngine
from app.engines.bg_remove import BgRemoveEngine
from app.engines.color_adjust import ColorAdjustEngine
from app.engines.face_beautify import FaceBeautifyEngine

# Registry: operation name → engine instance
_ENGINES: Dict[str, BaseEngine] = {
    "bg_remove": BgRemoveEngine(),
    "color_adjust": ColorAdjustEngine(),
    "face_beautify": FaceBeautifyEngine(),
}


def get_engine(operation: str) -> BaseEngine | None:
    """Get engine by operation name. Returns None if not found."""
    return _ENGINES.get(operation)


def list_operations() -> list[str]:
    """List all supported operations."""
    return list(_ENGINES.keys())
