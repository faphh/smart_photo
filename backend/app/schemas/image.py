"""Image request/response schemas."""

from datetime import datetime
from pydantic import BaseModel


class ImageResponse(BaseModel):
    id: str
    url: str
    filename: str
    size: int
    width: int
    height: int
    format: str
    created_at: datetime

    model_config = {"from_attributes": True}
