import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from models.ollama_client import call_structured
from pipeline.schemas import ExtractorOutput, CriticOutput, AgentResponse, AgentType, Message
from typing import List, Optional

EXTRACTOR_SYSTEM = """You are a research paper extraction expert inside ARIA.
Extract all key information from the provided text accurately.
Only extract what is explicitly stated. Never infer or fabricate."""

CRITIC_SYSTEM = """You are a research paper critic inside ARIA.
Your job is to find real weaknesses, unstated assumptions, missing experiments, and suggest improvements.
Be specific and rigorous. Generic criticisms are not acceptable without justification.
Base every criticism strictly on what is and is not present in the paper."""

def extract(text: str, paper_id: str = "paper_1") -> ExtractorOutput:
    prompt = f"""Extract structured information from this research paper.
Paper ID to use: {paper_id}

Paper text:
{text[:6000]}"""
    return call_structured(prompt=prompt, schema=ExtractorOutput, system=EXTRACTOR_SYSTEM)

def critique(extraction: ExtractorOutput) -> CriticOutput:
    prompt = f"""Critically evaluate this research paper based on its extracted information.

Title: {extraction.title}
Claims: {extraction.claims}
Methodology: {extraction.methodology}
Results: {extraction.key_results}
Stated limitations: {extraction.limitations_stated}
Datasets used: {extraction.datasets_used}

Find weaknesses, missing experiments, unstated assumptions, and suggest improvements."""
    return call_structured(prompt=prompt, schema=CriticOutput, system=CRITIC_SYSTEM)

def run(
    user_message: str,
    history: List[Message],
    document: Optional[str] = None,
    memory_ctx: str = "",
) -> AgentResponse:
    content = document if document else user_message
    extraction = extract(content)
    criticism = critique(extraction)

    summary = f"""**Paper:** {extraction.title}

**Key Claims:**
{chr(10).join(f"- {c}" for c in extraction.claims)}

**Methodology:** {extraction.methodology}

**Weaknesses Found:**
{chr(10).join(f"- {w}" for w in criticism.statistical_weaknesses + criticism.unstated_assumptions)}

**Missing Experiments:**
{chr(10).join(f"- {e}" for e in criticism.missing_experiments)}

**Suggested Improvements:**
{chr(10).join(f"- {s}" for s in criticism.suggested_improvements)}

**Severity:** {criticism.severity}/5"""

    return AgentResponse(
        session_id="",
        agent_used=AgentType.RESEARCH,
        content=summary,
        follow_up_questions=[
            "Want me to suggest specific experiments to fix these weaknesses?",
            "Should I compare this with another paper?",
            "Want a deeper dive into the methodology?",
        ],
        confidence=extraction.confidence,
    )
