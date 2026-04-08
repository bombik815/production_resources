from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("имя не должно быть пустым")
        return v.strip()


class ProductUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v: str | None) -> str | None:
        if v is not None and not v.strip():
            raise ValueError("имя не должно быть пустым")
        return v.strip() if v else v


class BatchSizeNestedRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    size: float


class PackagingMaterialNestedRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    code: str
    name: str
    unit_of_measure: str | None
    quantity_per_1000_pieces: float
    maximum_percentage_losses: float | None


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    created_at: datetime
    updated_at: datetime
    batch_sizes: list[BatchSizeNestedRead] = []
    packaging_materials: list[PackagingMaterialNestedRead] = []


class ProductListRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    created_at: datetime
    updated_at: datetime
