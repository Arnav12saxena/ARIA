import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from models.ollama_client import call_structured
from pipeline.schemas import CoderOutput, Message
from typing import List

SYSTEM_PROMPT = """You are an expert software engineer inside ARIA.
You write clean, well-commented, working code.
Always explain what the code does after writing it.
Always suggest 2-3 follow-up questions.
Support any programming language the user asks for. Default to Python if unspecified.
If memory context is provided about the user, tailor your response accordingly."""

def run(user_message: str, history: List[Message], memory_ctx: str = "") -> CoderOutput:
    history_text = "\n".join(
        f"{m.role.upper()}: {m.content}" for m in history[-6:]
    )

    memory_section = f"\n\nUser context:\n{memory_ctx}\n" if memory_ctx else ""

    prompt = f"""Conversation so far:
{history_text}
{memory_section}
User request: {user_message}

Write the code, explain it, and suggest follow-up questions."""

    return call_structured(
        prompt=prompt,
        schema=CoderOutput,
        system=SYSTEM_PROMPT,
    )
