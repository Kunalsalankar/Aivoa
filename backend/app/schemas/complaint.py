"""Pydantic schemas for API request/response validation."""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class ComplaintBase(BaseModel):
    complaint_source: Optional[str] = None
    customer_name: Optional[str] = None
    product_name: Optional[str] = None
    product_strength: Optional[str] = None
    batch_lot_number: Optional[str] = None
    manufacturing_date: Optional[date] = None
    expiry_date: Optional[date] = None
    quantity_affected: Optional[float] = None
    quantity_unit: str = "kg"
    complaint_type: Optional[str] = None
    complaint_date: Optional[date] = None
    description: Optional[str] = None
    initial_severity: Optional[str] = None
    priority: Optional[str] = None


class ComplaintCreate(ComplaintBase):
    ai_risk_classification: Optional[str] = None
    ai_root_cause: Optional[str] = None
    ai_capa_recommendation: Optional[str] = None
    ai_summary: Optional[str] = None
    ai_completeness_score: Optional[float] = None
    ai_completeness_gaps: Optional[list[str] | dict] = None
    source_document: Optional[str] = None


class ComplaintUpdate(ComplaintBase):
    status: Optional[str] = None


class ComplaintResponse(ComplaintBase):
    id: int
    complaint_number: str
    status: str
    ai_risk_classification: Optional[str] = None
    ai_root_cause: Optional[str] = None
    ai_capa_recommendation: Optional[str] = None
    ai_summary: Optional[str] = None
    ai_completeness_score: Optional[float] = None
    ai_completeness_gaps: Optional[dict | list] = None
    source_document: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

    @classmethod
    def from_db(cls, complaint) -> "ComplaintResponse":
        return cls(
            id=complaint.id,
            complaint_number=complaint.complaint_number,
            complaint_source=complaint.complaint_source,
            customer_name=complaint.customer_name,
            product_name=complaint.product_name,
            product_strength=complaint.product_strength,
            batch_lot_number=complaint.batch_lot_number,
            manufacturing_date=complaint.manufacturing_date,
            expiry_date=complaint.expiry_date,
            quantity_affected=complaint.quantity_affected,
            quantity_unit=complaint.quantity_unit,
            complaint_type=complaint.complaint_type,
            complaint_date=complaint.complaint_date,
            description=complaint.description,
            initial_severity=complaint.initial_severity.value if complaint.initial_severity else None,
            priority=complaint.priority.value if complaint.priority else None,
            status=complaint.status.value,
            ai_risk_classification=complaint.ai_risk_classification,
            ai_root_cause=complaint.ai_root_cause,
            ai_capa_recommendation=complaint.ai_capa_recommendation,
            ai_summary=complaint.ai_summary,
            ai_completeness_score=complaint.ai_completeness_score,
            ai_completeness_gaps=complaint.ai_completeness_gaps,
            source_document=complaint.source_document,
            created_at=complaint.created_at,
            updated_at=complaint.updated_at,
        )


class ExtractionResult(BaseModel):
    complaint_source: Optional[str] = None
    customer_name: Optional[str] = None
    product_name: Optional[str] = None
    product_strength: Optional[str] = None
    batch_lot_number: Optional[str] = None
    manufacturing_date: Optional[str] = None
    expiry_date: Optional[str] = None
    quantity_affected: Optional[float] = None
    quantity_unit: str = "kg"
    complaint_type: Optional[str] = None
    complaint_date: Optional[str] = None
    description: Optional[str] = None
    initial_severity: Optional[str] = None
    priority: Optional[str] = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class AIAnalysisResult(BaseModel):
    risk_classification: Optional[str] = None
    root_cause_recommendation: Optional[str] = None
    capa_recommendation: Optional[str] = None
    summary: Optional[str] = None
    completeness_score: Optional[float] = None
    completeness_gaps: Optional[list[str]] = None
    duplicate_matches: Optional[list[dict]] = None


class ExtractionResponse(BaseModel):
    success: bool
    extracted_data: ExtractionResult
    ai_analysis: AIAnalysisResult
    message: str


class ChatRequest(BaseModel):
    message: str
    complaint_id: Optional[int] = None
    complaint_context: Optional[dict] = None


class ChatResponse(BaseModel):
    reply: str
    message_id: Optional[int] = None


class TextExtractionRequest(BaseModel):
    text: str


class DuplicateCheckRequest(BaseModel):
    product_name: Optional[str] = None
    batch_lot_number: Optional[str] = None
    customer_name: Optional[str] = None
    description: Optional[str] = None


class DuplicateMatch(BaseModel):
    complaint_id: int
    complaint_number: str
    similarity_score: float
    matching_fields: list[str]
    summary: str


class DuplicateCheckResponse(BaseModel):
    has_duplicates: bool
    matches: list[DuplicateMatch]
