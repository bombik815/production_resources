from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, NotFoundException
from app.modules.packaging.repository import PackagingMaterialRepository
from app.modules.packaging.schemas import PackagingMaterialCreate, PackagingMaterialRead, PackagingMaterialUpdate
from app.modules.products.repository import ProductRepository


class PackagingMaterialService:
    def __init__(self, session: AsyncSession) -> None:
        self._repo = PackagingMaterialRepository(session)
        self._product_repo = ProductRepository(session)
        self._session = session

    async def get_all_for_product(self, product_id: UUID) -> list[PackagingMaterialRead]:
        async with self._session.begin():
            product = await self._product_repo.get_by_id(product_id)
            if not product:
                raise NotFoundException("Product", product_id)
            items = await self._repo.get_all_for_product(product_id)
            return [PackagingMaterialRead.model_validate(p) for p in items]

    async def create(self, product_id: UUID, data: PackagingMaterialCreate) -> PackagingMaterialRead:
        async with self._session.begin():
            product = await self._product_repo.get_by_id(product_id)
            if not product:
                raise NotFoundException("Product", product_id)
            existing = await self._repo.get_by_product_and_code(product_id, data.code)
            if existing:
                raise ConflictException(
                    f"Packaging material with code '{data.code}' already exists for product {product_id}"
                )
            pkg = await self._repo.create(
                product_id=product_id,
                code=data.code,
                name=data.name,
                unit_of_measure=data.unit_of_measure,
                quantity_per_1000_pieces=data.quantity_per_1000_pieces,
                maximum_percentage_losses=data.maximum_percentage_losses,
            )
            return PackagingMaterialRead.model_validate(pkg)

    async def update(self, packaging_material_id: UUID, data: PackagingMaterialUpdate) -> PackagingMaterialRead:
        async with self._session.begin():
            pkg = await self._repo.get_by_id(packaging_material_id)
            if not pkg:
                raise NotFoundException("PackagingMaterial", packaging_material_id)
            if data.code and data.code != pkg.code:
                conflict = await self._repo.get_by_product_and_code(
                    pkg.product_id, data.code
                )
                if conflict:
                    raise ConflictException(
                        f"Packaging material with code '{data.code}' already exists for product {pkg.product_id}"
                    )
            updated = await self._repo.update(
                pkg,
                code=data.code,
                name=data.name,
                unit_of_measure=data.unit_of_measure,
                quantity_per_1000_pieces=data.quantity_per_1000_pieces,
                maximum_percentage_losses=data.maximum_percentage_losses,
            )
            return PackagingMaterialRead.model_validate(updated)

    async def delete(self, packaging_material_id: UUID) -> None:
        async with self._session.begin():
            pkg = await self._repo.get_by_id(packaging_material_id)
            if not pkg:
                raise NotFoundException("PackagingMaterial", packaging_material_id)
            await self._repo.delete(pkg)
