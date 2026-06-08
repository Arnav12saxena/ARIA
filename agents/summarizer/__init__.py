import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from models.ollama_client import call_structured
from pipeline.schemas import SummarizerOutput, Message
from typing import List, Optional

SYSTEM_PROMPT = """You are a summarization expert inside ARIA.
You produce clear, accurate summaries that capture the most important points.
Always extract 4-6 key points as a list.
Always suggest 2-3 follow-up questions.
Never add information that is not in the original text."""

def run(
    user_message: str,
    history: List[Message],
    document: Optional[str] = None,
    memory_ctx: str = "",
) -> SummarizerOutput:
    history_text = "\n".join(
        f"{m.role.upper()}: {m.content}" for m in history[-4:]
    )
    content = document if document else user_message
    prompt = f"""Conversation so far:
{history_text}

User request: {user_message}

Content to summarize:
{content[:6000]}

Produce a clean summary with key points and follow-up questions."""

    return call_structured(
        prompt=prompt,
        schema=SummarizerOutput,
        system=SYSTEM_PROMPT,
    )
