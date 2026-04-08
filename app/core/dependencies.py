"""
Готовые к аутентификации заготовки зависимости.
Когда аутентификация включена, откажите реальные реализации и внедрите их в роутеры.
"""
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session


# --- Session dependency ---
SessionDep = Annotated[AsyncSession, Depends(get_session)]


# --- Auth stubs (to be implemented later) ---

# class CurrentUser(BaseModel):
#     id: int
#     username: str
#     is_active: bool

# async def get_current_user(
#     token: str = Depends(oauth2_scheme),
#     session: AsyncSession = Depends(get_session),
# ) -> CurrentUser:
#     ...  # decode JWT, fetch user
#     raise NotImplementedError

# CurrentUserDep = Annotated[CurrentUser, Depends(get_current_user)]

# async def require_active_user(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
#     if not user.is_active:
#         raise HTTPException(status_code=403, detail="Inactive user")
#     return user
