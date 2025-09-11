# telegram_bot/handlers/projects.py
from telegram import Update
from telegram.ext import ContextTypes
from services.api_client import APIClient
from services.telegram_service import send_projects_list, send_error_message
import logging

logger = logging.getLogger(__name__)

async def projects_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /projects для получения списка проектов пользователя."""
    try:
        user = update.effective_user
        chat_id = update.effective_chat.id
        
        # Проверяем, зарегистрирован ли пользователь
        api_client = APIClient()
        existing_user = await api_client.get_user_by_telegram_id(user.id)
        
        if not existing_user:
            await update.message.reply_text(
                "❌ Сначала зарегистрируйся командой /start"
            )
            return
        
        # Получаем список проектов пользователя
        projects = await api_client.get_user_projects(existing_user['id'])
        
        if projects is None:
            await send_error_message(chat_id, "Ошибка при получении списка проектов.")
            return
        
        # Отправляем список проектов
        await send_projects_list(chat_id, projects)
        
    except Exception as e:
        logger.error(f"Ошибка в projects_command: {e}")
        await send_error_message(chat_id, "Произошла ошибка при получении проектов.")
