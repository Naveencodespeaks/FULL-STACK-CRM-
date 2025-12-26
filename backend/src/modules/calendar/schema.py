from pydantic import BaseModel
from datetime import datetime

class CalendarEventBase(BaseModel):
    title: str
    start_date: datetime
    end_date: datetime