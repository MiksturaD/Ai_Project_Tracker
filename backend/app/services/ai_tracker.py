import asyncio
import schedule
import time
import logging
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from ..database import SessionLocal
from .. import models
from .ai_service import analyze_project_progress
from .telegram_service import send_progress_notification

logger = logging.getLogger(__name__)

class AITracker:
    def __init__(self):
        self.is_running = False

    async def check_all_projects(self):
        db = SessionLocal()
        try:
            projects = db.query(models.Project).all()
            for project in projects:
                await self._check_project(db, project)
        except Exception as e:
            logger.error(f"AITracker error: {e}")
        finally:
            db.close()

    async def _check_project(self, db: Session, project: models.Project):
        tasks = db.query(models.Task).filter(models.Task.project_id == project.id).all()
        if not tasks:
            return
        total_tasks = [t.description for t in tasks]
        completed_tasks = [t.description for t in tasks if t.status == "completed"]
        completion = (len(completed_tasks) / len(total_tasks)) * 100 if total_tasks else 0.0

        ai = await analyze_project_progress(
            project_description=project.description or "",
            completed_tasks=completed_tasks,
            total_tasks=total_tasks,
        )
        user = db.query(models.User).filter(models.User.id == project.user_id).first()
        if user and user.telegram_id:
            await send_progress_notification(
                chat_id=user.telegram_id,
                project_title=project.title,
                progress_percentage=completion,
                analysis=ai.get("analysis", "Нет данных"),
                recommendations=ai.get("recommendations", "Нет рекомендаций"),
            )

    def start_scheduler(self):
        self.is_running = True
        schedule.every().day.at("09:00").do(self._run_daily)
        logger.info("AITracker started. Daily at 09:00")
        while self.is_running:
            schedule.run_pending()
            time.sleep(60)

    def _run_daily(self):
        try:
            asyncio.run(self.check_all_projects())
        except Exception as e:
            logger.error(f"AITracker run error: {e}")

    def stop(self):
        self.is_running = False
        schedule.clear()

ai_tracker = AITracker()

def start_ai_tracker_threaded():
    import threading
    t = threading.Thread(target=ai_tracker.start_scheduler, daemon=True)
    t.start()
