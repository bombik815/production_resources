from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.models import Line


class LineRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_all(self) -> list[Line]:
        result = await self._session.execute(select(Line).order_by(Line.id))
        return list(result.scalars().all())

    async def get_by_id(self, line_id: UUID) -> Line | None:
        result = await self._session.execute(select(Line).where(Line.id == line_id))
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Line | None:
        result = await self._session.execute(select(Line).where(Line.name == name))
        return result.scalar_one_or_none()

    async def create(self, name: str, description: str | None) -> Line:
        line = Line(name=name, description=description)
        self._session.add(line)
        await self._session.flush()
        await self._session.refresh(line)
        return line

    async def update(self, line: Line, name: str | None, description: str | None) -> Line:
        if name is not None:
            line.name = name
        if description is not None:
            line.description = description
        await self._session.flush()
        await self._session.refresh(line)
        return line

    async def delete(self, line: Line) -> None:
        await self._session.delete(line)
        await self._session.flush()

    async def count(self) -> int:
        result = await self._session.execute(select(func.count(Line.id)))
        return result.scalar_one()
