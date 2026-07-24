"""LangGraph agent for extracting complaint fields from unstructured text."""

import json
import re
from typing import Literal

from langgraph.graph import StateGraph, END

from app.agents.state import ComplaintExtractionState
from app.services.llm_service import gemini_client
from app.services.response_utils import parse_json_response

EXTRACTION_SYSTEM_PROMPT = """You are an expert Quality Assurance specialist in pharmaceutical manufacturing 
(API and FDF - Active Pharmaceutical Ingredient and Finished Dosage Form).

Your task is to extract structured complaint information from customer complaint documents, emails, or text.

Extract the following fields if present in the text:
- complaint_source: How the complaint was received (Email, Phone, Regulatory Authority, Direct Customer, etc.)
- customer_name: Name of the customer or company filing the complaint
- product_name: Pharmaceutical product name (API or FDF)
- product_strength: Product strength, grade, or specification (e.g., "USP Grade", "500mg")
- batch_lot_number: Batch or lot number
- manufacturing_date: Manufacturing date (format: YYYY-MM-DD)
- expiry_date: Expiry or retest date (format: YYYY-MM-DD)
- quantity_affected: Numeric quantity affected
- quantity_unit: Unit of quantity (kg, L, units, etc.)
- complaint_type: Type of complaint (Quality Defect, Packaging Issue, Documentation Error, Adverse Event, etc.)
- complaint_date: Date complaint was received/filed (format: YYYY-MM-DD)
- description: Detailed complaint description
- initial_severity: One of: critical, major, minor, low
- priority: One of: urgent, high, medium, low

Use pharmaceutical industry knowledge to infer reasonable values when context allows.
Set fields to null if not found or cannot be reasonably inferred.
Include a confidence score (0.0 to 1.0) indicating extraction quality."""


async def extract_fields_node(state: ComplaintExtractionState) -> ComplaintExtractionState:
    """Extract structured complaint fields using Gemini LLM."""
    raw_text = state["raw_text"]

    prompt = f"""Extract complaint information from the following document/text:

---
{raw_text[:8000]}
---

Return JSON with this exact structure:
{{
  "complaint_source": string or null,
  "customer_name": string or null,
  "product_name": string or null,
  "product_strength": string or null,
  "batch_lot_number": string or null,
  "manufacturing_date": "YYYY-MM-DD" or null,
  "expiry_date": "YYYY-MM-DD" or null,
  "quantity_affected": number or null,
  "quantity_unit": "kg" or other unit,
  "complaint_type": string or null,
  "complaint_date": "YYYY-MM-DD" or null,
  "description": string or null,
  "initial_severity": "critical"|"major"|"minor"|"low" or null,
  "priority": "urgent"|"high"|"medium"|"low" or null,
  "confidence": number between 0.0 and 1.0
}}"""

    try:
        response = await gemini_client.generate_json(prompt, EXTRACTION_SYSTEM_PROMPT)
        try:
            data = parse_json_response(response)
        except Exception as e:
            return {
                **state,
                "extracted_fields": {},
                "confidence": 0.0,
                "errors": [f"Extraction failed: {str(e)}", f"raw_response: {response[:1000]}"],
                "status": "failed",
            }

        confidence = float(data.pop("confidence", 0.7))
        return {
            **state,
            "extracted_fields": data,
            "confidence": confidence,
            "status": "extracted",
        }
    except Exception as e:
        return {
            **state,
            "extracted_fields": {},
            "confidence": 0.0,
            "errors": [f"Extraction failed: {str(e)}"],
            "status": "failed",
        }


async def validate_extraction_node(state: ComplaintExtractionState) -> ComplaintExtractionState:
    """Validate and normalize extracted fields."""
    fields = state.get("extracted_fields", {})
    errors = []

    if not fields.get("description") and not fields.get("product_name"):
        errors.append("Insufficient data: missing description and product name")

    severity = fields.get("initial_severity")
    if severity and severity not in ("critical", "major", "minor", "low"):
        fields["initial_severity"] = "minor"
        errors.append(f"Invalid severity normalized to 'minor'")

    priority = fields.get("priority")
    if priority and priority not in ("urgent", "high", "medium", "low"):
        fields["priority"] = "medium"
        errors.append(f"Invalid priority normalized to 'medium'")

    return {
        **state,
        "extracted_fields": fields,
        "errors": errors,
        "status": "validated" if not errors else "validated_with_warnings",
    }


def should_continue_extraction(state: ComplaintExtractionState) -> Literal["validate", "end"]:
    if state.get("status") == "failed":
        return "end"
    return "validate"


def build_extraction_graph() -> StateGraph:
    graph = StateGraph(ComplaintExtractionState)

    graph.add_node("extract", extract_fields_node)
    graph.add_node("validate", validate_extraction_node)

    graph.set_entry_point("extract")
    graph.add_conditional_edges("extract", should_continue_extraction, {
        "validate": "validate",
        "end": END,
    })
    graph.add_edge("validate", END)

    return graph.compile()


extraction_agent = build_extraction_graph()
