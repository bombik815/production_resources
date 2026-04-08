from uuid import UUID

from fastapi import APIRouter, status

from app.core.dependencies import SessionDep
from app.modules.products.schemas import ProductCreate, ProductListRead, ProductRead, ProductUpdate
from app.modules.products.service import ProductService

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=list[ProductListRead], status_code=status.HTTP_200_OK)
async def list_products(session: SessionDep) -> list[ProductListRead]:
    return await ProductService(session).get_all()


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
async def create_product(data: ProductCreate, session: SessionDep) -> ProductRead:
    return await ProductService(session).create(data)


@router.get("/{product_id}", response_model=ProductRead, status_code=status.HTTP_200_OK)
async def get_product(product_id: UUID, session: SessionDep) -> ProductRead:
    return await ProductService(session).get_by_id(product_id)


@router.put("/{product_id}", response_model=ProductRead, status_code=status.HTTP_200_OK)
async def update_product(product_id: UUID, data: ProductUpdate, session: SessionDep) -> ProductRead:
    return await ProductService(session).update(product_id, data)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(product_id: UUID, session: SessionDep) -> None:
    await ProductService(session).delete(product_id)
