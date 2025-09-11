# telegram_bot/handlers/start.py
from telegram import Update
from telegram.ext import ContextTypes
from services.api_client import APIClient
from services.telegram_service import send_welcome_message
import logging

logger = logging.getLogger(__name__)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start для регистрации пользователя."""
    try:
        user = update.effective_user
        chat_id = update.effective_chat.id
        
        # Проверяем, зарегистрирован ли пользователь
        api_client = APIClient()
        existing_user = await api_client.get_user_by_telegram_id(user.id)
        
        if existing_user:
            await update.message.reply_text(
                f"Привет, {existing_user['name']}! 👋\n\n"
                "Ты уже зарегистрирован в системе.\n"
                "Используй /idea для создания нового проекта!"
            )
            return
        
        # Если пользователь не зарегистрирован, запрашиваем данные
        await update.message.reply_text(
            "�� Добро пожаловать в AI Project Tracker!\n\n"
            "Для регистрации мне нужны твои данные:\n"
            "1. Имя\n"
            "2. Email\n\n"
            "Отправь их в формате:\n"
            "<b>Имя: Твое имя</b>\n"
            "<b>Email: твой@email.com</b>",
            parse_mode='HTML'
        )
        
        # Сохраняем состояние для ожидания данных пользователя
        context.user_data['waiting_for_registration'] = True
        
    except Exception as e:
        logger.error(f"Ошибка в start_command: {e}")
        await update.message.reply_text(
            "❌ Произошла ошибка при регистрации. Попробуйте позже."
        )

async def handle_registration_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик для данных регистрации пользователя."""
    try:
        if not context.user_data.get('waiting_for_registration'):
            return
        
        user = update.effective_user
        chat_id = update.effective_chat.id
        message_text = update.message.text
        
        # Парсим данные пользователя
        lines = message_text.split('\n')
        name = None
        email = None
        
        for line in lines:
            line = line.strip()
            if line.startswith('Имя:'):
                name = line.replace('Имя:', '').strip()
            elif line.startswith('Email:'):
                email = line.replace('Email:', '').strip()
        
        if not name or not email:
            await update.message.reply_text(
                "❌ Неверный формат данных.\n\n"
                "Отправь данные в формате:\n"
                "<b>Имя: Твое имя</b>\n"
                "<b>Email: твой@email.com</b>",
                parse_mode='HTML'
            )
            return
        
        # Регистрируем пользователя через API
        api_client = APIClient()
        user_data = {
            'name': name,
            'email': email,
            'telegram_id': user.id,
            'is_admin': False
        }
        
        new_user = await api_client.create_user(user_data)
        
        if new_user:
            # Очищаем состояние ожидания
            context.user_data['waiting_for_registration'] = False
            
            # Отправляем приветственное сообщение
            await send_welcome_message(chat_id, name)
        else:
            await update.message.reply_text(
                "❌ Ошибка при регистрации. Попробуйте позже."
            )
            
    except Exception as e:
        logger.error(f"Ошибка в handle_registration_data: {e}")
        await update.message.reply_text(
            "❌ Произошла ошибка при регистрации. Попробуйте позже."
        )
