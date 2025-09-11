from pydantic import BaseModel
from typing import Optional

# Базовая схема для задачи
class TaskBase(BaseModel):
    description: str # Описание задачи
    status: str = "pending" # Статус задачи по умолчанию "pending"

# Схема для создания задачи (пользователь отправляет эти данные)
class TaskCreate(TaskBase):
    pass # Для создания задачи пока достаточно базовых полей

# Схема для обновления задачи
class TaskUpdate(BaseModel):
    description: Optional[str] = None # Описание может быть необязательным при обновлении
    status: Optional[str] = None # Статус может быть необязательным при обновлении

# Полная схема задачи, возвращаемая из API, включает ID и project_id
class Task(TaskBase):
    id: int # ID задачи, присваивается базой данных
    project_id: int # ID проекта, к которому относится задача

    class Config:
        # Позволяет SQLAlchemy модели быть преобразованной в Pydantic схему
        from_attributes = True # В предыдущих версиях Pydantic это было 'orm_mode = True'
