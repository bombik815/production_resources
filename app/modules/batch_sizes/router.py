from uuid import UUID

from fastapi import APIRouter, status

from app.core.dependencies import SessionDep
from app.modules.batch_sizes.schemas import BatchSizeCreate, BatchSizeRead, BatchSizeUpdate
from app.modules.batch_sizes.service import BatchSizeService

# Router for nested resource: /products/{product_id}/batch-sizes
product_router = APIRouter(tags=["batch-sizes"])

# Router for flat resource: /batch-sizes/{id}
router = APIRouter(prefix="/batch-sizes", tags=["batch-sizes"])


@product_router.get(
    "/products/{product_id}/batch-sizes",
    response_model=list[BatchSizeRead],
    status_code=status.HTTP_200_OK,
)
async def list_batch_sizes(product_id: UUID, session: SessionDep) -> list[BatchSizeRead]:
    return await BatchSizeService(session).get_all_for_product(product_id)


@product_router.post(
    "/products/{product_id}/batch-sizes",
    response_model=BatchSizeRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_batch_size(
    product_id: UUID, data: BatchSizeCreate, session: SessionDep
) -> BatchSizeRead:
    return await BatchSizeService(session).create(product_id, data)


@router.put("/{batch_size_id}", response_model=BatchSizeRead, status_code=status.HTTP_200_OK)
async def update_batch_size(
    batch_size_id: UUID, data: BatchSizeUpdate, session: SessionDep
) -> BatchSizeRead:
    return await BatchSizeService(session).update(batch_size_id, data)


@router.delete("/{batch_size_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_batch_size(batch_size_id: UUID, session: SessionDep) -> None:
    await BatchSizeService(session).delete(batch_size_id)
