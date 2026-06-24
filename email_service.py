import os
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models import Scholarship, ReminderLog, User
import logging

logger = logging.getLogger(__name__)

SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
SENDGRID_FROM_EMAIL = os.getenv("SENDGRID_FROM_EMAIL", "noreply@scholarshiptracker.com")


def send_reminder_email(scholarship: Scholarship, reminder_type: str):
    """Send email reminder (MVP: just logs for now)"""
    try:
        if not SENDGRID_API_KEY:
            logger.info(f"[DEV MODE] Would send {reminder_type} reminder for: {scholarship.name} to {scholarship.user.email}")
            return True
        
        # Production: Send via SendGrid
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Mail
        
        days_left = (scholarship.deadline_date - datetime.now().date()).days
        
        message = Mail(
            from_email=SENDGRID_FROM_EMAIL,
            to_emails=scholarship.user.email,
            subject=f"Scholarship deadline in {days_left} days: {scholarship.name}",
            html_content=f"""
            <h2>{scholarship.name}</h2>
            <p><strong>Deadline:</strong> {scholarship.deadline_date}</p>
            <p><strong>Days Left:</strong> {days_left}</p>
            <p><strong>Amount:</strong> ${scholarship.amount or 'Unknown'}</p>
            <p><strong>Status:</strong> {scholarship.status}</p>
            <p><strong>Notes:</strong> {scholarship.notes or 'None'}</p>
            <hr>
            <a href="https://scholarshiptracker.com/dashboard">View on Dashboard</a>
            """,
        )
        
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)
        logger.info(f"Email sent: {response.status_code}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        return False


def check_and_send_reminders(db: Session):
    """Check all scholarships and send reminders if needed"""
    today = datetime.now().date()
    reminder_days = [30, 14, 7, 1]
    
    scholarships = db.query(Scholarship).all()
    
    for scholarship in scholarships:
        days_left = (scholarship.deadline_date - today).days
        
        if days_left in reminder_days:
            reminder_type = f"{days_left}d"
            
            # Check if reminder already sent
            existing = db.query(ReminderLog).filter(
                ReminderLog.scholarship_id == scholarship.id,
                ReminderLog.reminder_type == reminder_type
            ).first()
            
            if not existing:
                # Send email
                if send_reminder_email(scholarship, reminder_type):
                    # Log the reminder
                    log = ReminderLog(
                        scholarship_id=scholarship.id,
                        user_id=scholarship.user_id,
                        reminder_type=reminder_type
                    )
                    db.add(log)
                    db.commit()
                    logger.info(f"Reminder logged: {scholarship.name} ({reminder_type})")
