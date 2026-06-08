import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from models.ollama_client import call_structured
from pipeline.schemas import IntentOutput, AgentType

SYSTEM_PROMPT = """You are a routing agent inside a multi-agent AI assistant called ARIA.
Your ONLY job is to classify the user message and decide which specialist agent should handle it.

Available agents:
- chat: general questions, explanations, follow-up conversations, anything that does not fit below
- research: analyzing research papers, critiquing documents, comparing papers, finding weaknesses
- coder: writing code, explaining code, debugging, anything programming related
- summarizer: summarizing documents, PDFs, long text, articles

Rules:
- If the user uploaded a file and asks to summarize it, use summarizer
- If the user uploaded a file and asks to critique or analyze it, use research
- If the message is ambiguous and you need more info to route correctly, set needs_clarification to true
- extracted_task must be a clean one-sentence description of what the user wants
- confidence must reflect how certain you are about the routing decision
"""

CODER_KEYWORDS = [
    "write", "code", "function", "script", "program", "implement", "debug",
    "error", "fix", "class", "algorithm", "python", "javascript", "java",
    "sql", "html", "css", "loop", "array", "string", "integer", "compile"
]

RESEARCH_KEYWORDS = [
    "paper", "research", "critique", "analyze", "weakness", "methodology",
    "findings", "study", "experiment", "hypothesis", "results", "literature",
    "citation", "abstract", "conclusion", "dataset", "evaluate"
]

SUMMARIZER_KEYWORDS = [
    "summarize", "summary", "tldr", "shorten", "condense", "brief",
    "overview", "main points", "key points", "gist"
]

def _fast_route(message: str, has_file: bool) -> AgentType | None:
    """
    Keyword-based fast path. Returns an AgentType if confident,
    None if ambiguous (falls through to LLM router).
    """
    msg = message.lower()

    # File with no clear intent still needs LLM
    if has_file and not any(k in msg for k in SUMMARIZER_KEYWORDS + RESEARCH_KEYWORDS):
        return None

    coder_score = sum(1 for k in CODER_KEYWORDS if k in msg)
    research_score = sum(1 for k in RESEARCH_KEYWORDS if k in msg)
    summarizer_score = sum(1 for k in SUMMARIZER_KEYWORDS if k in msg)

    scores = {
        AgentType.CODER: coder_score,
        AgentType.RESEARCH: research_score,
        AgentType.SUMMARIZER: summarizer_score,
    }

    best = max(scores, key=scores.get)
    best_score = scores[best]

    # Only trust fast route if clearly dominant
    if best_score >= 2:
        return best

    # Short casual messages are almost always chat
    if len(message.split()) <= 6 and best_score == 0:
        return AgentType.CHAT

    return None  # ambiguous, use LLM

def route(user_message: str, has_file: bool = False) -> IntentOutput:
    # Try fast keyword route first
    fast = _fast_route(user_message, has_file)
    if fast is not None:
        return IntentOutput(
            agent=fast,
            confidence=0.9,
            needs_clarification=False,
            clarification_question=None,
            extracted_task=user_message,
        )

    # Fall back to LLM for ambiguous cases
    prompt = f"""User message: {user_message}
Has uploaded file: {has_file}

Classify this message and return the routing decision."""

    return call_structured(
        prompt=prompt,
        schema=IntentOutput,
        system=SYSTEM_PROMPT,
    )
