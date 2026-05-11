"""Session request/response schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class CreateSessionRequest(BaseModel):
    image_id: str


class ChatRequest(BaseModel):
    message: str


class EditStepResponse(BaseModel):
    id: str
    operation: str
    params: dict
    engine: str
    status: str
    processing_time_ms: int
    output_url: Optional[str] = None

    model_config = {"from_attributes": True}


class SessionResponse(BaseModel):
    id: str
    title: str
    original_image_url: str
    current_image_url: Optional[str]
    status: str
    conversation: list
    created_at: datetime

    model_config = {"from_attributes": True}


class ChatResponse(BaseModel):
    reply: str
    result_image_url: Optional[str]
    steps: list[EditStepResponse]
    status: str
    credits_remaining: int


class UndoResponse(BaseModel):
    current_image_url: Optional[str]
    message: str


class ExportRequest(BaseModel):
    format: str = "png"
    quality: int = 95
