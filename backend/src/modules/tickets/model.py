from sqlalchemy import (
    Integer, String, Text, DateTime, Enum, ForeignKey,
    Boolean, Index, CheckConstraint, desc
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from src.db.base import Base
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional, List


# ---------------- ENUMS ----------------

class TicketStatus(PyEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"
    REOPENED = "reopened"


class TicketPriority(PyEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# ---------------- CATEGORY ----------------

class TicketCategory(Base):
    __tablename__ = "ticket_categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    description: Mapped[Optional[str]] = mapped_column(Text)
    department: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    tickets: Mapped[List["Ticket"]] = relationship("Ticket", back_populates="category")

    __table_args__ = (
        Index("ix_ticket_categories_dept_active", "department", "is_active"),
    )


# ---------------- TICKET ----------------

class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)

    status: Mapped[TicketStatus] = mapped_column(
        Enum(TicketStatus, name="ticketstatus"),
        nullable=False,
        default=TicketStatus.OPEN,
        index=True,
    )

    priority: Mapped[TicketPriority] = mapped_column(
        Enum(TicketPriority, name="ticketpriority"),
        nullable=False,
        default=TicketPriority.MEDIUM,
        index=True,
    )

    category_id: Mapped[int] = mapped_column(
        ForeignKey("ticket_categories.id"),
        nullable=False,
        index=True,
    )

    created_by: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    assigned_to: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id"),
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    closed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    due_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        index=True,
    )

    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    category: Mapped[TicketCategory] = relationship("TicketCategory", back_populates="tickets")
    comments: Mapped[List["TicketComment"]] = relationship(
        "TicketComment",
        back_populates="ticket",
        cascade="all, delete-orphan",
        order_by="TicketComment.created_at",
    )

    attachments: Mapped[List["TicketAttachment"]] = relationship(
        "TicketAttachment",
        back_populates="ticket",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        # Cursor pagination
        Index("ix_tickets_status_created_id_desc",
              "status", desc("created_at"), desc("id")),

        # Assigned tickets dashboard
        Index("ix_tickets_assigned_status_priority_created",
              "assigned_to", "status", desc("priority"), desc("created_at")),

        # Created-by views
        Index("ix_tickets_created_by_status_created",
              "created_by", "status", desc("created_at")),

        # Category filtering
        Index("ix_tickets_category_status_created",
              "category_id", "status", desc("created_at")),

        # SLA
        Index("ix_tickets_due_status", "due_at", "status"),

        # Temporal integrity (VALID)
        CheckConstraint(
            "created_at <= COALESCE(resolved_at, NOW())",
            name="ck_ticket_resolved_after_created",
        ),
        CheckConstraint(
            "resolved_at <= COALESCE(closed_at, NOW())",
            name="ck_ticket_closed_after_resolved",
        ),
    )


# ---------------- COMMENTS ----------------

class TicketComment(Base):
    __tablename__ = "ticket_comments"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(
        ForeignKey("tickets.id"),
        nullable=False,
        index=True,
    )
    author_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    is_internal: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    ticket: Mapped[Ticket] = relationship("Ticket", back_populates="comments")

    __table_args__ = (
        Index("ix_ticket_comments_ticket_created", "ticket_id", "created_at"),
    )


# ---------------- ATTACHMENTS ----------------

class TicketAttachment(Base):
    __tablename__ = "ticket_attachments"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(
        ForeignKey("tickets.id"),
        nullable=False,
        index=True,
    )
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    uploaded_by: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
    )
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    ticket: Mapped[Ticket] = relationship("Ticket", back_populates="attachments")

    __table_args__ = (
        Index("ix_ticket_attachments_ticket_uploaded", "ticket_id", "uploaded_at"),
        CheckConstraint("file_size > 0", name="ck_attachment_size_positive"),
    )


# ---------------- STATUS HISTORY ----------------

class TicketStatusHistory(Base):
    __tablename__ = "ticket_status_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(
        ForeignKey("tickets.id"),
        nullable=False,
        index=True,
    )
    from_status: Mapped[Optional[TicketStatus]] = mapped_column(Enum(TicketStatus))
    to_status: Mapped[TicketStatus] = mapped_column(
        Enum(TicketStatus),
        nullable=False,
    )
    changed_by: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
    )
    reason: Mapped[Optional[str]] = mapped_column(Text)
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        Index("ix_ticket_status_history_ticket_changed", "ticket_id", "changed_at"),
    )
