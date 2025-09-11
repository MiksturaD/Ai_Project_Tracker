# telegram_bot/handlers/idea.py
from telegram import Update
from telegram.ext import ContextTypes
from services.api_client import APIClient
from services.telegram_service import send_project_created_message, send_error_message
import logging

logger = logging.getLogger(__name__)

async def idea_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /idea для создания нового проекта из идеи."""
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
        
        # Получаем текст сообщения (идею)
        idea_text = update.message.text
        
        # Если это команда /idea без текста, запрашиваем идею
        if idea_text == '/idea':
            await update.message.reply_text(
                "💡 Отправь мне свою идею, и я создам для неё план!\n\n"
                "Просто напиши описание того, что ты хочешь реализовать."
            )
            return
        
        # Показываем, что бот обрабатывает идею
        processing_message = await update.message.reply_text(
            "🤖 Обрабатываю твою идею...\n"
            "AI генерирует описание и roadmap..."
        )
        
        try:
            # Отправляем идею в AI для генерации описания и roadmap
            ai_response = await api_client.generate_project_description_and_roadmap(idea_text)
            
            if not ai_response:
                await processing_message.edit_text(
                    "❌ Ошибка при генерации проекта. Попробуйте позже."
                )
                return
            
            # Создаем проект в базе данных
            project_data = {
                'title': f"Проект: {idea_text[:50]}...",  # Ограничиваем длину заголовка
                'description': ai_response.get('description', ''),
                'roadmap': ai_response.get('roadmap', ''),
                'user_id': existing_user['id']
            }
            
            new_project = await api_client.create_project(project_data)
            
            if new_project:
                # Удаляем сообщение о обработке
                await processing_message.delete()
                
                # Отправляем сообщение об успешном создании проекта
                await send_project_created_message(
                    chat_id, 
                    new_project['title'], 
                    new_project['roadmap']
                )
            else:
                await processing_message.edit_text(
                    "❌ Ошибка при создании проекта. Попробуйте позже."
                )
                
        except Exception as e:
            logger.error(f"Ошибка при обработке идеи: {e}")
            await processing_message.edit_text(
                "❌ Произошла ошибка при обработке идеи. Попробуйте позже."
            )
            
    except Exception as e:
        logger.error(f"Ошибка в idea_command: {e}")
        await send_error_message(chat_id, "Произошла ошибка при обработке команды.")
