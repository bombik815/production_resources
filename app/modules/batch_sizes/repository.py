from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.models import BatchSize


class BatchSizeRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_all_for_product(self, product_id: UUID) -> list[BatchSize]:
        result = await self._session.execute(
            select(BatchSize)
            .where(BatchSize.product_id == product_id)
            .order_by(BatchSize.size)
        )
        return list(result.scalars().all())

    async def get_by_id(self, batch_size_id: UUID) -> BatchSize | None:
        result = await self._session.execute(
            select(BatchSize).where(BatchSize.id == batch_size_id)
        )
        return result.scalar_one_or_none()

    async def get_by_product_and_size(self, product_id: UUID, size: float) -> BatchSize | None:
        result = await self._session.execute(
            select(BatchSize).where(
                BatchSize.product_id == product_id,
                BatchSize.size == size,
            )
        )
        return result.scalar_one_or_none()

    async def create(self, product_id: UUID, size: float) -> BatchSize:
        batch = BatchSize(product_id=product_id, size=size)
        self._session.add(batch)
        await self._session.flush()
        await self._session.refresh(batch)
        return batch

    async def update(
        self, batch: BatchSize, size: float | None
    ) -> BatchSize:
        if size is not None:
            batch.size = size
        await self._session.flush()
        await self._session.refresh(batch)
        return batch

    async def delete(self, batch: BatchSize) -> None:
        await self._session.delete(batch)
        await self._session.flush()
