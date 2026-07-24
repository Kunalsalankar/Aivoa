"""LangGraph agent for AI analysis: risk, root cause, CAPA, completeness, duplicates."""

import json
import re
from typing import Literal

from langgraph.graph import StateGraph, END

from app.agents.state import ComplaintAnalysisState
from app.services.llm_service import gemini_client

ANALYSIS_SYSTEM_PROMPT = """You are a senior QA Director in pharmaceutical manufacturing with expertise in:
- ICH Q7 (API GMP), ICH Q10 (Pharmaceutical Quality System)
- 21 CFR Part 211 (cGMP for Finished Pharmaceuticals)
- Customer complaint handling per ICH Q9 (Quality Risk Management)
- CAPA (Corrective and Preventive Action) per ICH Q10

Provide professional, GMP-compliant analysis for customer complaints in API and FDF manufacturing."""


async def risk_classification_node(state: ComplaintAnalysisState) -> ComplaintAnalysisState:
    """Classify complaint risk per ICH Q9 principles."""
    data = state["complaint_data"]

    prompt = f"""Analyze this pharmaceutical customer complaint and classify its risk level:

Complaint Data:
{json.dumps(data, indent=2, default=str)}

Provide a risk classification considering:
- Patient safety impact
- Product quality impact
- Regulatory reporting requirements (FDA, EMA)
- Batch recall potential
- Supply chain impact

Return JSON:
{{
  "risk_classification": "Detailed risk classification with level (Critical/High/Medium/Low) and justification",
  "regulatory_reportable": true/false,
  "recommended_actions": ["action1", "action2"]
}}"""

    try:
        response = await gemini_client.generate_json(prompt, ANALYSIS_SYSTEM_PROMPT)
        cleaned = re.sub(r"```json\s*|\s*```", "", response).strip()
        result = json.loads(cleaned)
        return {**state, "risk_classification": result.get("risk_classification", "")}
    except Exception as e:
        return {**state, "risk_classification": f"Risk analysis pending: {str(e)}", "errors": [str(e)]}


async def root_cause_node(state: ComplaintAnalysisState) -> ComplaintAnalysisState:
    """Recommend potential root causes using 6M methodology."""
    data = state["complaint_data"]

    prompt = f"""Based on this pharmaceutical complaint, recommend potential root causes using the 6M methodology 
(Man, Machine, Material, Method, Measurement, Mother Nature/Environment):

Complaint: {json.dumps(data, indent=2, default=str)}

Return JSON:
{{
  "root_cause_recommendation": "Detailed root cause analysis with top 3 likely causes ranked by probability, 
  investigation steps for each, and recommended testing/verification"
}}"""

    try:
        response = await gemini_client.generate_json(prompt, ANALYSIS_SYSTEM_PROMPT)
        cleaned = re.sub(r"```json\s*|\s*```", "", response).strip()
        result = json.loads(cleaned)
        return {**state, "root_cause_recommendation": result.get("root_cause_recommendation", "")}
    except Exception as e:
        return {**state, "root_cause_recommendation": f"Root cause analysis pending: {str(e)}", "errors": [str(e)]}


async def capa_recommendation_node(state: ComplaintAnalysisState) -> ComplaintAnalysisState:
    """Generate CAPA recommendations per ICH Q10."""
    data = state["complaint_data"]
    root_cause = state.get("root_cause_recommendation", "")

    prompt = f"""Generate CAPA (Corrective and Preventive Action) recommendations for this complaint:

Complaint: {json.dumps(data, indent=2, default=str)}
Root Cause Analysis: {root_cause}

Return JSON:
{{
  "capa_recommendation": "Structured CAPA plan with: 
  1) Immediate containment actions
  2) Corrective actions with assignee roles and timelines
  3) Preventive actions to avoid recurrence
  4) Effectiveness check criteria
  5) Client notification assessment (required/not required with justification)"
}}"""

    try:
        response = await gemini_client.generate_json(prompt, ANALYSIS_SYSTEM_PROMPT)
        cleaned = re.sub(r"```json\s*|\s*```", "", response).strip()
        result = json.loads(cleaned)
        return {**state, "capa_recommendation": result.get("capa_recommendation", "")}
    except Exception as e:
        return {**state, "capa_recommendation": f"CAPA recommendation pending: {str(e)}", "errors": [str(e)]}


