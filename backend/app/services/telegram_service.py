# backend/app/services/telegram_service.py
import httpx
from typing import Dict, Any, Optional
from ..config import settings

# Настройки для Telegram Bot API
TELEGRAM_BOT_TOKEN = settings.TELEGRAM_BOT_TOKEN
TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"

# Функция для отправки сообщения пользователю
async def send_message(chat_id: int, text: str, parse_mode: str = "HTML") -> bool:
    """
    Отправляет сообщение пользователю в Telegram.
    
    Args:
        chat_id: ID чата пользователя в Telegram
        text: Текст сообщения
        parse_mode: Режим парсинга (HTML или Markdown)
        
    Returns:
        bool: True если сообщение отправлено успешно, False в противном случае
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{TELEGRAM_API_URL}/sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": text,
                    "parse_mode": parse_mode
                }
            )
            return response.status_code == 200
    except Exception as e:
        print(f"Ошибка при отправке сообщения: {e}")
        return False

# Функция для отправки уведомления о прогрессе проекта
async def send_progress_notification(chat_id: int, project_title: str, progress_percentage: float, analysis: str, recommendations: str) -> bool:
    """
    Отправляет уведомление о прогрессе проекта пользователю.
    
    Args:
        chat_id: ID чата пользователя в Telegram
        project_title: Название проекта
        progress_percentage: Процент выполнения проекта
        analysis: Анализ прогресса от AI
        recommendations: Рекомендации от AI
        
    Returns:
        bool: True если уведомление отправлено успешно, False в противном случае
    """
    message = f"""
🚀 <b>Отчет по проекту: {project_title}</b>

�� <b>Прогресс:</b> {progress_percentage:.1f}%

�� <b>Анализ AI:</b>
{analysis}

�� <b>Рекомендации:</b>
{recommendations}

Продолжайте работу! 💪
    """
    
    return await send_message(chat_id, message)

# Функция для отправки приветственного сообщения
async def send_welcome_message(chat_id: int, user_name: str) -> bool:
    """
    Отправляет приветственное сообщение новому пользователю.
    
    Args:
        chat_id: ID чата пользователя в Telegram
        user_name: Имя пользователя
        
    Returns:
        bool: True если сообщение отправлено успешно, False в противном случае
    """
    message = f"""
�� Привет, {user_name}!

Добро пожаловать в <b>AI Project Tracker</b>! 🤖

Я помогу тебе:
• �� Зафиксировать идеи и превратить их в планы
• 🗺️ Создать roadmap из 5-7 задач
• �� Отслеживать прогресс проектов
• �� Получать рекомендации от AI

<b>Доступные команды:</b>
/start - Регистрация
/idea - Отправить идею
/projects - Мои проекты
/update - Обновить статус задачи
/report - Получить отчет

Начнем с команды /idea! 🚀
    """
    
    return await send_message(chat_id, message)

# Функция для отправки сообщения об успешном создании проекта
async def send_project_created_message(chat_id: int, project_title: str, roadmap: str) -> bool:
    """
    Отправляет сообщение об успешном создании проекта.
    
    Args:
        chat_id: ID чата пользователя в Telegram
        project_title: Название проекта
        roadmap: Roadmap проекта
        
    Returns:
        bool: True если сообщение отправлено успешно, False в противном случае
    """
    message = f"""
✅ <b>Проект создан успешно!</b>

�� <b>Название:</b> {project_title}

��️ <b>Roadmap:</b>
{roadmap}

Теперь ты можешь:
• Использовать /projects для просмотра всех проектов
• Использовать /update для обновления статуса задач
• Использовать /report для получения отчета о прогрессе

Удачи в реализации! 🚀
    """
    
    return await send_message(chat_id, message)

# Функция для отправки списка проектов
async def send_projects_list(chat_id: int, projects: list) -> bool:
    """
    Отправляет список проектов пользователя.
    
    Args:
        chat_id: ID чата пользователя в Telegram
        projects: Список проектов пользователя
        
    Returns:
        bool: True если сообщение отправлено успешно, False в противном случае
    """
    if not projects:
        message = "📋 У тебя пока нет проектов.\n\nИспользуй /idea для создания первого проекта! ��"
    else:
        message = "�� <b>Твои проекты:</b>\n\n"
        for i, project in enumerate(projects, 1):
            message += f"{i}. <b>{project['title']}</b>\n"
            if project.get('description'):
                message += f"   {project['description']}\n"
            message += f"   ID: {project['id']}\n\n"
        
        message += "Используй /update [ID проекта] [статус] для обновления статуса задач."
    
    return await send_message(chat_id, message)

# Функция для отправки сообщения об ошибке
async def send_error_message(chat_id: int, error_text: str = "Произошла ошибка. Попробуйте позже.") -> bool:
    """
    Отправляет сообщение об ошибке пользователю.
    
    Args:
        chat_id: ID чата пользователя в Telegram
        error_text: Текст ошибки
        
    Returns:
        bool: True если сообщение отправлено успешно, False в противном случае
    """
    message = f"❌ {error_text}"
    return await send_message(chat_id, message)
