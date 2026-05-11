"""Chat service — orchestrates LLM intent parsing and engine execution."""

import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.response import error
from app.engines import get_engine
from app.engines.llm_engine import LLMEngine
from app.models.edit_session import EditSession
from app.models.edit_step import EditStep
from app.models.user import User


class ChatService:
    """对话服务 — 解析意图、编排执行、返回结果。"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.llm = LLMEngine()
        self.upload_dir = Path("uploads")

    async def process_message(self, session: EditSession, message: str, user: User) -> dict:
        """
        Process a user message:
        1. Parse intent via LLM
        2. Execute each task
        3. Update session state
        4. Return response
        """
        # 1. Parse intent
        intent = await self.llm.parse_intent(message, session.conversation or [])

        tasks = intent.get("tasks", [])
        llm_reply = intent.get("reply", "")

        if not tasks:
            # LLM couldn't determine intent — just return the reply
            await self._append_conversation(session, message, llm_reply, [])
            return {
                "reply": llm_reply,
                "result_image_url": session.current_image_url,
                "steps": [],
                "status": session.status,
                "credits_remaining": user.credits,
            }

        # 2. Get current image bytes
        current_image_path = self._resolve_image_path(session.current_image_url)
        if not current_image_path:
            return {"reply": "找不到当前图片", "result_image_url": None, "steps": [], "status": "failed", "credits_remaining": user.credits}

        image_bytes = current_image_path.read_bytes()

        # 3. Execute tasks sequentially
        step_results = []
        total_time = 0
        step_order = await self._get_next_step_order(session)

        for task in tasks:
            operation = task.get("operation", "")
            params = task.get("params", {})

            engine = get_engine(operation)
            if not engine:
                step_results.append({
                    "operation": operation,
                    "status": "failed",
                    "error": f"不支持的操作: {operation}",
                    "processing_time_ms": 0,
                })
                continue

            # Execute
            start = time.time()
            try:
                result_bytes = await engine.execute(image_bytes, params)
                elapsed_ms = int((time.time() - start) * 1000)
                total_time += elapsed_ms

                # Save result image
                result_id = f"{session.id}_step{step_order}"
                result_path = self.upload_dir / f"{result_id}.jpg"
                result_path.write_bytes(result_bytes)

                # Create step record
                step = EditStep(
                    session_id=str(session.id),
                    step_order=step_order,
                    operation=operation,
                    params=params,
                    input_url=session.current_image_url,
                    output_url=f"/api/v1/images/{result_id}/file",
                    engine=engine.engine_type,
                    processing_time_ms=elapsed_ms,
                    status="done",
                )
                self.db.add(step)

                # Update session's current image
                session.current_image_url = f"/api/v1/images/{result_id}/file"
                image_bytes = result_bytes

                step_results.append({
                    "id": str(step.id),
                    "operation": operation,
                    "params": params,
                    "engine": engine.engine_type,
                    "status": "done",
                    "processing_time_ms": elapsed_ms,
                    "output_url": step.output_url,
                })

            except Exception as e:
                elapsed_ms = int((time.time() - start) * 1000)
                step = EditStep(
                    session_id=str(session.id),
                    step_order=step_order,
                    operation=operation,
                    params=params,
                    engine=engine.engine_type,
                    processing_time_ms=elapsed_ms,
                    status="failed",
                    error_message=str(e),
                )
                self.db.add(step)
                step_results.append({
                    "operation": operation,
                    "status": "failed",
                    "error": str(e),
                    "processing_time_ms": elapsed_ms,
                })

            step_order += 1

        # 4. Update session
        session.status = "done"
        session.processing_time_ms = total_time

        # 5. Generate final reply
        if not llm_reply or "抱歉" in llm_reply:
            llm_reply = await self.llm.generate_response(message, step_results)

        # 6. Deduct credits
        user.credits = max(0, user.credits - 1)

        # 7. Append conversation
        await self._append_conversation(session, message, llm_reply, step_results)

        await self.db.commit()

        return {
            "reply": llm_reply,
            "result_image_url": session.current_image_url,
            "steps": step_results,
            "status": session.status,
            "credits_remaining": user.credits,
        }

    async def undo_last_step(self, session: EditSession) -> dict:
        """撤销最后一步操作。"""
        # Find last done step
        result = await self.db.execute(
            select(EditStep)
            .where(EditStep.session_id == str(session.id))
            .where(EditStep.status == "done")
            .order_by(EditStep.step_order.desc())
            .limit(1)
        )
        last_step = result.scalar_one_or_none()

        if not last_step:
            return {"current_image_url": session.current_image_url, "message": "没有可撤销的操作"}

        # Rollback to previous image
        previous_url = last_step.input_url
        session.current_image_url = previous_url

        # Mark step as undone
        last_step.status = "undone"

        await self.db.commit()
        return {"current_image_url": previous_url, "message": "已撤销上一步操作"}

    async def _get_next_step_order(self, session: EditSession) -> int:
        result = await self.db.execute(
            select(func.coalesce(func.max(EditStep.step_order), 0))
            .where(EditStep.session_id == str(session.id))
        )
        return result.scalar() + 1

    async def _append_conversation(self, session: EditSession, user_msg: str, assistant_msg: str, steps: list):
        conversation = list(session.conversation or [])
        now = datetime.now(timezone.utc).isoformat()

        conversation.append({"role": "user", "content": user_msg, "timestamp": now})
        conversation.append({
            "role": "assistant",
            "content": assistant_msg,
            "steps": steps,
            "timestamp": now,
        })

        session.conversation = conversation

    def _resolve_image_path(self, url: str) -> Optional[Path]:
        """Convert API URL to local file path."""
        if not url:
            return None
        # /api/v1/images/{id}/file → find in uploads/
        parts = url.strip("/").split("/")
        if len(parts) >= 4:
            image_id = parts[3]
            for f in self.upload_dir.glob(f"{image_id}.*"):
                return f
            # Also check step results (session_id_stepN.jpg)
            for f in self.upload_dir.glob(f"{image_id}*"):
                return f
        return None
