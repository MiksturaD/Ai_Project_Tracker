# backend/app/services/ai_service.py
import openai
from typing import List, Dict, Any
from ..config import settings

# Настройка клиента OpenAI
openai.api_key = settings.OPENAI_API_KEY

# Функция для генерации описания идеи и roadmap
async def generate_project_description_and_roadmap(idea: str) -> Dict[str, str]:
    """
    Генерирует описание идеи и roadmap из 5-7 задач с помощью OpenAI.
    
    Args:
        idea: Исходная идея пользователя
        
    Returns:
        Dict с ключами 'description' и 'roadmap'
    """
    try:
        # Формируем промпт для OpenAI
        prompt = f"""
        Проанализируй следующую идею и создай для неё:
        1. Краткое описание проекта (2-3 предложения)
        2. Roadmap из 5-7 конкретных задач для реализации этой идеи
        
        Идея: {idea}
        
        Ответ предоставь в следующем формате:
        ОПИСАНИЕ: [описание проекта]
        ROADMAP: [список задач, каждая с новой строки, начинающаяся с номера]
        """
        
        # Отправляем запрос к OpenAI
        response = await openai.ChatCompletion.acreate(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Ты - эксперт по планированию проектов. Создавай конкретные и выполнимые задачи."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000,
            temperature=0.7
        )
        
        # Получаем ответ от OpenAI
        ai_response = response.choices[0].message.content
        
        # Парсим ответ
        lines = ai_response.split('\n')
        description = ""
        roadmap = ""
        
        current_section = None
        for line in lines:
            line = line.strip()
            if line.startswith('ОПИСАНИЕ:'):
                current_section = 'description'
                description = line.replace('ОПИСАНИЕ:', '').strip()
            elif line.startswith('ROADMAP:'):
                current_section = 'roadmap'
                roadmap = line.replace('ROADMAP:', '').strip()
            elif current_section == 'description' and line:
                description += " " + line
            elif current_section == 'roadmap' and line:
                roadmap += "\n" + line
        
        return {
            "description": description,
            "roadmap": roadmap
        }
        
    except Exception as e:
        # В случае ошибки возвращаем базовое описание
        return {
            "description": f"Проект на основе идеи: {idea}",
            "roadmap": "1. Проанализировать требования\n2. Создать техническое задание\n3. Разработать MVP\n4. Протестировать решение\n5. Запустить продукт"
        }

# Функция для анализа прогресса проекта
async def analyze_project_progress(project_description: str, completed_tasks: List[str], total_tasks: List[str]) -> Dict[str, str]:
    """
    Анализирует прогресс проекта и предоставляет рекомендации.
    
    Args:
        project_description: Описание проекта
        completed_tasks: Список выполненных задач
        total_tasks: Список всех задач проекта
        
    Returns:
        Dict с ключами 'progress_analysis' и 'recommendations'
    """
    try:
        # Формируем промпт для анализа прогресса
        prompt = f"""
        Проанализируй прогресс проекта и дай рекомендации:
        
        Описание проекта: {project_description}
        
        Выполненные задачи:
        {chr(10).join(completed_tasks) if completed_tasks else 'Нет выполненных задач'}
        
        Все задачи проекта:
        {chr(10).join(total_tasks)}
        
        Проанализируй:
        1. Процент выполнения проекта
        2. Что может мешать прогрессу
        3. Что делать дальше
        4. Рекомендации по ускорению работы
        
        Ответ предоставь в формате:
        АНАЛИЗ: [анализ прогресса]
        РЕКОМЕНДАЦИИ: [рекомендации]
        """
        
        # Отправляем запрос к OpenAI
        response = await openai.ChatCompletion.acreate(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Ты - эксперт по управлению проектами. Анализируй прогресс и давай практические рекомендации."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=800,
            temperature=0.7
        )
        
        # Получаем ответ от OpenAI
        ai_response = response.choices[0].message.content
        
        # Парсим ответ
        lines = ai_response.split('\n')
        analysis = ""
        recommendations = ""
        
        current_section = None
        for line in lines:
            line = line.strip()
            if line.startswith('АНАЛИЗ:'):
                current_section = 'analysis'
                analysis = line.replace('АНАЛИЗ:', '').strip()
            elif line.startswith('РЕКОМЕНДАЦИИ:'):
                current_section = 'recommendations'
                recommendations = line.replace('РЕКОМЕНДАЦИИ:', '').strip()
            elif current_section == 'analysis' and line:
                analysis += " " + line
            elif current_section == 'recommendations' and line:
                recommendations += " " + line
        
        return {
            "progress_analysis": analysis,
            "recommendations": recommendations
        }
        
    except Exception as e:
        # В случае ошибки возвращаем базовый анализ
        progress_percentage = (len(completed_tasks) / len(total_tasks)) * 100 if total_tasks else 0
        return {
            "progress_analysis": f"Проект выполнен на {progress_percentage:.1f}%",
            "recommendations": "Продолжайте работу над оставшимися задачами. Рассмотрите возможность делегирования или изменения приоритетов."
        }

# Функция для запуска AI трекера (будет использоваться в фоновом режиме)
async def start_ai_tracker():
    """
    Запускает AI трекер, который будет проверять проекты каждые 24 часа.
    В реальном приложении здесь будет логика для периодической проверки проектов.
    """
    # TODO: Реализовать логику для периодической проверки проектов
    # Например, с использованием APScheduler или Celery
    pass
