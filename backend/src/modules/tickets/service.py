from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi import HTTPException, status
from typing import Optional, List, Dict, Any, Tuple
from datetime import datetime, timedelta
import logging
from psycopg2.errors import UniqueViolation, ForeignKeyViolation, CheckViolation

from src.modules.tickets.repository import TicketRepository
from src.modules.tickets.model import TicketStatus, TicketPriority
from src.modules.tickets.schema import (
    TicketCreate, TicketUpdate, TicketFilters, TicketSort,
    TicketCommentCreate, TicketStatusChange, TicketReopen,
    TicketAssign, PaginationMeta, TicketCursorFilters, CursorPaginationMeta
)

logger = logging.getLogger(__name__)

class TicketService:
    """Business logic layer with transaction management and rule enforcement"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = TicketRepository(session)
    
    async def create_ticket(self, ticket_data: TicketCreate, created_by: int) -> Dict[str, Any]:
        """
        Create ticket with business rules:
        - Validate category exists and is active
        - Set SLA due date based on priority
        - Create initial status history
        """
        try:
            # Validate category exists and is active
            categories = await self.repository.get_categories()
            category_ids = {cat.id for cat in categories}
            
            if ticket_data.category_id not in category_ids:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid or inactive category"
                )
            
            # Calculate SLA due date based on priority
            due_at = self._calculate_sla_due_date(ticket_data.priority)
            
            # Prepare ticket data
            create_data = {
                **ticket_data.model_dump(),
                "created_by": created_by,
                "due_at": due_at,
                "status": TicketStatus.OPEN
            }
            
            # Create ticket
            ticket = await self.repository.create_ticket(create_data)
            
            # Create initial status history
            await self.repository.add_status_history({
                "ticket_id": ticket.id,
                "from_status": None,
                "to_status": TicketStatus.OPEN,
                "changed_by": created_by,
                "reason": "Ticket created",
                "changed_at": ticket.created_at
            })
            
            await self.session.commit()
            
            logger.info(f"Ticket {ticket.id} created by user {created_by}")
            return {"ticket": ticket}
            
        except IntegrityError as e:
            await self.session.rollback()
            error_msg = self._handle_integrity_error(e)
            logger.error(f"Integrity error creating ticket: {e}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_msg
            )
        except SQLAlchemyError as e:
            await self.session.rollback()
            logger.error(f"Database error creating ticket: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error occurred"
            )
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error creating ticket: {e}")
            raise
    
    async def update_ticket(
        self, 
        ticket_id: int, 
        update_data: TicketUpdate, 
        updated_by: int,
        expected_version: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Update ticket with optimistic locking and business rules
        """
        try:
            # Get current ticket
            current_ticket = await self.repository.get_ticket_by_id(ticket_id)
            if not current_ticket:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Ticket not found"
                )
            
            # Prepare update data
            update_dict = {}
            status_changed = False
            old_status = current_ticket.status
            
            # Handle field updates
            if update_data.title is not None:
                update_dict["title"] = update_data.title
            
            if update_data.description is not None:
                update_dict["description"] = update_data.description
            
            if update_data.priority is not None:
                update_dict["priority"] = update_data.priority
                # Recalculate SLA if priority changed
                if update_data.priority != current_ticket.priority:
                    update_dict["due_at"] = self._calculate_sla_due_date(update_data.priority)
            
            if update_data.assigned_to is not None:
                update_dict["assigned_to"] = update_data.assigned_to
            
            # Handle status change with business rules
            if update_data.status is not None:
                new_status = update_data.status
                if self._is_valid_status_transition(old_status, new_status):
                    update_dict["status"] = new_status
                    status_changed = True
                    
                    # Set timestamps based on status
                    if new_status == TicketStatus.RESOLVED:
                        update_dict["resolved_at"] = datetime.utcnow()
                    elif new_status == TicketStatus.CLOSED:
                        update_dict["closed_at"] = datetime.utcnow()
                        if not current_ticket.resolved_at:
                            update_dict["resolved_at"] = datetime.utcnow()
                else:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Invalid status transition from {old_status.value} to {new_status.value}"
                    )
            
            if not update_dict:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="No valid fields to update"
                )
            
            # Update ticket with optimistic locking
            updated_ticket = await self.repository.update_ticket(
                ticket_id, 
                update_dict, 
                expected_version
            )
            
            if not updated_ticket:
                # Check if ticket exists to differentiate between not found and version conflict
                existing_ticket = await self.repository.get_ticket_by_id(ticket_id)
                if not existing_ticket:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Ticket not found"
                    )
                else:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail={
                            "message": "Ticket was modified by another user",
                            "current_version": existing_ticket.version,
                            "expected_version": expected_version,
                            "last_modified": existing_ticket.updated_at.isoformat()
                        }
                    )
            
            # Record status change if applicable
            if status_changed:
                await self.repository.add_status_history({
                    "ticket_id": ticket_id,
                    "from_status": old_status,
                    "to_status": update_data.status,
                    "changed_by": updated_by,
                    "reason": "Status updated",
                    "changed_at": datetime.utcnow()
                })
            
            logger.info(f"Ticket {ticket_id} updated by user {updated_by}")
            return {"ticket": updated_ticket}
            
        except HTTPException:
            await self.session.rollback()
            raise
        except IntegrityError as e:
            await self.session.rollback()
            error_msg = self._handle_integrity_error(e)
            logger.error(f"Integrity error updating ticket {ticket_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_msg
            )
        except SQLAlchemyError as e:
            await self.session.rollback()
            logger.error(f"Database error updating ticket {ticket_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error occurred"
            )
    
    async def assign_ticket(
        self, 
        ticket_id: int, 
        assign_data: TicketAssign, 
        assigned_by: int
    ) -> Dict[str, Any]:
        """Assign ticket to user with validation"""
        try:
            # Get current ticket
            ticket = await self.repository.get_ticket_by_id(ticket_id)
            if not ticket:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Ticket not found"
                )
            
            # Business rule: Can't assign closed tickets
            if ticket.status == TicketStatus.CLOSED:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot assign closed tickets"
                )
            
            # Update assignment
            update_data = {
                "assigned_to": assign_data.assigned_to,
                "status": TicketStatus.IN_PROGRESS if ticket.status == TicketStatus.OPEN else ticket.status
            }
            
            updated_ticket = await self.repository.update_ticket(ticket_id, update_data)
            
            # Record status change if moved to IN_PROGRESS
            if ticket.status == TicketStatus.OPEN:
                await self.repository.add_status_history({
                    "ticket_id": ticket_id,
                    "from_status": TicketStatus.OPEN,
                    "to_status": TicketStatus.IN_PROGRESS,
                    "changed_by": assigned_by,
                    "reason": f"Assigned to user {assign_data.assigned_to}. {assign_data.reason or ''}",
                    "changed_at": datetime.utcnow()
                })
            
            await self.session.commit()
            
            logger.info(f"Ticket {ticket_id} assigned to user {assign_data.assigned_to} by {assigned_by}")
            return {"ticket": updated_ticket}
            
        except HTTPException:
            await self.session.rollback()
            raise
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error assigning ticket {ticket_id}: {e}")
            raise
    
    async def close_ticket(self, ticket_id: int, closed_by: int, reason: str = None) -> Dict[str, Any]:
        """Close ticket with business rules"""
        try:
            ticket = await self.repository.get_ticket_by_id(ticket_id)
            if not ticket:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Ticket not found"
                )
            
            # Business rule: Only resolved tickets can be closed
            if ticket.status != TicketStatus.RESOLVED:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Only resolved tickets can be closed"
                )
            
            # Close ticket
            update_data = {
                "status": TicketStatus.CLOSED,
                "closed_at": datetime.utcnow()
            }
            
            updated_ticket = await self.repository.update_ticket(ticket_id, update_data)
            
            # Record status change
            await self.repository.add_status_history({
                "ticket_id": ticket_id,
                "from_status": TicketStatus.RESOLVED,
                "to_status": TicketStatus.CLOSED,
                "changed_by": closed_by,
                "reason": reason or "Ticket closed",
                "changed_at": datetime.utcnow()
            })
            
            await self.session.commit()
            
            logger.info(f"Ticket {ticket_id} closed by user {closed_by}")
            return {"ticket": updated_ticket}
            
        except HTTPException:
            await self.session.rollback()
            raise
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error closing ticket {ticket_id}: {e}")
            raise
    
    async def reopen_ticket(
        self, 
        ticket_id: int, 
        reopen_data: TicketReopen, 
        reopened_by: int
    ) -> Dict[str, Any]:
        """Reopen closed ticket with mandatory reason"""
        try:
            ticket = await self.repository.get_ticket_by_id(ticket_id)
            if not ticket:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Ticket not found"
                )
            
            # Business rule: Only closed tickets can be reopened
            if ticket.status != TicketStatus.CLOSED:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Only closed tickets can be reopened"
                )
            
            # Reopen ticket
            update_data = {
                "status": TicketStatus.REOPENED,
                "closed_at": None,  # Clear closed timestamp
                "due_at": self._calculate_sla_due_date(ticket.priority)  # Reset SLA
            }
            
            updated_ticket = await self.repository.update_ticket(ticket_id, update_data)
            
            # Record status change with reason
            await self.repository.add_status_history({
                "ticket_id": ticket_id,
                "from_status": TicketStatus.CLOSED,
                "to_status": TicketStatus.REOPENED,
                "changed_by": reopened_by,
                "reason": reopen_data.reason,
                "changed_at": datetime.utcnow()
            })
            
            await self.session.commit()
            
            logger.info(f"Ticket {ticket_id} reopened by user {reopened_by}")
            return {"ticket": updated_ticket}
            
        except HTTPException:
            await self.session.rollback()
            raise
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error reopening ticket {ticket_id}: {e}")
            raise
    
    async def add_comment(
        self, 
        ticket_id: int, 
        comment_data: TicketCommentCreate, 
        author_id: int
    ) -> Dict[str, Any]:
        """Add comment to ticket"""
        try:
            # Verify ticket exists
            ticket = await self.repository.get_ticket_by_id(ticket_id)
            if not ticket:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Ticket not found"
                )
            
            # Create comment
            comment = await self.repository.add_comment({
                "ticket_id": ticket_id,
                "author_id": author_id,
                "content": comment_data.content,
                "is_internal": comment_data.is_internal
            })
            
            await self.session.commit()
            
            logger.info(f"Comment added to ticket {ticket_id} by user {author_id}")
            return {"comment": comment}
            
        except HTTPException:
            await self.session.rollback()
            raise
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error adding comment to ticket {ticket_id}: {e}")
            raise
    
    async def list_tickets(
        self,
        filters: TicketFilters,
        sort: TicketSort,
        page: int,
        size: int
    ) -> Dict[str, Any]:
        """List tickets with pagination and filtering"""
        try:
            offset = (page - 1) * size
            tickets, total = await self.repository.list_tickets(filters, sort, offset, size)
            
            # Calculate pagination metadata
            pages = math.ceil(total / size) if total > 0 else 1
            meta = PaginationMeta(
                page=page,
                size=size,
                total=total,
                pages=pages,
                has_next=page < pages,
                has_prev=page > 1
            )
            
            return {
                "items": tickets,
                "meta": meta
            }
            
        except Exception as e:
            logger.error(f"Error listing tickets: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error retrieving tickets"
            )
    
    async def get_ticket_detail(self, ticket_id: int) -> Dict[str, Any]:
        """Get ticket with all related data"""
        ticket = await self.repository.get_ticket_by_id(ticket_id, include_relations=True)
        if not ticket:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket not found"
            )
        
        return {"ticket": ticket}
    
    async def list_tickets_cursor(
        self,
        filters: TicketCursorFilters,
        sort: TicketSort,
        size: int
    ) -> Dict[str, Any]:
        """List tickets with cursor pagination"""
        try:
            tickets, next_cursor, prev_cursor = await self.repository.list_tickets_cursor(
                filters, sort, size
            )
            
            meta = CursorPaginationMeta(
                size=size,
                has_next=next_cursor is not None,
                next_cursor=next_cursor,
                prev_cursor=prev_cursor
            )
            
            return {
                "items": tickets,
                "meta": meta
            }
            
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            logger.error(f"Error listing tickets with cursor: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error retrieving tickets"
            )
    
    async def get_dashboard_stats(self) -> Dict[str, Any]:
        """Get dashboard statistics"""
        try:
            stats = await self.repository.get_ticket_stats()
            return {"stats": stats}
        except Exception as e:
            logger.error(f"Error getting dashboard stats: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error retrieving statistics"
            )
    
    def _calculate_sla_due_date(self, priority: TicketPriority) -> datetime:
        """Calculate SLA due date based on priority"""
        now = datetime.utcnow()
        
        # SLA hours by priority
        sla_hours = {
            TicketPriority.CRITICAL: 4,
            TicketPriority.HIGH: 24,
            TicketPriority.MEDIUM: 72,
            TicketPriority.LOW: 168  # 1 week
        }
        
        hours = sla_hours.get(priority, 72)
        return now + timedelta(hours=hours)
    
    def _is_valid_status_transition(self, from_status: TicketStatus, to_status: TicketStatus) -> bool:
        """Validate status transitions according to business rules"""
        valid_transitions = {
            TicketStatus.OPEN: [TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED],
            TicketStatus.IN_PROGRESS: [TicketStatus.OPEN, TicketStatus.RESOLVED],
            TicketStatus.RESOLVED: [TicketStatus.CLOSED, TicketStatus.IN_PROGRESS],
            TicketStatus.CLOSED: [],  # Closed tickets can only be reopened via special endpoint
            TicketStatus.REOPENED: [TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED]
        }
        
        return to_status in valid_transitions.get(from_status, [])
    
    def _handle_integrity_error(self, error: IntegrityError) -> str:
        """Convert database integrity errors to user-friendly messages"""
        error_str = str(error.orig)
        
        if "fk_tickets_category_id" in error_str:
            return "Invalid ticket category selected"
        elif "fk_tickets_created_by" in error_str or "fk_tickets_assigned_to" in error_str:
            return "Invalid user reference"
        elif "ck_tickets_priority_valid" in error_str:
            return "Invalid priority value"
        elif "ck_tickets_status_valid" in error_str:
            return "Invalid status value"
        elif "ck_tickets_resolved_after_created" in error_str:
            return "Resolved date cannot be before created date"
        elif "ck_tickets_closed_after_resolved" in error_str:
            return "Closed date cannot be before resolved date"
        else:
            return "Data integrity violation"