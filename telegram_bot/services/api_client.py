# telegram_bot/services/api_client.py
import httpx
import os
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)

class APIClient:
    """Клиент для взаимодействия с бэкенд API."""
    
    def __init__(self):
        self.base_url = os.getenv('BACKEND_URL', 'http://localhost:8000')
        self.api_url = f"{self.base_url}/api"
    
    async def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None, params: Optional[Dict] = None) -> Optional[Dict]:
        """Выполняет HTTP запрос к API."""
        try:
            async with httpx.AsyncClient() as client:
                url = f"{self.api_url}{endpoint}"
                
                if method.upper() == 'GET':
                    response = await client.get(url, params=params)
                elif method.upper() == 'POST':
                    response = await client.post(url, json=data)
                elif method.upper() == 'PUT':
                    response = await client.put(url, json=data)
                elif method.upper() == 'DELETE':
                    response = await client.delete(url)
                else:
                    logger.error(f"Неподдерживаемый HTTP метод: {method}")
                    return None
                
                if response.status_code == 200:
                    return response.json()
                else:
                    logger.error(f"Ошибка API: {response.status_code} - {response.text}")
                    return None
                    
        except Exception as e:
            logger.error(f"Ошибка при выполнении запроса: {e}")
            return None
    
    # --- Методы для работы с пользователями ---
    
    async def get_user_by_telegram_id(self, telegram_id: int) -> Optional[Dict]:
        """Получает пользователя по Telegram ID."""
        return await self._make_request('GET', f'/users/telegram/{telegram_id}')
    
    async def create_user(self, user_data: Dict) -> Optional[Dict]:
        """Создает нового пользователя."""
        return await self._make_request('POST', '/users', data=user_data)
    
    # --- Методы для работы с проектами ---
    
    async def get_user_projects(self, user_id: int) -> Optional[List[Dict]]:
        """Получает все проекты пользователя (публичный эндпоинт)."""
        return await self._make_request('GET', f'/projects/by-user/{user_id}')
    
    async def create_project(self, project_data: Dict) -> Optional[Dict]:
        """Создает новый проект."""
        return await self._make_request('POST', '/projects', data=project_data)
    
    async def get_project(self, project_id: int) -> Optional[Dict]:
        """Получает проект по ID."""
        return await self._make_request('GET', f'/projects/{project_id}')
    
    # --- Методы для работы с задачами ---
    
    async def get_project_tasks(self, project_id: int) -> Optional[List[Dict]]:
        """Получает все задачи проекта."""
        return await self._make_request('GET', f'/projects/{project_id}/tasks')
    
    async def create_task(self, project_id: int, task_data: Dict) -> Optional[Dict]:
        """Создает новую задачу в проекте."""
        return await self._make_request('POST', f'/projects/{project_id}/tasks', data=task_data)
    
    async def update_task_status(self, task_id: int, status: str, user_id: int) -> bool:
        """Обновляет статус задачи."""
        # Сначала получаем проект, чтобы проверить права доступа
        project = await self.get_project_by_task_id(task_id)
        if not project or project.get('user_id') != user_id:
            return False
        
        task_data = {'status': status}
        result = await self._make_request('PUT', f'/projects/{project["id"]}/tasks/{task_id}', data=task_data)
        return result is not None
    
    async def get_project_by_task_id(self, task_id: int) -> Optional[Dict]:
        """Получает проект по ID задачи (вспомогательный метод)."""
        # В реальном приложении здесь должен быть отдельный эндпоинт
        # Пока что возвращаем None, так как этот метод не реализован в API
        return None
    
    # --- Методы для работы с AI ---
    
    async def generate_project_description_and_roadmap(self, idea: str) -> Optional[Dict]:
        """Генерирует описание проекта и roadmap с помощью AI."""
        data = {'idea': idea}
        return await self._make_request('POST', '/ai/generate-project', data=data)
    
    async def analyze_project_progress(self, project_description: str, completed_tasks: List[str], total_tasks: List[str]) -> Optional[Dict]:
        """Анализирует прогресс проекта с помощью AI."""
        data = {
            'project_description': project_description,
            'completed_tasks': completed_tasks,
            'total_tasks': total_tasks
        }
        return await self._make_request('POST', '/ai/analyze-progress', data=data)
    
    # --- Методы для проверки здоровья API ---
    
    async def health_check(self) -> bool:
        """Проверяет доступность API."""
        result = await self._make_request('GET', '/health')
        return result is not None and result.get('status') == 'ok'
