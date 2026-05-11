"""Image upload/download API routes."""

import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from PIL import Image as PILImage

from app.core.config import get_settings
from app.core.deps import get_current_user
from app.core.response import success, error
from app.db.session import get_db
from app.models.user import User

router = APIRouter(prefix="/images", tags=["图片"])

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_FORMATS = {"image/jpeg", "image/png", "image/webp"}


@router.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    settings = get_settings()

    # Validate format
    if file.content_type not in ALLOWED_FORMATS:
        raise HTTPException(status_code=40000, detail=f"不支持的格式: {file.content_type}，请上传 JPG/PNG/WebP")

    # Validate size
    content = await file.read()
    if len(content) > settings.UPLOAD_MAX_SIZE_MB * 1024 * 1024:
        raise HTTPException(status_code=40000, detail=f"文件过大，最大 {settings.UPLOAD_MAX_SIZE_MB}MB")

    # Get image dimensions
    try:
        img = PILImage.open(file.file)
        width, height = img.size
        fmt = img.format.lower()
    except Exception:
        raise HTTPException(status_code=40000, detail="无法解析图片文件")
    finally:
        await file.seek(0)

    # Save file
    file_id = str(uuid.uuid4())
    ext = file.filename.rsplit(".", 1)[-1] if "." in file.filename else "jpg"
    file_path = UPLOAD_DIR / f"{file_id}.{ext}"
    file_path.write_bytes(content)

    return success({
        "id": file_id,
        "url": f"/api/v1/images/{file_id}/file",
        "filename": file.filename,
        "size": len(content),
        "width": width,
        "height": height,
        "format": fmt,
    })


@router.get("/{image_id}/file")
async def get_image_file(image_id: str):
    # Find the file
    for f in UPLOAD_DIR.glob(f"{image_id}.*"):
        return FileResponse(f)
    raise HTTPException(status_code=40400, detail="图片不存在")


@router.delete("/{image_id}")
async def delete_image(image_id: str, user: User = Depends(get_current_user)):
    found = False
    for f in UPLOAD_DIR.glob(f"{image_id}.*"):
        f.unlink()
        found = True
    if not found:
        raise HTTPException(status_code=40400, detail="图片不存在")
    return success(message="已删除")
