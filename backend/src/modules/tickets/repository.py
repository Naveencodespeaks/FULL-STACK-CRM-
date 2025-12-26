from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, func, and_, or_, desc, asc, text
from sqlalchemy.orm import selectinload, joinedload
from typing import Optional, List, Tuple, Dict, Any
from datetime import datetime
import math
import base64
import json

from src.modules.tickets.model import (
    Ticket, TicketCategory, TicketComment, TicketAttachment, 
    TicketStatusHistory, TicketStatus, TicketPriority
)
from src.modules.tickets.schema import TicketFilters, TicketSort

class TicketRepository:
    """High-performance repository using optimized SQL queries"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_ticket(self, ticket_data: Dict[str, Any]) -> Ticket:
        """Create ticket with atomic operation"""
        ticket = Ticket(**ticket_data)
        self.session.add(ticket)
        await self.session.flush()  # Get ID without committing
        await self.session.refresh(ticket)
        return ticket
    
    async def get_ticket_by_id(self, ticket_id: int, include_relations: bool = False) -> Optional[Ticket]:
        """Get ticket by ID with optional eager loading"""
        query = select(Ticket).where(Ticket.id == ticket_id)
        
        if include_relations:
            # Use selectinload to avoid N+1 queries
            query = query.options(
                joinedload(Ticket.category),
                selectinload(Ticket.comments),
                selectinload(Ticket.attachments)
            )
        
        result = await self.session.execute(query)
        return result.scalar_one_or_none()
    
    async def update_ticket(
        self, 
        ticket_id: int, 
        update_data: Dict[str, Any], 
        expected_version: Optional[int] = None
    ) -> Optional[Ticket]:
        """Update ticket with optimistic locking"""
        # Build WHERE clause with version check for optimistic locking
        where_clause = Ticket.id == ticket_id
        if expected_version is not None:
            where_clause = and_(where_clause, Ticket.version == expected_version)
            update_data['version'] = expected_version + 1
        
        # Atomic update
        stmt = (
            update(Ticket)
            .where(where_clause)
            .values(**update_data)
            .returning(Ticket.id)
        )
        
        result = await self.session.execute(stmt)
        updated_id = result.scalar_one_or_none()
        
        if updated_id:
            return await self.get_ticket_by_id(updated_id)
        return None
    
    async def list_tickets(
        self,
        filters: TicketFilters,
        sort: TicketSort,
        offset: int,
        limit: int
    ) -> Tuple[List[Ticket], int]:
        """
        High-performance ticket listing with:
        - Dynamic filtering using indexed columns
        - SQL-based sorting 
        - Pagination
        - Count optimization
        """
        # Base query - only select needed columns for list view
        base_query = select(Ticket)
        count_query = select(func.count(Ticket.id))
        
        # Apply filters using indexed columns
        where_conditions = self._build_filter_conditions(filters)
        
        if where_conditions:
            where_clause = and_(*where_conditions)
            base_query = base_query.where(where_clause)
            count_query = count_query.where(where_clause)
        
        # Apply sorting - CRITICAL: Use SQL ORDER BY, never Python sorting
        sort_column = getattr(Ticket, sort.field)
        if sort.direction == "desc":
            base_query = base_query.order_by(desc(sort_column))
        else:
            base_query = base_query.order_by(asc(sort_column))
        
        # Add secondary sort by ID for consistent pagination
        base_query = base_query.order_by(desc(Ticket.id))
        
        # Apply pagination
        base_query = base_query.offset(offset).limit(limit)
        
        # Execute queries concurrently
        tickets_result = await self.session.execute(base_query)
        count_result = await self.session.execute(count_query)
        
        tickets = tickets_result.scalars().all()
        total = count_result.scalar()
        
        return list(tickets), total
    
    async def get_tickets_by_user(
        self, 
        user_id: int, 
        role: str = "created",  # "created" or "assigned"
        limit: int = 10
    ) -> List[Ticket]:
        """Get user's tickets using optimized index"""
        if role == "assigned":
            query = (
                select(Ticket)
                .where(Ticket.assigned_to == user_id)
                .order_by(desc(Ticket.created_at))
                .limit(limit)
            )
        else:
            query = (
                select(Ticket)
                .where(Ticket.created_by == user_id)
                .order_by(desc(Ticket.created_at))
                .limit(limit)
            )
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def get_overdue_tickets(self, limit: int = 100) -> List[Ticket]:
        """Get overdue tickets using SLA index"""
        query = (
            select(Ticket)
            .where(
                and_(
                    Ticket.due_at < func.now(),
                    Ticket.status.in_([TicketStatus.OPEN, TicketStatus.IN_PROGRESS])
                )
            )
            .order_by(asc(Ticket.due_at))
            .limit(limit)
        )
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def get_ticket_stats(self) -> Dict[str, Any]:
        """Get dashboard statistics using efficient aggregation"""
        # Use single query with conditional aggregation
        query = select(
            func.count(Ticket.id).label('total'),
            func.count(Ticket.id).filter(Ticket.status == TicketStatus.OPEN).label('open'),
            func.count(Ticket.id).filter(Ticket.status == TicketStatus.IN_PROGRESS).label('in_progress'),
            func.count(Ticket.id).filter(Ticket.status == TicketStatus.RESOLVED).label('resolved'),
            func.count(Ticket.id).filter(Ticket.priority == TicketPriority.CRITICAL).label('critical'),
            func.count(Ticket.id).filter(
                and_(
                    Ticket.due_at < func.now(),
                    Ticket.status.in_([TicketStatus.OPEN, TicketStatus.IN_PROGRESS])
                )
            ).label('overdue')
        )
        
        result = await self.session.execute(query)
        row = result.first()
        
        return {
            'total': row.total,
            'open': row.open,
            'in_progress': row.in_progress,
            'resolved': row.resolved,
            'critical': row.critical,
            'overdue': row.overdue
        }
    
    # Comment operations
    async def add_comment(self, comment_data: Dict[str, Any]) -> TicketComment:
        """Add comment to ticket"""
        comment = TicketComment(**comment_data)
        self.session.add(comment)
        await self.session.flush()
        await self.session.refresh(comment)
        return comment
    
    async def get_ticket_comments(self, ticket_id: int) -> List[TicketComment]:
        """Get comments for ticket ordered by creation time"""
        query = (
            select(TicketComment)
            .where(TicketComment.ticket_id == ticket_id)
            .order_by(TicketComment.created_at)
        )
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    # Status history
    async def add_status_history(self, history_data: Dict[str, Any]) -> TicketStatusHistory:
        """Record status change"""
        history = TicketStatusHistory(**history_data)
        self.session.add(history)
        await self.session.flush()
        return history
    
    async def list_tickets_cursor(
        self,
        filters: 'TicketCursorFilters',
        sort: TicketSort,
        limit: int
    ) -> Tuple[List[Ticket], Optional[str], Optional[str]]:
        """
        Cursor-based pagination for better performance at scale.
        Returns (tickets, next_cursor, prev_cursor)
        """
        base_query = select(Ticket)
        
        # Apply filters
        where_conditions = self._build_filter_conditions(filters)
        if where_conditions:
            base_query = base_query.where(and_(*where_conditions))
        
        # Handle cursor
        if filters.cursor:
            cursor_data = self._decode_cursor(filters.cursor)
            cursor_timestamp = datetime.fromisoformat(cursor_data['timestamp'])
            cursor_id = cursor_data['id']
            
            if filters.cursor_direction == "next":
                if sort.direction == "desc":
                    base_query = base_query.where(
                        or_(
                            getattr(Ticket, sort.field) < cursor_timestamp,
                            and_(
                                getattr(Ticket, sort.field) == cursor_timestamp,
                                Ticket.id < cursor_id
                            )
                        )
                    )
                else:
                    base_query = base_query.where(
                        or_(
                            getattr(Ticket, sort.field) > cursor_timestamp,
                            and_(
                                getattr(Ticket, sort.field) == cursor_timestamp,
                                Ticket.id > cursor_id
                            )
                        )
                    )
        
        # Apply sorting
        sort_column = getattr(Ticket, sort.field)
        if sort.direction == "desc":
            base_query = base_query.order_by(desc(sort_column), desc(Ticket.id))
        else:
            base_query = base_query.order_by(asc(sort_column), asc(Ticket.id))
        
        # Fetch limit + 1 to check if there are more records
        base_query = base_query.limit(limit + 1)
        
        result = await self.session.execute(base_query)
        tickets = list(result.scalars().all())
        
        has_next = len(tickets) > limit
        if has_next:
            tickets = tickets[:limit]
        
        # Generate cursors
        next_cursor = None
        prev_cursor = None
        
        if tickets:
            if has_next:
                last_ticket = tickets[-1]
                next_cursor = self._encode_cursor(
                    getattr(last_ticket, sort.field),
                    last_ticket.id
                )
            
            if filters.cursor:  # Has previous if we used a cursor
                first_ticket = tickets[0]
                prev_cursor = self._encode_cursor(
                    getattr(first_ticket, sort.field),
                    first_ticket.id
                )
        
        return tickets, next_cursor, prev_cursor
    
    def _build_filter_conditions(self, filters) -> List:
        """Build filter conditions for reuse"""
        where_conditions = []
        
        if hasattr(filters, 'status') and filters.status:
            where_conditions.append(Ticket.status.in_(filters.status))
        
        if hasattr(filters, 'priority') and filters.priority:
            where_conditions.append(Ticket.priority.in_(filters.priority))
        
        if hasattr(filters, 'category_id') and filters.category_id:
            where_conditions.append(Ticket.category_id.in_(filters.category_id))
        
        if hasattr(filters, 'assigned_to') and filters.assigned_to is not None:
            where_conditions.append(Ticket.assigned_to == filters.assigned_to)
        
        if hasattr(filters, 'created_by') and filters.created_by is not None:
            where_conditions.append(Ticket.created_by == filters.created_by)
        
        if hasattr(filters, 'created_after') and filters.created_after:
            where_conditions.append(Ticket.created_at >= filters.created_after)
        
        if hasattr(filters, 'created_before') and filters.created_before:
            where_conditions.append(Ticket.created_at <= filters.created_before)
        
        if hasattr(filters, 'due_before') and filters.due_before:
            where_conditions.append(
                and_(Ticket.due_at.is_not(None), Ticket.due_at <= filters.due_before)
            )
        
        return where_conditions
    
    def _encode_cursor(self, timestamp: datetime, ticket_id: int) -> str:
        """Encode cursor for pagination"""
        cursor_data = {
            'timestamp': timestamp.isoformat(),
            'id': ticket_id
        }
        return base64.b64encode(json.dumps(cursor_data).encode()).decode()
    
    def _decode_cursor(self, cursor: str) -> Dict[str, Any]:
        """Decode cursor for pagination"""
        try:
            return json.loads(base64.b64decode(cursor.encode()).decode())
        except Exception:
            raise ValueError("Invalid cursor format")
    
    # Category operations
    async def get_categories(self, department: Optional[str] = None) -> List[TicketCategory]:
        """Get active categories, optionally filtered by department"""
        query = select(TicketCategory).where(TicketCategory.is_active == True)
        
        if department:
            query = query.where(TicketCategory.department == department)
        
        query = query.order_by(TicketCategory.name)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def create_category(self, category_data: Dict[str, Any]) -> TicketCategory:
        """Create new ticket category"""
        category = TicketCategory(**category_data)
        self.session.add(category)
        await self.session.flush()
        await self.session.refresh(category)
        return category