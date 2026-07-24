"""Complaint database model aligned with pharmaceutical QMS standards."""

import enum
from datetime import datetime, date

from sqlalchemy import (
    String, Text, Date, DateTime, Float, Enum, JSON, Index,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ComplaintStatus(str, enum.Enum):
    PENDING_TRIAGE = "pending_triage"
    UNDER_INVESTIGATION = "under_investigation"
    CAPA_IN_PROGRESS = "capa_in_progress"
    CLOSED = "closed"


class SeverityLevel(str, enum.Enum):
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"
    LOW = "low"


class PriorityLevel(str, enum.Enum):
    URGENT = "urgent"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Complaint(Base):
    __tablename__ = "complaints"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    complaint_number: Mapped[str] = mapped_column(String(50), unique=True, index=True)

    # Section 1: Origin & Customer Details
    complaint_source: Mapped[str | None] = mapped_column(String(255))
    customer_name: Mapped[str | None] = mapped_column(String(255))

    # Section 2: Product & Batch Identification
    product_name: Mapped[str | None] = mapped_column(String(255))
    product_strength: Mapped[str | None] = mapped_column(String(100))
    batch_lot_number: Mapped[str | None] = mapped_column(String(100))
    manufacturing_date: Mapped[date | None] = mapped_column(Date)
    expiry_date: Mapped[date | None] = mapped_column(Date)
    quantity_affected: Mapped[float | None] = mapped_column(Float)
    quantity_unit: Mapped[str] = mapped_column(String(20), default="kg")

    # Section 3: Complaint Details
    complaint_type: Mapped[str | None] = mapped_column(String(100))
    complaint_date: Mapped[date | None] = mapped_column(Date)
    description: Mapped[str | None] = mapped_column(Text)

    # Section 4: Initial Assessment & Priority
    initial_severity: Mapped[SeverityLevel | None] = mapped_column(
        Enum(SeverityLevel, name="severity_level")
    )
    priority: Mapped[PriorityLevel | None] = mapped_column(
        Enum(PriorityLevel, name="priority_level")
    )

    # Status & AI Analysis
    status: Mapped[ComplaintStatus] = mapped_column(
        Enum(ComplaintStatus, name="complaint_status"),
        default=ComplaintStatus.PENDING_TRIAGE,
    )
    ai_risk_classification: Mapped[str | None] = mapped_column(Text)
    ai_root_cause: Mapped[str | None] = mapped_column(Text)
    ai_capa_recommendation: Mapped[str | None] = mapped_column(Text)
    ai_summary: Mapped[str | None] = mapped_column(Text)
    ai_completeness_score: Mapped[float | None] = mapped_column(Float)
    ai_completeness_gaps: Mapped[dict | None] = mapped_column(JSON)
    source_document: Mapped[str | None] = mapped_column(String(500))

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    __table_args__ = (
        Index("ix_complaints_batch_product", "batch_lot_number", "product_name"),
        Index("ix_complaints_customer", "customer_name"),
    )
