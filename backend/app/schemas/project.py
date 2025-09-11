from pydantic import BaseModel
from typing import List, Optional

# Импортируем схему для Task, так как Project будет содержать список задач
from .task import Task

# Базовая схема для проекта, включает общие поля
class ProjectBase(BaseModel):
    title: str
    description: Optional[str] = None # Описание может быть необязательным
    roadmap: Optional[str] = None # Дорожная карта в виде строки (JSON)

# Схема для создания проекта (пользователь отправляет эти данные)
class ProjectCreate(ProjectBase):
    pass # Для создания проекта пока достаточно базовых полей

# Схема для обновления проекта
class ProjectUpdate(ProjectBase):
    title: Optional[str] = None
    description: Optional[str] = None
    roadmap: Optional[str] = None

# Полная схема проекта, возвращаемая из API, включает ID и связанные задачи
class Project(ProjectBase):
    id: int # ID проекта, присваивается базой данных
    user_id: int # ID пользователя, которому принадлежит проект
    tasks: List[Task] = [] # Список задач, связанных с проектом

    class Config:
        # Позволяет SQLAlchemy модели быть преобразованной в Pydantic схему
        from_attributes = True # В предыдущих версиях Pydantic это было 'orm_mode = True'
