from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, NotFoundException
from app.modules.products.repository import ProductRepository
from app.modules.products.schemas import ProductCreate, ProductListRead, ProductRead, ProductUpdate


class ProductService:
    def __init__(self, session: AsyncSession) -> None:
        self._repo = ProductRepository(session)
        self._session = session

    async def get_all(self) -> list[ProductListRead]:
        async with self._session.begin():
            products = await self._repo.get_all()
            return [ProductListRead.model_validate(p) for p in products]

    async def get_by_id(self, product_id: UUID) -> ProductRead:
        async with self._session.begin():
            product = await self._repo.get_by_id(product_id)
            if not product:
                raise NotFoundException("Product", product_id)
            return ProductRead.model_validate(product)

    async def create(self, data: ProductCreate) -> ProductRead:
        async with self._session.begin():
            existing = await self._repo.get_by_name(data.name)
            if existing:
                raise ConflictException(f"Product with name '{data.name}' already exists")
            product = await self._repo.create(name=data.name)
            return ProductRead.model_validate(product)

    async def update(self, product_id: UUID, data: ProductUpdate) -> ProductRead:
        async with self._session.begin():
            product = await self._repo.get_by_id(product_id)
            if not product:
                raise NotFoundException("Product", product_id)
            if data.name and data.name != product.name:
                conflict = await self._repo.get_by_name(data.name)
                if conflict:
                    raise ConflictException(f"Product with name '{data.name}' already exists")
            updated = await self._repo.update(product, name=data.name)
            return ProductRead.model_validate(updated)

    async def delete(self, product_id: UUID) -> None:
        async with self._session.begin():
            product = await self._repo.get_by_id(product_id)
            if not product:
                raise NotFoundException("Product", product_id)
            await self._repo.delete(product)
