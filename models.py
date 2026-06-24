from sqlalchemy import Column, Integer, String, Date, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    scholarships = relationship("Scholarship", back_populates="user")
    reminders = relationship("ReminderLog", back_populates="user")


class Scholarship(Base):
    __tablename__ = "scholarships"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    name = Column(String, index=True)
    amount = Column(Integer, nullable=True)
    deadline_date = Column(Date, index=True)
    status = Column(String, default="NOT_STARTED")  # NOT_STARTED, IN_PROGRESS, ESSAY_DRAFT, SUBMITTED, WON, LOST
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="scholarships")
    reminders = relationship("ReminderLog", back_populates="scholarship")


class ReminderLog(Base):
    __tablename__ = "reminder_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    scholarship_id = Column(Integer, ForeignKey("scholarships.id"), index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    reminder_type = Column(String)  # 30d, 14d, 7d, 1d
    sent_at = Column(DateTime, default=datetime.utcnow)
    
    scholarship = relationship("Scholarship", back_populates="reminders")
    user = relationship("User", back_populates="reminders")
