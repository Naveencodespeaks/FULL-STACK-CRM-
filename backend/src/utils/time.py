from datetime import datetime, timezone

def utc_now():
    return datetime.now(timezone.utc)

def format_datetime(dt: datetime) -> str:
    return dt.isoformat()