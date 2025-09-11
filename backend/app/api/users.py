from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .. import schemas, models
from ..database import get_db
from ..auth import get_current_active_user, get_current_active_admin

router = APIRouter()

@router.get("/", response_model=List[schemas.User], summary="Get all users (admin only)")
async def read_all_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_admin: models.User = Depends(get_current_active_admin)
):
    return db.query(models.User).offset(skip).limit(limit).all()

@router.get("/{user_id}", response_model=schemas.User, summary="Get user by ID")
async def read_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    if not current_user.is_admin and current_user.id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# Публичный эндпоинт для бота: получить пользователя по Telegram ID
@router.get("/telegram/{telegram_id}", response_model=schemas.User, summary="Get user by Telegram ID")
async def read_user_by_telegram_id(telegram_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.telegram_id == telegram_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# Публичный эндпоинт для бота: регистрация пользователя
@router.post("", response_model=schemas.User, status_code=status.HTTP_201_CREATED, summary="Create new user")
async def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    if db.query(models.User).filter(models.User.telegram_id == user.telegram_id).first():
        raise HTTPException(status_code=400, detail="Telegram ID already registered")
    db_user = models.User(**user.model_dump())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
