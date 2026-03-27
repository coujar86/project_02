from datetime import datetime, timezone
from pydantic import ConfigDict, BaseModel, Field, EmailStr
from app.core.membership_levels import MembershipLevel


class UserBase(BaseModel):
    email: EmailStr
    username: str
    password: str


class UserCreate(UserBase):
    pass


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    username: str | None = None
    password: str | None = None
    membership_level: MembershipLevel | None = None


class UserInDB(UserBase):
    user_id: int
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    membership_level: MembershipLevel

    model_config = ConfigDict(from_attributes=True)


class UserRead(UserInDB):
    post_count: int = 0
    post_limit: int = 1
