from sqlalchemy import Column, Integer, String, DateTime, Text
from src.db.base import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    action = Column(String, nullable=False)
    resource = Column(String)
    details = Column(Text)
    timestamp = Column(DateTime)