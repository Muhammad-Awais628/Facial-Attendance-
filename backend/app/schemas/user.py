from datetime import datetime

from pydantic import EmailStr

from app.schemas.common import ORMBaseSchema


class UserRead(ORMBaseSchema):
    #removing password so it not show for nomal API response
    id: int
    full_name: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime | None = None
