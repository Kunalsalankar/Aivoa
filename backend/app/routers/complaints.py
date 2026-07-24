"""Complaint management API routes."""

import logging
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.complaint import (
    ComplaintCreate, ComplaintUpdate, ComplaintResponse,
    ExtractionResponse, ExtractionResult, AIAnalysisResult,
    TextExtractionRequest, DuplicateCheckRequest, DuplicateCheckResponse, DuplicateMatch,
    ChatRequest, ChatResponse,
)
from app.services.complaint_service import ComplaintService
from app.services.document_parser import document_parser
from app.agents.extraction_agent import extraction_agent
from app.agents.analysis_agent import run_fast_analysis
from app.agents.chat_agent import chat_agent
from app.config import get_settings
from app.models.chat_message import ChatMessage, MessageRole
import json

router = APIRouter(prefix="/api/complaints", tags=["Complaints"])
logger = logging.getLogger(__name__)
settings = get_settings()


def _complaint_to_dict(complaint) -> dict:
    return {
        "id": complaint.id,
        "complaint_number": complaint.complaint_number,
        "complaint_source": complaint.complaint_source,
        "customer_name": complaint.customer_name,
        "product_name": complaint.product_name,
        "product_strength": complaint.product_strength,
        "batch_lot_number": complaint.batch_lot_number,
        "manufacturing_date": str(complaint.manufacturing_date) if complaint.manufacturing_date else None,
        "expiry_date": str(complaint.expiry_date) if complaint.expiry_date else None,
        "quantity_affected": complaint.quantity_affected,
        "quantity_unit": complaint.quantity_unit,
        "complaint_type": complaint.complaint_type,
        "complaint_date": str(complaint.complaint_date) if complaint.complaint_date else None,
        "description": complaint.description,
        "initial_severity": complaint.initial_severity.value if complaint.initial_severity else None,
        "priority": complaint.priority.value if complaint.priority else None,
        "status": complaint.status.value,
        "ai_risk_classification": complaint.ai_risk_classification,
        "ai_root_cause": complaint.ai_root_cause,
        "ai_capa_recommendation": complaint.ai_capa_recommendation,
        "ai_summary": complaint.ai_summary,
        "ai_completeness_score": complaint.ai_completeness_score,
        "ai_completeness_gaps": complaint.ai_completeness_gaps,
    }


async def _run_extraction_pipeline(text: str, db: Session, source: str | None = None) -> ExtractionResponse:
    """Run LangGraph extraction + analysis pipeline."""
    logger.info("Starting extraction pipeline (source=%s)...", source)
    extraction_result = await extraction_agent.ainvoke({
        "raw_text": text,
        "extracted_fields": {},
        "confidence": 0.0,
        "errors": [],
        "status": "pending",
    })

    logger.info("Extraction agent finished with status=%s", extraction_result.get("status"))

    extracted = extraction_result.get("extracted_fields", {})
    confidence = extraction_result.get("confidence", 0.0)

    existing = ComplaintService.list_all(db, limit=100)
    existing_dicts = [_complaint_to_dict(c) for c in existing]

    analysis_result = await run_fast_analysis(extracted, existing_dicts)

    def _as_string(v):
        if v is None:
            return None
        if isinstance(v, (dict, list)):
            try:
                return json.dumps(v, ensure_ascii=False)
            except Exception:
                return str(v)
        return str(v)

    completeness_gaps = analysis_result.get("completeness_gaps") or []
    if not isinstance(completeness_gaps, list):
        completeness_gaps = [str(completeness_gaps)]

    duplicate_matches = analysis_result.get("duplicate_matches") or []
    if not isinstance(duplicate_matches, list):
        duplicate_matches = [duplicate_matches]

    return ExtractionResponse(
        success=True,
        extracted_data=ExtractionResult(**extracted, confidence=confidence),
        ai_analysis=AIAnalysisResult(
            risk_classification=_as_string(analysis_result.get("risk_classification")),
            root_cause_recommendation=_as_string(analysis_result.get("root_cause_recommendation")),
            capa_recommendation=_as_string(analysis_result.get("capa_recommendation")),
            summary=_as_string(analysis_result.get("summary")),
            completeness_score=analysis_result.get("completeness_score"),
            completeness_gaps=completeness_gaps,
            duplicate_matches=duplicate_matches,
        ),
        message="Document analyzed successfully. Review extracted fields and save the complaint.",
    )


