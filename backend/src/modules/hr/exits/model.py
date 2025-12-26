from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from src.db.base import Base

class Exit(Base):
    __tablename__ = "exits"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("users.id"))
    exit_date = Column(DateTime)
    reason = Column(String)