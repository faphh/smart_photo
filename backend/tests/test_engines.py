"""Engine unit tests — test local image processing engines.
These tests do NOT need a database connection."""

import pytest
from io import BytesIO
from PIL import Image


def _make_test_image(width=100, height=100, color=(255, 0, 0)) -> bytes:
    """Create a simple test image."""
    img = Image.new("RGB", (width, height), color)
    buf = BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


@pytest.mark.asyncio
async def test_color_adjust_brightness():
    from app.engines.color_adjust import ColorAdjustEngine
    engine = ColorAdjustEngine()
    result = await engine.execute(_make_test_image(), {"brightness": 30})
    assert isinstance(result, bytes) and len(result) > 0
    assert Image.open(BytesIO(result)).size == (100, 100)


@pytest.mark.asyncio
async def test_color_adjust_contrast():
    from app.engines.color_adjust import ColorAdjustEngine
    result = await ColorAdjustEngine().execute(_make_test_image(), {"contrast": 50})
    assert isinstance(result, bytes) and len(result) > 0


@pytest.mark.asyncio
async def test_color_adjust_no_change():
    from app.engines.color_adjust import ColorAdjustEngine
    result = await ColorAdjustEngine().execute(_make_test_image(), {})
    assert isinstance(result, bytes) and len(result) > 0


@pytest.mark.asyncio
async def test_color_adjust_multiple_params():
    from app.engines.color_adjust import ColorAdjustEngine
    result = await ColorAdjustEngine().execute(_make_test_image(), {
        "brightness": 20, "contrast": 10, "saturation": -20, "sharpness": 30,
    })
    assert isinstance(result, bytes) and len(result) > 0


def test_engine_metadata():
    from app.engines.color_adjust import ColorAdjustEngine
    from app.engines.bg_remove import BgRemoveEngine
    from app.engines.face_beautify import FaceBeautifyEngine

    assert ColorAdjustEngine().name == "color_adjust"
    assert ColorAdjustEngine().engine_type == "local"
    assert BgRemoveEngine().name == "bg_remove"
    assert BgRemoveEngine().engine_type == "local"
    assert FaceBeautifyEngine().name == "face_beautify"
    assert FaceBeautifyEngine().engine_type == "local"


def test_engine_registry():
    from app.engines import get_engine, list_operations

    ops = list_operations()
    assert "bg_remove" in ops
    assert "color_adjust" in ops
    assert "face_beautify" in ops
    assert get_engine("color_adjust") is not None
    assert get_engine("nonexistent") is None
