"""Auth API routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password, verify_password, create_access_token
from app.core.deps import get_current_user
from app.core.response import success
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import RegisterRequest, LoginRequest, UserResponse

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register")
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    # Check existing email
    result = await db.execute(select(User).where(User.email == req.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=40000, detail="邮箱已注册")

    user = User(
        email=req.email,
        hashed_password=hash_password(req.password),
        nickname=req.nickname or req.email.split("@")[0],
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    token = create_access_token(str(user.id))
    return success({
        "id": str(user.id),
        "email": user.email,
        "nickname": user.nickname,
        "credits": user.credits,
        "token": token,
    })


@router.post("/login")
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == req.email))
    user = result.scalar_one_or_none()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=40001, detail="邮箱或密码错误")

    token = create_access_token(str(user.id))
    return success({
        "token": token,
        "user": {
            "id": str(user.id),
            "email": user.email,
            "nickname": user.nickname,
            "plan": user.plan,
            "credits": user.credits,
        },
    })


@router.get("/me")
async def get_me(user: User = Depends(get_current_user)):
    return success({
        "id": str(user.id),
        "email": user.email,
        "nickname": user.nickname,
        "plan": user.plan,
        "credits": user.credits,
        "created_at": user.created_at.isoformat(),
    })
