from uuid import UUID

from fastapi import APIRouter, status

from app.core.dependencies import SessionDep
from app.modules.packaging.schemas import PackagingMaterialCreate, PackagingMaterialRead, PackagingMaterialUpdate
from app.modules.packaging.service import PackagingMaterialService

# Router for nested resource: /products/{product_id}/packaging-materials
product_router = APIRouter(tags=["packaging materials"])

# Router for flat resource: /packaging-materials/{id}
router = APIRouter(prefix="/packaging-materials", tags=["packaging materials"])


@product_router.get(
    "/products/{product_id}/packaging-materials",
    response_model=list[PackagingMaterialRead],
    status_code=status.HTTP_200_OK,
)
async def list_packaging_materials(product_id: UUID, session: SessionDep) -> list[PackagingMaterialRead]:
    return await PackagingMaterialService(session).get_all_for_product(product_id)


@product_router.post(
    "/products/{product_id}/packaging-materials",
    response_model=PackagingMaterialRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_packaging_material(
    product_id: UUID, data: PackagingMaterialCreate, session: SessionDep
) -> PackagingMaterialRead:
    return await PackagingMaterialService(session).create(product_id, data)


@router.put("/{packaging_material_id}", response_model=PackagingMaterialRead, status_code=status.HTTP_200_OK)
async def update_packaging_material(
    packaging_material_id: UUID, data: PackagingMaterialUpdate, session: SessionDep
) -> PackagingMaterialRead:
    return await PackagingMaterialService(session).update(packaging_material_id, data)


@router.delete("/{packaging_material_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_packaging_material(packaging_material_id: UUID, session: SessionDep) -> None:
    await PackagingMaterialService(session).delete(packaging_material_id)
