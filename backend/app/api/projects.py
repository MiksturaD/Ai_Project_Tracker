from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional, Dict

from .. import schemas, models
from ..database import get_db
from ..auth import get_current_active_user, get_current_active_admin # Зависимости для аутентификации

router = APIRouter()

# Эндпоинт для получения всех проектов (доступен только администратору)
@router.get("/", response_model=List[schemas.Project], summary="Get all projects (admin only)")
async def read_all_projects(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_admin: models.User = Depends(get_current_active_admin) # Проверка прав администратора
):
    """
    Получает список всех проектов в системе.
    Доступен только для администраторов.
    """
    projects = db.query(models.Project).offset(skip).limit(limit).all()
    return projects

# Эндпоинт для получения проектов конкретного пользователя
@router.get("/my", response_model=List[schemas.Project], summary="Get projects for the current user")
async def read_my_projects(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user) # Получаем текущего пользователя
):
    """
    Получает список проектов, принадлежащих текущему аутентифицированному пользователю.
    """
    projects = db.query(models.Project).filter(models.Project.user_id == current_user.id).all()
    return projects

# Эндпоинт для создания нового проекта
@router.post("/", response_model=schemas.Project, status_code=status.HTTP_201_CREATED, summary="Create a new project")
async def create_project(
    project: schemas.ProjectCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user) # Проект создается текущим пользователем
):
    """
    Создает новый проект для текущего аутентифицированного пользователя.
    """
    db_project = models.Project(
        **project.model_dump(), # Используем model_dump() для Pydantic v2
        user_id=current_user.id
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

# Эндпоинт для получения проекта по ID
@router.get("/{project_id}", response_model=schemas.Project, summary="Get project by ID")
async def read_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user) # Пользователь должен быть владельцем или админом
):
    """
    Получает информацию о проекте по его ID.
    Доступен для владельца проекта и администраторов.
    """
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    # Проверка прав: только владелец или администратор может просматривать проект
    if not current_user.is_admin and project.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
    return project

# Эндпоинт для обновления проекта по ID
@router.put("/{project_id}", response_model=schemas.Project, summary="Update project by ID")
async def update_project(
    project_id: int,
    project_update: schemas.ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user) # Пользователь должен быть владельцем или админом
):
    """
    Обновляет информацию о проекте по его ID.
    Доступен для владельца проекта и администраторов.
    """
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    # Проверка прав
    if not current_user.is_admin and db_project.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")

    for key, value in project_update.model_dump(exclude_unset=True).items(): # model_dump() для Pydantic v2
        setattr(db_project, key, value)

    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

# Эндпоинт для удаления проекта по ID
@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete project by ID")
async def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user) # Пользователь должен быть владельцем или админом
):
    """
    Удаляет проект по его ID.
    Доступен для владельца проекта и администраторов.
    """
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    # Проверка прав
    if not current_user.is_admin and db_project.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")

    db.delete(db_project)
    db.commit()
    return {"message": "Project deleted successfully"}

@router.get("/by-user/{user_id}", response_model=List[schemas.Project], summary="Public: Get projects by user_id")
async def read_projects_by_user_id(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Публичный эндпоинт: вернуть проекты пользователя без JWT.
    Используется Telegram-ботом.
    """
    projects = db.query(models.Project).filter(models.Project.user_id == user_id).all()
    return projects
