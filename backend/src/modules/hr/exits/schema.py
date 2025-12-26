from pydantic import BaseModel
from datetime import datetime

class ExitBase(BaseModel):
    employee_id: int
    exit_date: datetime
    reason: str