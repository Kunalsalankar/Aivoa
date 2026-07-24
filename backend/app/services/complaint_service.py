"""Complaint business logic and database operations."""

import uuid
from datetime import datetime, date
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.complaint import Complaint, ComplaintStatus, SeverityLevel, PriorityLevel
from app.schemas.complaint import ComplaintCreate, ComplaintUpdate


def generate_complaint_number() -> str:
    timestamp = datetime.utcnow().strftime("%Y%m%d")
    short_id = uuid.uuid4().hex[:6].upper()
    return f"CC-{timestamp}-{short_id}"


def _parse_severity(value: str | None) -> SeverityLevel | None:
    if not value:
        return None
    mapping = {
        "critical": SeverityLevel.CRITICAL,
        "major": SeverityLevel.MAJOR,
        "minor": SeverityLevel.MINOR,
        "low": SeverityLevel.LOW,
    }
    return mapping.get(value.lower().strip())


def _parse_priority(value: str | None) -> PriorityLevel | None:
    if not value:
        return None
    mapping = {
        "urgent": PriorityLevel.URGENT,
        "high": PriorityLevel.HIGH,
        "medium": PriorityLevel.MEDIUM,
        "low": PriorityLevel.LOW,
    }
    return mapping.get(value.lower().strip())


def _parse_date(value: str | None) -> date | None:
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(value.strip(), fmt).date()
        except ValueError:
            continue
    return None


class ComplaintService:
    @staticmethod
    def create(db: Session, data: ComplaintCreate, source_document: str | None = None) -> Complaint:
        complaint = Complaint(
            complaint_number=generate_complaint_number(),
            complaint_source=data.complaint_source,
            customer_name=data.customer_name,
            product_name=data.product_name,
            product_strength=data.product_strength,
            batch_lot_number=data.batch_lot_number,
            manufacturing_date=data.manufacturing_date,
            expiry_date=data.expiry_date,
            quantity_affected=data.quantity_affected,
            quantity_unit=data.quantity_unit or "kg",
            complaint_type=data.complaint_type,
            complaint_date=data.complaint_date,
            description=data.description,
            initial_severity=_parse_severity(data.initial_severity),
            priority=_parse_priority(data.priority),
            source_document=source_document or data.source_document,
            ai_risk_classification=data.ai_risk_classification,
            ai_root_cause=data.ai_root_cause,
            ai_capa_recommendation=data.ai_capa_recommendation,
            ai_summary=data.ai_summary,
            ai_completeness_score=data.ai_completeness_score,
            ai_completeness_gaps=data.ai_completeness_gaps,
            status=ComplaintStatus.PENDING_TRIAGE,
        )
        db.add(complaint)
        db.commit()
        db.refresh(complaint)
        return complaint

    @staticmethod
    def update(db: Session, complaint_id: int, data: ComplaintUpdate) -> Complaint | None:
        complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        if not complaint:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if field == "initial_severity" and value:
                setattr(complaint, field, _parse_severity(value))
            elif field == "priority" and value:
                setattr(complaint, field, _parse_priority(value))
            elif field == "status" and value:
                setattr(complaint, field, ComplaintStatus(value))
            else:
                setattr(complaint, field, value)

        db.commit()
        db.refresh(complaint)
        return complaint

    @staticmethod
    def get_by_id(db: Session, complaint_id: int) -> Complaint | None:
        return db.query(Complaint).filter(Complaint.id == complaint_id).first()

    @staticmethod
    def list_all(db: Session, skip: int = 0, limit: int = 50) -> list[Complaint]:
        return (
            db.query(Complaint)
            .order_by(Complaint.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def find_potential_duplicates(
        db: Session,
        product_name: str | None,
        batch_lot_number: str | None,
        customer_name: str | None,
        exclude_id: int | None = None,
    ) -> list[Complaint]:
        query = db.query(Complaint)
        if exclude_id:
            query = query.filter(Complaint.id != exclude_id)

        conditions = []
        if batch_lot_number:
            conditions.append(Complaint.batch_lot_number == batch_lot_number)
        if product_name and customer_name:
            conditions.append(
                (Complaint.product_name == product_name)
                & (Complaint.customer_name == customer_name)
            )

        if not conditions:
            return []

        return query.filter(or_(*conditions)).limit(10).all()

    @staticmethod
    def apply_ai_analysis(
        db: Session,
        complaint_id: int,
        analysis: dict,
    ) -> Complaint | None:
        complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        if not complaint:
            return None

        complaint.ai_risk_classification = analysis.get("risk_classification")
        complaint.ai_root_cause = analysis.get("root_cause_recommendation")
        complaint.ai_capa_recommendation = analysis.get("capa_recommendation")
        complaint.ai_summary = analysis.get("summary")
        complaint.ai_completeness_score = analysis.get("completeness_score")
        complaint.ai_completeness_gaps = analysis.get("completeness_gaps")

        db.commit()
        db.refresh(complaint)
        return complaint

    @staticmethod
    def create_from_extraction(
        db: Session,
        extracted: dict,
        ai_analysis: dict,
        source_document: str | None = None,
    ) -> Complaint:
        data = ComplaintCreate(
            complaint_source=extracted.get("complaint_source"),
            customer_name=extracted.get("customer_name"),
            product_name=extracted.get("product_name"),
            product_strength=extracted.get("product_strength"),
            batch_lot_number=extracted.get("batch_lot_number"),
            manufacturing_date=_parse_date(extracted.get("manufacturing_date")),
            expiry_date=_parse_date(extracted.get("expiry_date")),
            quantity_affected=extracted.get("quantity_affected"),
            quantity_unit=extracted.get("quantity_unit", "kg"),
            complaint_type=extracted.get("complaint_type"),
            complaint_date=_parse_date(extracted.get("complaint_date")),
            description=extracted.get("description"),
            initial_severity=extracted.get("initial_severity"),
            priority=extracted.get("priority"),
        )
        complaint = ComplaintService.create(db, data, source_document)
        ComplaintService.apply_ai_analysis(db, complaint.id, ai_analysis)
        db.refresh(complaint)
        return complaint