async def completeness_check_node(state: ComplaintAnalysisState) -> ComplaintAnalysisState:
    """Check complaint record completeness per QMS requirements."""
    data = state["complaint_data"]

    required_fields = [
        "complaint_source", "customer_name", "product_name", "batch_lot_number",
        "complaint_type", "complaint_date", "description", "initial_severity", "priority",
    ]
    recommended_fields = [
        "product_strength", "manufacturing_date", "expiry_date", "quantity_affected",
    ]

    gaps = []
    for field in required_fields:
        if not data.get(field):
            gaps.append(f"Required field missing: {field.replace('_', ' ').title()}")

    for field in recommended_fields:
        if not data.get(field):
            gaps.append(f"Recommended field missing: {field.replace('_', ' ').title()}")

    filled_required = sum(1 for f in required_fields if data.get(f))
    filled_recommended = sum(1 for f in recommended_fields if data.get(f))
    score = (filled_required / len(required_fields)) * 0.7 + (filled_recommended / len(recommended_fields)) * 0.3

    return {
        **state,
        "completeness_score": round(score * 100, 1),
        "completeness_gaps": gaps,
    }


async def duplicate_detection_node(state: ComplaintAnalysisState) -> ComplaintAnalysisState:
    """Detect potential duplicate complaints."""
    data = state["complaint_data"]
    existing = state.get("existing_complaints", [])
    matches = []

    for complaint in existing:
        matching_fields = []
        score = 0.0

        if data.get("batch_lot_number") and complaint.get("batch_lot_number"):
            if data["batch_lot_number"].lower() == complaint["batch_lot_number"].lower():
                matching_fields.append("batch_lot_number")
                score += 0.5

        if data.get("product_name") and complaint.get("product_name"):
            if data["product_name"].lower() == complaint["product_name"].lower():
                matching_fields.append("product_name")
                score += 0.2

        if data.get("customer_name") and complaint.get("customer_name"):
            if data["customer_name"].lower() == complaint["customer_name"].lower():
                matching_fields.append("customer_name")
                score += 0.2

        if score >= 0.5:
            matches.append({
                "complaint_id": complaint.get("id"),
                "complaint_number": complaint.get("complaint_number"),
                "similarity_score": round(score, 2),
                "matching_fields": matching_fields,
                "summary": f"Potential duplicate: {complaint.get('complaint_number')} - "
                           f"{complaint.get('product_name', 'Unknown product')}",
            })

    return {**state, "duplicate_matches": matches}


async def summary_node(state: ComplaintAnalysisState) -> ComplaintAnalysisState:
    """Generate executive complaint summary."""
    data = state["complaint_data"]

    prompt = f"""Generate a concise executive summary of this pharmaceutical customer complaint:

{json.dumps(data, indent=2, default=str)}

Risk: {state.get('risk_classification', 'Not assessed')}

Return JSON:
{{
  "summary": "2-3 paragraph executive summary suitable for QA management review, 
  including key facts, immediate concerns, and recommended next steps"
}}"""

    try:
        response = await gemini_client.generate_json(prompt, ANALYSIS_SYSTEM_PROMPT)
        cleaned = re.sub(r"```json\s*|\s*```", "", response).strip()
        result = json.loads(cleaned)
        return {**state, "summary": result.get("summary", ""), "status": "completed"}
    except Exception as e:
        return {**state, "summary": "Summary generation pending.", "status": "completed_with_errors", "errors": [str(e)]}


def build_analysis_graph() -> StateGraph:
    graph = StateGraph(ComplaintAnalysisState)

    graph.add_node("completeness", completeness_check_node)
    graph.add_node("duplicates", duplicate_detection_node)
    graph.add_node("risk", risk_classification_node)
    graph.add_node("root_cause", root_cause_node)
    graph.add_node("capa", capa_recommendation_node)
    graph.add_node("generate_summary", summary_node)

    graph.set_entry_point("completeness")
    graph.add_edge("completeness", "duplicates")
    graph.add_edge("duplicates", "risk")
    graph.add_edge("risk", "root_cause")
    graph.add_edge("root_cause", "capa")
    graph.add_edge("capa", "generate_summary")
    graph.add_edge("generate_summary", END)

    return graph.compile()


analysis_agent = build_analysis_graph()
