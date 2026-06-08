import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agents.router import route
from pipeline.schemas import AgentType, Message
from memory.episodic import build_memory_context, log_interaction
from memory.chroma_store import get_session_history
from typing import Optional
import agents.chat as chat_agent
import agents.coder as coder_agent
import agents.summarizer as summarizer_agent
import agents.research as research_agent


def run_pipeline(
    user_message: str,
    history: list,
    session_id: str = "default",
    document: Optional[str] = None,
    temporary: bool = False,
) -> dict:

    has_file = document is not None
    intent = route(user_message, has_file=has_file)

    if intent.needs_clarification:
        return {
            "session_id": session_id,
            "agent_used": "router",
            "content": intent.clarification_question,
            "follow_up_questions": [],
            "needs_clarification": True,
            "confidence": intent.confidence,
        }

    if not history and not temporary:
        history = get_session_history(session_id, limit=10)

    memory_ctx = "" if temporary else build_memory_context(
        query=user_message,
        session_id=session_id,
        agent=intent.agent.value,
    )

    msg_history = [Message(role=m["role"], content=m["content"]) for m in history]

    if intent.agent == AgentType.CHAT:
        result = chat_agent.run(user_message, msg_history, memory_ctx=memory_ctx)
        response = {
            "session_id": session_id,
            "agent_used": intent.agent.value,
            "content": result.content,
            "follow_up_questions": result.follow_up_questions,
            "needs_clarification": False,
            "confidence": result.confidence,
        }

    elif intent.agent == AgentType.CODER:
        result = coder_agent.run(user_message, msg_history, memory_ctx=memory_ctx)
        response = {
            "session_id": session_id,
            "agent_used": intent.agent.value,
            "language": result.language,
            "content": result.explanation,
            "code": result.code,
            "follow_up_questions": result.follow_up_questions,
            "needs_clarification": False,
            "confidence": 1.0,
        }

    elif intent.agent == AgentType.SUMMARIZER:
        result = summarizer_agent.run(user_message, msg_history, document=document, memory_ctx=memory_ctx)
        response = {
            "session_id": session_id,
            "agent_used": intent.agent.value,
            "content": result.summary,
            "key_points": result.key_points,
            "follow_up_questions": result.follow_up_questions,
            "needs_clarification": False,
            "confidence": 1.0,
        }

    elif intent.agent == AgentType.RESEARCH:
        result = research_agent.run(user_message, msg_history, document=document, memory_ctx=memory_ctx)
        response = {
            "session_id": session_id,
            "agent_used": intent.agent.value,
            "content": result.content,
            "follow_up_questions": result.follow_up_questions,
            "needs_clarification": False,
            "confidence": result.confidence,
        }

    else:
        response = {
            "session_id": session_id,
            "agent_used": "unknown",
            "content": "I could not determine how to handle that request.",
            "follow_up_questions": [],
            "needs_clarification": False,
            "confidence": 0.0,
        }

    log_interaction(
        session_id=session_id,
        user_msg=user_message,
        assistant_msg=response["content"],
        agent=intent.agent.value,
        temporary=temporary,
    )

    return response
