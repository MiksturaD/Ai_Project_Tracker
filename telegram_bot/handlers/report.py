# telegram_bot/handlers/report.py
from telegram import Update
from telegram.ext import ContextTypes
from services.api_client import APIClient
from services.telegram_service import send_progress_notification, send_error_message
import logging

logger = logging.getLogger(__name__)

async def report_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /report для генерации отчета о прогрессе проектов."""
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
        
        # Показываем, что бот генерирует отчет
        processing_message = await update.message.reply_text(
            "📊 Генерирую отчет о твоих проектах...\n"
            "AI анализирует прогресс..."
        )
        
        try:
            # Получаем все проекты пользователя
            projects = await api_client.get_user_projects(existing_user['id'])
            
            if not projects:
                await processing_message.edit_text(
                    "📋 У тебя пока нет проектов.\n\n"
                    "Используй /idea для создания первого проекта! 🚀"
                )
                return
            
            # Генерируем отчет для каждого проекта
            for project in projects:
                # Получаем задачи проекта
                tasks = await api_client.get_project_tasks(project['id'])
                
                if not tasks:
                    continue
                
                # Подсчитываем статистику
                total_tasks = len(tasks)
                completed_tasks = len([task for task in tasks if task['status'] == 'completed'])
                progress_percentage = (completed_tasks / total_tasks) * 100
                
                # Получаем анализ от AI
                ai_analysis = await api_client.analyze_project_progress(
                    project['description'],
                    [task['description'] for task in tasks if task['status'] == 'completed'],
                    [task['description'] for task in tasks]
                )
                
                if ai_analysis:
                    # Отправляем уведомление о прогрессе
                    await send_progress_notification(
                        chat_id,
                        project['title'],
                        progress_percentage,
                        ai_analysis.get('progress_analysis', ''),
                        ai_analysis.get('recommendations', '')
                    )
                else:
                    # Если AI анализ недоступен, отправляем базовую статистику
                    await update.message.reply_text(
                        f"📊 <b>Отчет по проекту: {project['title']}</b>\n\n"
                        f"✅ Выполнено задач: {completed_tasks}/{total_tasks}\n"
                        f"📈 Прогресс: {progress_percentage:.1f}%\n\n"
                        f"Продолжайте работу! 💪",
                        parse_mode='HTML'
                    )
            
            # Удаляем сообщение о обработке
            await processing_message.delete()
            
        except Exception as e:
            logger.error(f"Ошибка при генерации отчета: {e}")
            await processing_message.edit_text(
                "❌ Ошибка при генерации отчета. Попробуйте позже."
            )
            
    except Exception as e:
        logger.error(f"Ошибка в report_command: {e}")
        await send_error_message(chat_id, "Произошла ошибка при генерации отчета.")
