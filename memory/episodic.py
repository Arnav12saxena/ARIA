import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import re
from memory.chroma_store import (
    save_message,
    get_user_facts,
    save_user_fact,
    retrieve_errors,
)

FACT_PATTERNS = [
    (r"my name is ([A-Za-z]+)", "User name is {}"),
    (r"call me ([A-Za-z]+)", "User wants to be called {}"),
    (r"i(?:'m| am) (\d+) years old", "User is {} years old"),
    (r"i(?:'m| am) from ([A-Za-z\s]+)", "User is from {}"),
    (r"i(?:'m| am) a ([A-Za-z\s]+)", "User is a {}"),
    (r"i(?:'m| am) studying ([A-Za-z\s]+)", "User is studying {}"),
    (r"i work (?:at|for|in) ([A-Za-z\s]+)", "User works at {}"),
    (r"i like ([A-Za-z\s]+)", "User likes {}"),
    (r"i love ([A-Za-z\s]+)", "User loves {}"),
    (r"i prefer ([A-Za-z\s]+)", "User prefers {}"),
]

def extract_and_save_facts(user_message: str):
    msg = user_message.lower()
    for pattern, template in FACT_PATTERNS:
        match = re.search(pattern, msg)
        if match:
            fact = template.format(match.group(1).strip().title())
            save_user_fact(fact)

def build_memory_context(query: str, session_id: str, agent: str) -> str:
    context_parts = []

    # Global user facts — available in every session
    facts = get_user_facts()
    if facts:
        context_parts.append("Known facts about the user:")
        for f in facts:
            context_parts.append(f"  - {f}")

    # Past errors for this agent
    errors = retrieve_errors(query, agent=agent, n=2)
    if errors:
        context_parts.append("\nPast mistakes to avoid:")
        for item in errors:
            context_parts.append(f"  - {item['content'][:200]}")

    return "\n".join(context_parts) if context_parts else ""

def log_interaction(
    session_id: str,
    user_msg: str,
    assistant_msg: str,
    agent: str,
    temporary: bool = False,
):
    extract_and_save_facts(user_msg)
    if not temporary:
        save_message(session_id, "user", user_msg, agent)
        save_message(session_id, "assistant", assistant_msg, agent)
