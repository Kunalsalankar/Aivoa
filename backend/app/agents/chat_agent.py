"""LangGraph agent for AI complaint intake chat assistant."""

import json
from typing import Literal

from langgraph.graph import StateGraph, END

from app.agents.state import ChatState
from app.services.llm_service import gemini_client

CHAT_SYSTEM_PROMPT = """You are the AI Complaint Intake Assistant for AIVOA's pharmaceutical QMS platform.
You help QA specialists with customer complaint management for API and FDF manufacturing.

Your capabilities:
- Answer questions about the current complaint being processed
- Explain extracted fields and suggest corrections
- Provide guidance on pharmaceutical complaint handling per ICH Q7/Q10
- Help assess severity and priority
- Explain regulatory requirements (21 CFR 211, EU GMP)
- Suggest investigation approaches

Always remind users to verify AI-generated information before making regulatory decisions.
Be professional, concise, and GMP-aware."""


async def process_chat_node(state: ChatState) -> ChatState:
    """Process user chat message with complaint context."""
    user_message = state["user_message"]
    context = state.get("complaint_context", {})
    history = state.get("chat_history", [])

    history_text = ""
    for msg in history[-6:]:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        history_text += f"{role.upper()}: {content}\n"

    context_text = ""
    if context:
        filled = {k: v for k, v in context.items() if v}
        if filled:
            context_text = f"\nCurrent Complaint Form Data:\n{json.dumps(filled, indent=2, default=str)}\n"

    prompt = f"""{context_text}
Conversation History:
{history_text}

User Question: {user_message}

Provide a helpful, professional response. If the user asks about missing fields, 
reference the current form data and suggest what information is needed."""

    try:
        response = await gemini_client.generate(prompt, CHAT_SYSTEM_PROMPT, temperature=0.3)
        return {**state, "response": response}
    except Exception as e:
        return {
            **state,
            "response": (
                "I apologize, but I'm unable to process your request right now. "
                f"Please try again in a moment. (Error: {str(e)})"
            ),
            "errors": [str(e)],
        }


def build_chat_graph() -> StateGraph:
    graph = StateGraph(ChatState)
    graph.add_node("process", process_chat_node)
    graph.set_entry_point("process")
    graph.add_edge("process", END)
    return graph.compile()


chat_agent = build_chat_graph()
