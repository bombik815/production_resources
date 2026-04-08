from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class BatchSizeCreate(BaseModel):
    size: float = Field(..., gt=0, description="Размер партии должен быть положительным")


class BatchSizeUpdate(BaseModel):
    size: float | None = Field(None, gt=0)


class BatchSizeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product_id: UUID
    size: float
    created_at: datetime
    updated_at: datetime
