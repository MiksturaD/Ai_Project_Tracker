# telegram_bot/handlers/update.py
from telegram import Update
from telegram.ext import ContextTypes
from services.api_client import APIClient
from services.telegram_service import send_error_message
import logging

logger = logging.getLogger(__name__)

async def update_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /update для обновления статуса задачи."""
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
        
        # Получаем аргументы команды
        command_args = context.args
        
        if len(command_args) < 2:
            await update.message.reply_text(
                "❌ Неверный формат команды.\n\n"
                "Используй: /update <номер_задачи> <статус>\n\n"
                "Примеры:\n"
                "/update 1 completed\n"
                "/update 2 in_progress\n"
                "/update 3 pending\n\n"
                "Доступные статусы: pending, in_progress, completed"
            )
            return
        
        try:
            task_id = int(command_args[0])
            new_status = command_args[1].lower()
            
            # Проверяем, что статус валидный
            valid_statuses = ['pending', 'in_progress', 'completed']
            if new_status not in valid_statuses:
                await update.message.reply_text(
                    f"❌ Неверный статус: {new_status}\n\n"
                    f"Доступные статусы: {', '.join(valid_statuses)}"
                )
                return
            
            # Обновляем статус задачи
            success = await api_client.update_task_status(task_id, new_status, existing_user['id'])
            
            if success:
                status_emoji = {
                    'pending': '⏳',
                    'in_progress': '🔄',
                    'completed': '✅'
                }
                
                await update.message.reply_text(
                    f"{status_emoji.get(new_status, '📝')} Статус задачи #{task_id} обновлен на: <b>{new_status}</b>",
                    parse_mode='HTML'
                )
            else:
                await send_error_message(chat_id, "Ошибка при обновлении статуса задачи. Проверьте номер задачи.")
                
        except ValueError:
            await update.message.reply_text(
                "❌ Номер задачи должен быть числом.\n\n"
                "Используй: /update <номер_задачи> <статус>"
            )
            
    except Exception as e:
        logger.error(f"Ошибка в update_command: {e}")
        await send_error_message(chat_id, "Произошла ошибка при обновлении задачи.")
