from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.models import PackagingMaterial


class PackagingMaterialRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_all_for_product(self, product_id: UUID) -> list[PackagingMaterial]:
        result = await self._session.execute(
            select(PackagingMaterial)
            .where(PackagingMaterial.product_id == product_id)
            .order_by(PackagingMaterial.code)
        )
        return list(result.scalars().all())

    async def get_by_id(self, packaging_material_id: UUID) -> PackagingMaterial | None:
        result = await self._session.execute(
            select(PackagingMaterial).where(PackagingMaterial.id == packaging_material_id)
        )
        return result.scalar_one_or_none()

    async def get_by_product_and_code(self, product_id: UUID, code: str) -> PackagingMaterial | None:
        result = await self._session.execute(
            select(PackagingMaterial).where(
                PackagingMaterial.product_id == product_id,
                PackagingMaterial.code == code,
            )
        )
        return result.scalar_one_or_none()

    async def create(
        self,
        product_id: UUID,
        code: str,
        name: str,
        unit_of_measure: str | None,
        quantity_per_1000_pieces: float,
        maximum_percentage_losses: float | None,
    ) -> PackagingMaterial:
        pkg = PackagingMaterial(
            product_id=product_id,
            code=code,
            name=name,
            unit_of_measure=unit_of_measure,
            quantity_per_1000_pieces=quantity_per_1000_pieces,
            maximum_percentage_losses=maximum_percentage_losses,
        )
        self._session.add(pkg)
        await self._session.flush()
        await self._session.refresh(pkg)
        return pkg

    async def update(
        self,
        pkg: PackagingMaterial,
        code: str | None,
        name: str | None,
        unit_of_measure: str | None,
        quantity_per_1000_pieces: float | None,
        maximum_percentage_losses: float | None,
    ) -> PackagingMaterial:
        if code is not None:
            pkg.code = code
        if name is not None:
            pkg.name = name
        if unit_of_measure is not None:
            pkg.unit_of_measure = unit_of_measure
        if quantity_per_1000_pieces is not None:
            pkg.quantity_per_1000_pieces = quantity_per_1000_pieces
        if maximum_percentage_losses is not None:
            pkg.maximum_percentage_losses = maximum_percentage_losses
        await self._session.flush()
        await self._session.refresh(pkg)
        return pkg

    async def delete(self, pkg: PackagingMaterial) -> None:
        await self._session.delete(pkg)
        await self._session.flush()