@router.post("/extract/document", response_model=ExtractionResponse)
async def extract_from_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    try:
        content = await file.read()
        document_parser.validate_file(file.filename or "unknown", len(content))
        text = document_parser.parse(content, file.filename or "document.txt")
    except ValueError as e:
        logger.info("Document validation error for %s: %s", file.filename, str(e))
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception("Document parse failed for %s", file.filename)
        raise HTTPException(status_code=400, detail="Invalid or unsupported document uploaded")

    try:
        return await _run_extraction_pipeline(text, db, source=file.filename)
    except RuntimeError as e:
        logger.exception("AI runtime error during document extraction for %s", file.filename)
        raise HTTPException(status_code=502, detail="AI service error: " + str(e))
    except Exception as e:
        logger.exception("Unexpected error during document extraction for %s", file.filename)
        detail = "Failed to extract data from document"
        if settings.app_env != "production":
            detail = f"Failed to extract data from document: {str(e)}"
        raise HTTPException(status_code=500, detail=detail)


@router.post("/extract/text", response_model=ExtractionResponse)
async def extract_from_text(
    request: TextExtractionRequest,
    db: Session = Depends(get_db),
):
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Text content cannot be empty")
    try:
        return await _run_extraction_pipeline(request.text, db)
    except RuntimeError as e:
        logger.exception("AI runtime error during text extraction")
        raise HTTPException(status_code=502, detail="AI service error: " + str(e))
    except Exception as e:
        logger.exception("Unexpected error during text extraction")
        detail = "Failed to extract data from text"
        if settings.app_env != "production":
            detail = f"Failed to extract data from text: {str(e)}"
        raise HTTPException(status_code=500, detail=detail)


@router.post("/", response_model=ComplaintResponse, status_code=201)
async def create_complaint(
    data: ComplaintCreate,
    db: Session = Depends(get_db),
):
    complaint = ComplaintService.create(db, data)
    return ComplaintResponse.from_db(complaint)


@router.get("/", response_model=list[ComplaintResponse])
async def list_complaints(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    complaints = ComplaintService.list_all(db, skip, limit)
    return [ComplaintResponse.from_db(c) for c in complaints]


@router.get("/{complaint_id}", response_model=ComplaintResponse)
async def get_complaint(complaint_id: int, db: Session = Depends(get_db)):
    complaint = ComplaintService.get_by_id(db, complaint_id)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return ComplaintResponse.from_db(complaint)


@router.put("/{complaint_id}", response_model=ComplaintResponse)
async def update_complaint(
    complaint_id: int,
    data: ComplaintUpdate,
    db: Session = Depends(get_db),
):
    complaint = ComplaintService.update(db, complaint_id, data)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return ComplaintResponse.from_db(complaint)


@router.post("/check-duplicates", response_model=DuplicateCheckResponse)
async def check_duplicates(
    request: DuplicateCheckRequest,
    db: Session = Depends(get_db),
):
    matches_raw = ComplaintService.find_potential_duplicates(
        db,
        request.product_name,
        request.batch_lot_number,
        request.customer_name,
    )

    matches = []
    for c in matches_raw:
        matching_fields = []
        score = 0.0
        if request.batch_lot_number and c.batch_lot_number == request.batch_lot_number:
            matching_fields.append("batch_lot_number")
            score += 0.5
        if request.product_name and c.product_name == request.product_name:
            matching_fields.append("product_name")
            score += 0.2
        if request.customer_name and c.customer_name == request.customer_name:
            matching_fields.append("customer_name")
            score += 0.2

        if score >= 0.4:
            matches.append(DuplicateMatch(
                complaint_id=c.id,
                complaint_number=c.complaint_number,
                similarity_score=score,
                matching_fields=matching_fields,
                summary=f"{c.product_name or 'Unknown'} - Batch {c.batch_lot_number or 'N/A'}",
            ))

    return DuplicateCheckResponse(has_duplicates=len(matches) > 0, matches=matches)


@router.post("/chat", response_model=ChatResponse)
async def chat_with_assistant(
    request: ChatRequest,
    db: Session = Depends(get_db),
):
    history = []
    if request.complaint_id:
        messages = (
            db.query(ChatMessage)
            .filter(ChatMessage.complaint_id == request.complaint_id)
            .order_by(ChatMessage.created_at.desc())
            .limit(10)
            .all()
        )
        history = [{"role": m.role.value, "content": m.content} for m in reversed(messages)]

    result = await chat_agent.ainvoke({
        "user_message": request.message,
        "complaint_context": request.complaint_context or {},
        "chat_history": history,
        "response": "",
        "errors": [],
    })

    user_msg = ChatMessage(
        complaint_id=request.complaint_id,
        role=MessageRole.USER,
        content=request.message,
    )
    assistant_msg = ChatMessage(
        complaint_id=request.complaint_id,
        role=MessageRole.ASSISTANT,
        content=result["response"],
    )
    db.add(user_msg)
    db.add(assistant_msg)
    db.commit()

    return ChatResponse(reply=result["response"], message_id=assistant_msg.id)
