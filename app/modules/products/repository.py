from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.common.models import Product


class ProductRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_all(self) -> list[Product]:
        result = await self._session.execute(select(Product).order_by(Product.id))
        return list(result.scalars().all())

    async def get_by_id(self, product_id: UUID) -> Product | None:
        result = await self._session.execute(
            select(Product)
            .options(selectinload(Product.batch_sizes), selectinload(Product.packaging_materials))
            .where(Product.id == product_id)
        )
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Product | None:
        result = await self._session.execute(select(Product).where(Product.name == name))
        return result.scalar_one_or_none()

    async def create(self, name: str) -> Product:
        product = Product(name=name)
        self._session.add(product)
        await self._session.flush()
        await self._session.refresh(product)
        return product

    async def update(
        self,
        product: Product,
        name: str | None,
    ) -> Product:
        if name is not None:
            product.name = name
        await self._session.flush()
        await self._session.refresh(product)
        return product

    async def delete(self, product: Product) -> None:
        await self._session.delete(product)
        await self._session.flush()
