from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List, Union
from enum import Enum
# from src.modules.tickets.model import TicketFilters,TicketAttachment

# Enums for validation
class TicketStatusEnum(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved" 
    CLOSED = "closed"
    REOPENED = "reopened"

class TicketPriorityEnum(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

# Base schemas
class TicketCategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    department: str = Field(..., min_length=1, max_length=50)

class TicketCategoryCreate(TicketCategoryBase):
    pass

class TicketCategoryResponse(TicketCategoryBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    is_active: bool

# Ticket schemas
class TicketBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    priority: TicketPriorityEnum = TicketPriorityEnum.MEDIUM

class TicketCreate(TicketBase):
    category_id: int = Field(..., gt=0)

class TicketUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    priority: Optional[TicketPriorityEnum] = None
    status: Optional[TicketStatusEnum] = None
    assigned_to: Optional[int] = Field(None, gt=0)

class TicketAssign(BaseModel):
    assigned_to: int = Field(..., gt=0)
    reason: Optional[str] = None

class TicketStatusChange(BaseModel):
    status: TicketStatusEnum
    reason: Optional[str] = None

class TicketReopen(BaseModel):
    reason: str = Field(..., min_length=1, max_length=500)

# Comment schemas
class TicketCommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=10000)
    is_internal: bool = False

class TicketCommentCreate(TicketCommentBase):
    pass

class TicketCommentResponse(TicketCommentBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    ticket_id: int
    author_id: int
    created_at: datetime

# Attachment schemas
class TicketAttachmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    ticket_id: int
    filename: str
    file_size: int
    content_type: str
    uploaded_by: int
    uploaded_at: datetime

# Main ticket response
class TicketResponse(TicketBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    status: TicketStatusEnum
    category_id: int
    created_by: int
    assigned_to: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    due_at: Optional[datetime] = None
    version: int

class TicketDetailResponse(TicketResponse):
    """Extended response with related data"""
    category: TicketCategoryResponse
    comments: List[TicketCommentResponse] = []
    attachments: List[TicketAttachmentResponse] = []

# List and pagination schemas
class TicketListItem(BaseModel):
    """Optimized schema for list views - only essential fields"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    title: str
    status: TicketStatusEnum
    priority: TicketPriorityEnum
    category_id: int
    created_by: int
    assigned_to: Optional[int] = None
    created_at: datetime
    due_at: Optional[datetime] = None

class PaginationMeta(BaseModel):
    page: int
    size: int
    total: int
    pages: int
    has_next: bool
    has_prev: bool

class CursorPaginationMeta(BaseModel):
    size: int
    has_next: bool
    next_cursor: Optional[str] = None
    prev_cursor: Optional[str] = None

class TicketListResponse(BaseModel):
    items: List[TicketListItem]
    meta: Union[PaginationMeta, CursorPaginationMeta]


# Filter schemas
class TicketFilters(BaseModel):
    status: Optional[List[TicketStatusEnum]] = None
    priority: Optional[List[TicketPriorityEnum]] = None
    category_id: Optional[List[int]] = None
    assigned_to: Optional[int] = None
    created_by: Optional[int] = None
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    due_before: Optional[datetime] = None  # For SLA monitoring


class TicketCursorFilters(TicketFilters):
    cursor: Optional[str] = None
    cursor_direction: str = Field(default="next", pattern="^(next|prev)$")


class TicketSort(BaseModel):
    field: str = Field(default="created_at", pattern="^(created_at|priority|due_at|updated_at)$")
    direction: str = Field(default="desc", pattern="^(asc|desc)$")

# Status history
class TicketStatusHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    ticket_id: int
    from_status: Optional[TicketStatusEnum]
    to_status: TicketStatusEnum
    changed_by: int
    reason: Optional[str]
    changed_at: datetime