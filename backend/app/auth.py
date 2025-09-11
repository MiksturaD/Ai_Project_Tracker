# backend/app/auth.py
from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from . import models, schemas
from .config import settings
from .database import get_db

# Контекст для хеширования паролей
# Используется для безопасного хранения и проверки паролей.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Схема OAuth2 для получения токена из заголовка запроса
# Указывает FastAPI, что мы ожидаем токен Bearer в заголовке авторизации.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/token")

# --- Функции для работы с паролями ---

# Проверяет, соответствует ли введенный пароль хешированному.
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

# Хеширует пароль для безопасного хранения.
def get_password_hash(password):
    return pwd_context.hash(password)

# --- Функции для работы с JWT токенами ---

# Создает JWT Access Token.
# data: данные, которые будут закодированы в токен (например, email пользователя).
# expires_delta: время жизни токена.
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire}) # Добавляем время истечения токена
    # Кодируем токен с помощью секретного ключа и алгоритма из настроек.
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

# --- Функции для аутентификации пользователей ---

# Аутентифицирует пользователя по email и паролю.
# В данном MVP, админ аутентифицируется по переменным окружения.
def authenticate_user(db: Session, email: str, password: str):
    # Если это email администратора, проверяем его пароль из .env
    if email == settings.ADMIN_EMAIL and password == settings.ADMIN_PASSWORD:
        # Ищем администратора в БД, чтобы получить его объект.
        return db.query(models.User).filter(models.User.email == settings.ADMIN_EMAIL).first()
    
    # Для обычных пользователей, которые регистрируются через Telegram, пароль не используется.
    # Их аутентификация происходит через Telegram ID, не через пароль.
    return None

# Зависимость FastAPI: извлекает текущего пользователя из JWT токена.
# token: JWT токен из заголовка "Authorization: Bearer <token>".
# db: сессия базы данных.
async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # Декодируем токен, используя тот же секретный ключ и алгоритм.
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub") # 'sub' - стандартное поле для subject (обычно email пользователя)
        is_admin: bool = payload.get("is_admin") # Получаем флаг администратора
        if email is None:
            raise credentials_exception
        token_data = schemas.TokenData(email=email, is_admin=is_admin) # Создаем объект TokenData
    except JWTError:
        raise credentials_exception # Ошибка при декодировании токена
    
    # Ищем пользователя в базе данных по email.
    user = db.query(models.User).filter(models.User.email == token_data.email).first()
    if user is None:
        raise credentials_exception # Пользователь не найден
    return user

# Зависимость FastAPI: получает текущего активного пользователя.
# Использует get_current_user для получения объекта пользователя.
async def get_current_active_user(current_user: models.User = Depends(get_current_user)):
    # Здесь можно добавить дополнительные проверки, например, на блокировку пользователя.
    return current_user

# Зависимость FastAPI: получает текущего активного администратора.
# Использует get_current_user и проверяет, что пользователь является администратором.
async def get_current_active_admin(current_user: models.User = Depends(get_current_user)):
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions" # Отклоняем доступ, если пользователь не админ
        )
    return current_user
