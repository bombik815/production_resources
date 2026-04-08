from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, NotFoundException
from app.modules.lines.repository import LineRepository
from app.modules.lines.schemas import LineCreate, LineRead, LineUpdate


class LineService:
    def __init__(self, session: AsyncSession) -> None:
        self._repo = LineRepository(session)
        self._session = session

    async def get_all(self) -> list[LineRead]:
        async with self._session.begin():
            lines = await self._repo.get_all()
            return [LineRead.model_validate(line) for line in lines]

    async def get_by_id(self, line_id: UUID) -> LineRead:
        async with self._session.begin():
            line = await self._repo.get_by_id(line_id)
            if not line:
                raise NotFoundException("Line", line_id)
            return LineRead.model_validate(line)

    async def create(self, data: LineCreate) -> LineRead:
        async with self._session.begin():
            existing = await self._repo.get_by_name(data.name)
            if existing:
                raise ConflictException(f"Line with name '{data.name}' already exists")
            line = await self._repo.create(name=data.name, description=data.description)
            return LineRead.model_validate(line)

    async def update(self, line_id: UUID, data: LineUpdate) -> LineRead:
        async with self._session.begin():
            line = await self._repo.get_by_id(line_id)
            if not line:
                raise NotFoundException("Line", line_id)
            if data.name and data.name != line.name:
                conflict = await self._repo.get_by_name(data.name)
                if conflict:
                    raise ConflictException(f"Line with name '{data.name}' already exists")
            updated = await self._repo.update(line, name=data.name, description=data.description)
            return LineRead.model_validate(updated)

    async def delete(self, line_id: UUID) -> None:
        async with self._session.begin():
            line = await self._repo.get_by_id(line_id)
            if not line:
                raise NotFoundException("Line", line_id)
            await self._repo.delete(line)
