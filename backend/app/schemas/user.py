from pydantic import BaseModel, EmailStr

class UserBase(BaseModel):
    name: str
    email: EmailStr

class UserCreate(UserBase):
    telegram_id: int
    is_admin: bool = False

class User(UserBase):
    id: int
    telegram_id: int
    is_admin: bool

    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    is_admin: bool | None = None

# Схема для данных, содержащихся в JWT токене
class TokenData(BaseModel):
    email: str | None = None
    is_admin: bool | None = None

# Схема для ответа на успешную аутентификацию
class Token(BaseModel):
    access_token: str
    token_type: str
