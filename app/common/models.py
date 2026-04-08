"""
All ORM models in one place.
Each module imports from here and works with its slice.
"""
import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from app.core.database import Base


class Line(Base):
    __tablename__ = "lines"
    __table_args__ = (
        UniqueConstraint("name", name="uq_lines_name"),
        CheckConstraint("char_length(trim(name)) > 0", name="ck_lines_name_nonempty"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class Product(Base):
    __tablename__ = "products"
    __table_args__ = (
        UniqueConstraint("name", name="uq_products_name"),
        CheckConstraint("char_length(trim(name)) > 0", name="ck_products_name_nonempty"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    batch_sizes: Mapped[list["BatchSize"]] = relationship("BatchSize", back_populates="product", cascade="all, delete-orphan")
    packaging_materials: Mapped[list["PackagingMaterial"]] = relationship("PackagingMaterial", back_populates="product", cascade="all, delete-orphan")


class BatchSize(Base):
    __tablename__ = "batch_sizes"
    __table_args__ = (
        UniqueConstraint("product_id", "size", name="uq_batch_sizes_product_size"),
        CheckConstraint("size > 0", name="ck_batch_sizes_size_positive"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    product_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    size: Mapped[float] = mapped_column(Numeric(10, 3), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    product: Mapped["Product"] = relationship("Product", back_populates="batch_sizes")


class PackagingMaterial(Base):
    __tablename__ = "packaging_materials"
    __table_args__ = (
        UniqueConstraint("product_id", "code", name="uq_packaging_materials_product_code"),
        CheckConstraint("char_length(trim(code)) > 0", name="ck_packaging_materials_code_nonempty"),
        CheckConstraint("char_length(trim(name)) > 0", name="ck_packaging_materials_name_nonempty"),
        CheckConstraint("quantity_per_1000_pieces > 0", name="ck_packaging_materials_quantity_positive"),
        CheckConstraint("maximum_percentage_losses >= 0", name="ck_packaging_materials_losses_non_negative"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    product_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    code: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    unit_of_measure: Mapped[str] = mapped_column(String(50), nullable=True)
    quantity_per_1000_pieces: Mapped[float] = mapped_column(Numeric(10, 3), nullable=False)
    maximum_percentage_losses: Mapped[float] = mapped_column(Numeric(5, 2), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    product: Mapped["Product"] = relationship("Product", back_populates="packaging_materials")
