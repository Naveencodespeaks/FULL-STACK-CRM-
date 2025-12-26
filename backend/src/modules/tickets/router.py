from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
import math

from src.core.dependencies import get_db, get_current_user, get_pagination_params
from src.modules.tickets.service import TicketService
from src.modules.tickets.schema import (
    TicketCreate, TicketUpdate, TicketResponse, TicketDetailResponse,
    TicketListResponse, TicketCommentCreate, TicketCommentResponse,
    TicketStatusChange, TicketReopen, TicketAssign, TicketFilters, TicketSort,
    TicketStatusEnum, TicketPriorityEnum, TicketCursorFilters, CursorPaginationMeta
)

router = APIRouter(prefix="/tickets", tags=["tickets"])

@router.post("/", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    ticket_data: TicketCreate,
    current_user: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new ticket"""
    service = TicketService(db)
    result = await service.create_ticket(ticket_data, current_user)
    return result["ticket"]

@router.get("/", response_model=TicketListResponse)
async def list_tickets(
    # Pagination
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    
    # Filtering
    status: Optional[List[TicketStatusEnum]] = Query(None, description="Filter by status"),
    priority: Optional[List[TicketPriorityEnum]] = Query(None, description="Filter by priority"),
    category_id: Optional[List[int]] = Query(None, description="Filter by category"),
    assigned_to: Optional[int] = Query(None, description="Filter by assigned user"),
    created_by: Optional[int] = Query(None, description="Filter by creator"),
    
    # Sorting
    sort_field: str = Query("created_at", regex="^(created_at|priority|due_at|updated_at)$"),
    sort_direction: str = Query("desc", regex="^(asc|desc)$"),
    
    # Dependencies
    current_user: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List tickets with filtering, sorting, and pagination.
    
    **Performance Features:**
    - Uses database indexes for all filters
    - SQL-based sorting (no Python sorting)
    - Efficient pagination with limit/offset
    - Optimized for 10,000+ records
    """
    service = TicketService(db)
    
    # Build filters
    filters = TicketFilters(
        status=status,
        priority=priority,
        category_id=category_id,
        assigned_to=assigned_to,
        created_by=created_by
    )
    
    # Build sort
    sort = TicketSort(field=sort_field, direction=sort_direction)
    
    result = await service.list_tickets(filters, sort, page, size)
    return result

@router.get("/{ticket_id}", response_model=TicketDetailResponse)
async def get_ticket(
    ticket_id: int,
    current_user: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get ticket details with comments and attachments"""
    service = TicketService(db)
    result = await service.get_ticket_detail(ticket_id)
    return result["ticket"]

@router.put("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: int,
    update_data: TicketUpdate,
    version: Optional[int] = Query(None, description="Expected version for optimistic locking"),
    current_user: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update ticket with optimistic locking.
    
    **Concurrency Control:**
    - Pass 'version' parameter to prevent race conditions
    - Returns 409 Conflict if ticket was modified by another user
    """
    service = TicketService(db)
    result = await service.update_ticket(ticket_id, update_data, current_user, version)
    return result["ticket"]

@router.post("/{ticket_id}/assign", response_model=TicketResponse)
async def assign_ticket(
    ticket_id: int,
    assign_data: TicketAssign,
    current_user: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Assign ticket to a user"""
    service = TicketService(db)
    result = await service.assign_ticket(ticket_id, assign_data, current_user)
    return result["ticket"]

@router.post("/{ticket_id}/close", response_model=TicketResponse)
async def close_ticket(
    ticket_id: int,
    reason: Optional[str] = Query(None, description="Reason for closing"),
    current_user: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Close a resolved ticket"""
    service = TicketService(db)
    result = await service.close_ticket(ticket_id, current_user, reason)
    return result["ticket"]

@router.post("/{ticket_id}/reopen", response_model=TicketResponse)
async def reopen_ticket(
    ticket_id: int,
    reopen_data: TicketReopen,
    current_user: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Reopen a closed ticket with mandatory reason"""
    service = TicketService(db)
    result = await service.reopen_ticket(ticket_id, reopen_data, current_user)
    return result["ticket"]

@router.post("/{ticket_id}/comments", response_model=TicketCommentResponse, status_code=status.HTTP_201_CREATED)
async def add_comment(
    ticket_id: int,
    comment_data: TicketCommentCreate,
    current_user: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Add comment to ticket"""
    service = TicketService(db)
    result = await service.add_comment(ticket_id, comment_data, current_user)
    return result["comment"]

@router.get("/stats/dashboard")
async def get_dashboard_stats(
    current_user: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get dashboard statistics.
    
    **Performance:**
    - Single query with conditional aggregation
    - Uses indexes for efficient counting
    - Suitable for caching
    """
    service = TicketService(db)
    result = await service.get_dashboard_stats()
    return result["stats"]

@router.get("/my/created")
async def get_my_created_tickets(
    limit: int = Query(10, ge=1, le=50),
    current_user: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get tickets created by current user"""
    service = TicketService(db)
    tickets = await service.repository.get_tickets_by_user(current_user, "created", limit)
    return {"tickets": tickets}

@router.get("/my/assigned")
async def get_my_assigned_tickets(
    limit: int = Query(10, ge=1, le=50),
    current_user: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get tickets assigned to current user"""
    service = TicketService(db)
    tickets = await service.repository.get_tickets_by_user(current_user, "assigned", limit)
    return {"tickets": tickets}

@router.get("/cursor", response_model=TicketListResponse)
async def list_tickets_cursor(
    # Pagination
    size: int = Query(20, ge=1, le=100, description="Page size"),
    cursor: Optional[str] = Query(None, description="Pagination cursor"),
    cursor_direction: str = Query("next", regex="^(next|prev)$"),
    
    # Filtering
    status: Optional[List[TicketStatusEnum]] = Query(None, description="Filter by status"),
    priority: Optional[List[TicketPriorityEnum]] = Query(None, description="Filter by priority"),
    category_id: Optional[List[int]] = Query(None, description="Filter by category"),
    assigned_to: Optional[int] = Query(None, description="Filter by assigned user"),
    created_by: Optional[int] = Query(None, description="Filter by creator"),
    
    # Sorting
    sort_field: str = Query("created_at", regex="^(created_at|priority|due_at|updated_at)$"),
    sort_direction: str = Query("desc", regex="^(asc|desc)$"),
    
    # Dependencies
    current_user: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Cursor-based pagination for better performance at scale.
    
    **Performance Benefits:**
    - O(log n + limit) vs O(offset + limit) for offset pagination
    - Consistent results during concurrent modifications
    - Better for deep pagination (page 1000+)
    """
    service = TicketService(db)
    
    # Build filters
    filters = TicketCursorFilters(
        status=status,
        priority=priority,
        category_id=category_id,
        assigned_to=assigned_to,
        created_by=created_by,
        cursor=cursor,
        cursor_direction=cursor_direction
    )
    
    # Build sort
    sort = TicketSort(field=sort_field, direction=sort_direction)
    
    result = await service.list_tickets_cursor(filters, sort, size)
    return result
    
@router.get("/validate-performance")
async def validate_query_performance(
    current_user: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Validate query performance using EXPLAIN ANALYZE.
    
    **Development/Testing endpoint** - validates that all critical
    queries use proper indexes and meet performance requirements.
    """
    from src.utils.query_validator import validate_tickets_queries
    
    results = await validate_tickets_queries(db)
    
    # Summary
    total_queries = len(results)
    passed_queries = sum(1 for r in results.values() if r.get("performance_grade", "F") in ["A", "B"])
    
    return {
        "summary": {
            "total_queries": total_queries,
            "passed_queries": passed_queries,
            "pass_rate": f"{(passed_queries/total_queries)*100:.1f}%" if total_queries > 0 else "0%"
        },
        "results": results
    }

@router.get("/overdue")
async def get_overdue_tickets(
    limit: int = Query(100, ge=1, le=500),
    current_user: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get overdue tickets for SLA monitoring.
    
    **Performance:**
    - Uses composite index on (due_at, status)
    - Sorted by due_at for priority handling
    """
    service = TicketService(db)
    tickets = await service.repository.get_overdue_tickets(limit)
    return {"tickets": tickets}