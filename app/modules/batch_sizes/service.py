from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, NotFoundException
from app.modules.batch_sizes.repository import BatchSizeRepository
from app.modules.batch_sizes.schemas import BatchSizeCreate, BatchSizeRead, BatchSizeUpdate
from app.modules.products.repository import ProductRepository


class BatchSizeService:
    def __init__(self, session: AsyncSession) -> None:
        self._repo = BatchSizeRepository(session)
        self._product_repo = ProductRepository(session)
        self._session = session

    async def get_all_for_product(self, product_id: UUID) -> list[BatchSizeRead]:
        async with self._session.begin():
            product = await self._product_repo.get_by_id(product_id)
            if not product:
                raise NotFoundException("Product", product_id)
            batches = await self._repo.get_all_for_product(product_id)
            return [BatchSizeRead.model_validate(b) for b in batches]

    async def create(self, product_id: UUID, data: BatchSizeCreate) -> BatchSizeRead:
        async with self._session.begin():
            product = await self._product_repo.get_by_id(product_id)
            if not product:
                raise NotFoundException("Product", product_id)
            existing = await self._repo.get_by_product_and_size(product_id, data.size)
            if existing:
                raise ConflictException(
                    f"BatchSize {data.size} already exists for product {product_id}"
                )
            batch = await self._repo.create(
                product_id=product_id, size=data.size
            )
            return BatchSizeRead.model_validate(batch)

    async def update(self, batch_size_id: UUID, data: BatchSizeUpdate) -> BatchSizeRead:
        async with self._session.begin():
            batch = await self._repo.get_by_id(batch_size_id)
            if not batch:
                raise NotFoundException("BatchSize", batch_size_id)
            if data.size is not None and data.size != float(batch.size):
                conflict = await self._repo.get_by_product_and_size(batch.product_id, data.size)
                if conflict:
                    raise ConflictException(
                        f"BatchSize {data.size} already exists for product {batch.product_id}"
                    )
            updated = await self._repo.update(batch, size=data.size)
            return BatchSizeRead.model_validate(updated)

    async def delete(self, batch_size_id: UUID) -> None:
        async with self._session.begin():
            batch = await self._repo.get_by_id(batch_size_id)
            if not batch:
                raise NotFoundException("BatchSize", batch_size_id)
            await self._repo.delete(batch)
