from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List

from . import models, schemas, config, database, auth
from .database import engine

# Импортируем роутеры для API
from .api import users, projects, tasks
from .api import auth as auth_router # Импортируем auth роутер под другим именем, чтобы избежать конфликта с модулем auth
from .api import ai as ai_router

# Импортируем сервисы, которые будут использоваться позже
from .services import ai_service, telegram_service
from .services.ai_tracker import start_ai_tracker_threaded

# Инициализация базы данных: создание таблиц, если они еще не существуют
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Project Tracker API")

# Настройки JWT (оставлено для совместимости, хотя oauth2_scheme уже в auth.py)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/token")

# Зависимость для получения сессии базы данных
# Эта функция будет предоставлять сессию базы данных для каждого запроса.
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Регистрация роутеров в приложении FastAPI
app.include_router(auth_router.router, prefix="/api/auth", tags=["Auth"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(projects.router, prefix="/api/projects", tags=["Projects"])
app.include_router(tasks.router, prefix="/api/projects", tags=["Tasks"]) # Роутер задач включен в /api/projects/{project_id}/tasks
app.include_router(ai_router.router, prefix="/api/ai", tags=["AI"])

# Health check endpoint
@app.get("/api/health", summary="Health Check", tags=["Health"])
async def health_check():
    """
    Проверка работоспособности сервиса.
    """
    return {"status": "ok"}

# AI Tracker (будет реализован позже)
# Этот блок будет активирован для запуска фоновых задач AI-трекера.
@app.on_event("startup")
async def startup_event():
    start_ai_tracker_threaded()
