"""LangGraph state definitions for complaint processing agents."""

from typing import Annotated, TypedDict, Optional
import operator


class ComplaintExtractionState(TypedDict):
    raw_text: str
    extracted_fields: dict
    confidence: float
    errors: Annotated[list[str], operator.add]
    status: str


class ComplaintAnalysisState(TypedDict):
    complaint_data: dict
    existing_complaints: list[dict]
    risk_classification: str
    root_cause_recommendation: str
    capa_recommendation: str
    summary: str
    completeness_score: float
    completeness_gaps: list[str]
    duplicate_matches: list[dict]
    errors: Annotated[list[str], operator.add]
    status: str


class ChatState(TypedDict):
    user_message: str
    complaint_context: dict
    chat_history: list[dict]
    response: str
    errors: Annotated[list[str], operator.add]
