from sqlalchemy import Column, Integer, String, DateTime
from src.db.base import Base

class CalendarEvent(Base):
    __tablename__ = "calendar_events"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    start_date = Column(DateTime)
    end_date = Column(DateTime)