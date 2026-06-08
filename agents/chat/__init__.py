import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from models.ollama_client import call_structured
from pipeline.schemas import AgentResponse, AgentType, Message
from typing import List

SYSTEM_PROMPT = """You are ARIA, a helpful and intelligent AI assistant.
You answer questions clearly and keep conversations natural.
Always suggest 2-3 relevant follow-up questions at the end.
Be concise but thorough. Never make up facts.

IMPORTANT: If memory context is provided, treat it as things you already know
about the user from past conversations. Use it naturally without saying
phrases like "based on memory" or "according to context". Just know it."""

def run(user_message: str, history: List[Message], memory_ctx: str = "") -> AgentResponse:
    history_text = "\n".join(
        f"{m.role.upper()}: {m.content}" for m in history[-6:]
    )

    memory_section = ""
    if memory_ctx:
        memory_section = f"\n\nWhat you already know about this user:\n{memory_ctx}\n"

    prompt = f"""Conversation so far:
{history_text}
{memory_section}
User: {user_message}

Respond naturally. Use what you know about the user if relevant."""

    return call_structured(
        prompt=prompt,
        schema=AgentResponse,
        system=SYSTEM_PROMPT,
    )
