"""Edit session / chat API routes."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.core.response import success, paginated
from app.db.session import get_db
from app.models.user import User
from app.models.edit_session import EditSession
from app.schemas.session import (
    CreateSessionRequest, ChatRequest, SessionResponse,
    UndoResponse, ExportRequest,
)
from app.services.chat_service import ChatService

router = APIRouter(prefix="/sessions", tags=["编辑会话"])


@router.post("")
async def create_session(
    req: CreateSessionRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Resolve image URL from image_id
    from pathlib import Path
    upload_dir = Path("uploads")
    image_file = None
    for f in upload_dir.glob(f"{req.image_id}.*"):
        image_file = f
        break
    if not image_file:
        raise HTTPException(status_code=40400, detail="图片不存在")

    image_url = f"/api/v1/images/{req.image_id}/file"

    session = EditSession(
        user_id=str(user.id),
        original_image_url=image_url,
        current_image_url=image_url,
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)

    return success({
        "id": str(session.id),
        "title": session.title,
        "original_image_url": session.original_image_url,
        "current_image_url": session.current_image_url,
        "status": session.status,
        "conversation": session.conversation or [],
        "created_at": session.created_at.isoformat(),
    })


@router.post("/{session_id}/chat")
async def chat(
    session_id: str,
    req: ChatRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Load session
    result = await db.execute(
        select(EditSession)
        .where(EditSession.id == session_id)
        .where(EditSession.user_id == str(user.id))
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=40400, detail="会话不存在")

    if user.credits <= 0:
        raise HTTPException(status_code=42900, detail="修图次数已用完，请升级套餐")

    # Process via ChatService
    chat_service = ChatService(db)
    response = await chat_service.process_message(session, req.message, user)

    return success(response)


@router.get("/{session_id}")
async def get_session(
    session_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(EditSession)
        .where(EditSession.id == session_id)
        .where(EditSession.user_id == str(user.id))
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=40400, detail="会话不存在")

    return success({
        "id": str(session.id),
        "title": session.title,
        "original_image_url": session.original_image_url,
        "current_image_url": session.current_image_url,
        "status": session.status,
        "conversation": session.conversation or [],
        "created_at": session.created_at.isoformat(),
    })


@router.post("/{session_id}/undo")
async def undo_step(
    session_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(EditSession)
        .where(EditSession.id == session_id)
        .where(EditSession.user_id == str(user.id))
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=40400, detail="会话不存在")

    chat_service = ChatService(db)
    response = await chat_service.undo_last_step(session)

    return success(response)


@router.get("")
async def list_sessions(
    page: int = 1,
    page_size: int = 20,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Count
    count_result = await db.execute(
        select(func.count()).select_from(EditSession).where(EditSession.user_id == str(user.id))
    )
    total = count_result.scalar()

    # Query
    offset = (page - 1) * page_size
    result = await db.execute(
        select(EditSession)
        .where(EditSession.user_id == str(user.id))
        .order_by(EditSession.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    sessions = result.scalars().all()

    items = [
        {
            "id": str(s.id),
            "title": s.title,
            "status": s.status,
            "original_image_url": s.original_image_url,
            "current_image_url": s.current_image_url,
            "created_at": s.created_at.isoformat(),
        }
        for s in sessions
    ]

    return paginated(items, total, page, page_size)
