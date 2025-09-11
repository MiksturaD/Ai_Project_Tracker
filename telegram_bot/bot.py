# telegram_bot/bot.py
import asyncio
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv
import os

# Импортируем обработчики команд
from handlers.start import start_command
from handlers.idea import idea_command
from handlers.projects import projects_command
from handlers.update import update_command
from handlers.report import report_command

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Токен бота из переменных окружения
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

def main():
    """Основная функция для запуска бота."""
    if not BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN не найден в переменных окружения!")
        return

    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()

    # Регистрируем обработчики команд
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("idea", idea_command))
    application.add_handler(CommandHandler("projects", projects_command))
    application.add_handler(CommandHandler("update", update_command))
    application.add_handler(CommandHandler("report", report_command))

    # Обработчик для текстовых сообщений (для команды /idea)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, idea_command))

    # Запускаем бота
    logger.info("Запуск бота...")
    application.run_polling()

if __name__ == '__main__':
    main()
