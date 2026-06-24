from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from email_service import check_and_send_reminders
from database import SessionLocal
import logging

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()


def scheduled_reminder_check():
    """Scheduled task to check and send reminders"""
    try:
        db = SessionLocal()
        check_and_send_reminders(db)
        db.close()
        logger.info("Scheduled reminder check completed")
    except Exception as e:
        logger.error(f"Error in scheduled reminder check: {e}")


def start_scheduler():
    """Start the background scheduler"""
    if not scheduler.running:
        # Run every day at 9 AM
        scheduler.add_job(
            scheduled_reminder_check,
            trigger=CronTrigger(hour=9, minute=0),
            id="reminder_check",
            name="Check and send scholarship reminders",
            replace_existing=True
        )
        scheduler.start()
        logger.info("Scheduler started")


def stop_scheduler():
    """Stop the background scheduler"""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Scheduler stopped")
