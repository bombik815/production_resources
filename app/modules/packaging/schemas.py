from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class PackagingMaterialCreate(BaseModel):
    code: str = Field(..., min_length=1, max_length=100)
    name: str = Field(..., min_length=1, max_length=255)
    unit_of_measure: str | None = Field(None, max_length=50)
    quantity_per_1000_pieces: float = Field(..., gt=0)
    maximum_percentage_losses: float | None = Field(None, ge=0)

    @field_validator("code")
    @classmethod
    def code_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Код не должен быть пустым")
        return v.strip()

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("имя не должно быть пустым")
        return v.strip()


class PackagingMaterialUpdate(BaseModel):
    code: str | None = Field(None, min_length=1, max_length=100)
    name: str | None = Field(None, min_length=1, max_length=255)
    unit_of_measure: str | None = Field(None, max_length=50)
    quantity_per_1000_pieces: float | None = Field(None, gt=0)
    maximum_percentage_losses: float | None = Field(None, ge=0)

    @field_validator("code")
    @classmethod
    def code_not_blank(cls, v: str | None) -> str | None:
        if v is not None and not v.strip():
            raise ValueError("Код не должен быть пустым")
        return v.strip() if v else v

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v: str | None) -> str | None:
        if v is not None and not v.strip():
            raise ValueError("имя не должно быть пустым")
        return v.strip() if v else v


class PackagingMaterialRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product_id: UUID
    code: str
    name: str
    unit_of_measure: str | None
    quantity_per_1000_pieces: float
    maximum_percentage_losses: float | None
    created_at: datetime
    updated_at: datetime
