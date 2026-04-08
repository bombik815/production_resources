from uuid import UUID

from fastapi import APIRouter, status

from app.core.dependencies import SessionDep
from app.modules.lines.schemas import LineCreate, LineRead, LineUpdate
from app.modules.lines.service import LineService

# future auth: from app.core.dependencies import CurrentUserDep

router = APIRouter(prefix="/lines", tags=["lines"])


@router.get("", response_model=list[LineRead], status_code=status.HTTP_200_OK)
async def list_lines(
    session: SessionDep,
    # current_user: CurrentUserDep,  # auth-ready
) -> list[LineRead]:
    return await LineService(session).get_all()


@router.post("", response_model=LineRead, status_code=status.HTTP_201_CREATED)
async def create_line(
    data: LineCreate,
    session: SessionDep,
) -> LineRead:
    return await LineService(session).create(data)


@router.get("/{line_id}", response_model=LineRead, status_code=status.HTTP_200_OK)
async def get_line(
    line_id: UUID,
    session: SessionDep,
) -> LineRead:
    return await LineService(session).get_by_id(line_id)


@router.put("/{line_id}", response_model=LineRead, status_code=status.HTTP_200_OK)
async def update_line(
    line_id: UUID,
    data: LineUpdate,
    session: SessionDep,
) -> LineRead:
    return await LineService(session).update(line_id, data)


@router.delete("/{line_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_line(
    line_id: UUID,
    session: SessionDep,
) -> None:
    await LineService(session).delete(line_id)
