from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum

# -- Intent Classification ---------------------------------
class AgentType(str, Enum):
    CHAT = "chat"
    RESEARCH = "research"
    CODER = "coder"
    SUMMARIZER = "summarizer"

class IntentOutput(BaseModel):
    agent: AgentType
    confidence: float = Field(ge=0.0, le=1.0)
    needs_clarification: bool
    clarification_question: Optional[str] = None
    extracted_task: str

# -- General Message ---------------------------------------
class Message(BaseModel):
    role: str
    content: str

class ChatInput(BaseModel):
    session_id: str
    history: List[Message]
    user_message: str
    uploaded_file: Optional[str] = None

class AgentResponse(BaseModel):
    session_id: str
    agent_used: AgentType
    content: str
    follow_up_questions: List[str]
    confidence: float = Field(ge=0.0, le=1.0)

# -- Severity ----------------------------------------------
class SeverityLevel(int, Enum):
    LOW = 1
    MODERATE = 2
    SIGNIFICANT = 3
    HIGH = 4
    CRITICAL = 5

# -- Research Agent ----------------------------------------
class ExtractorOutput(BaseModel):
    paper_id: str
    title: str
    claims: List[str]
    methodology: str
    key_results: List[str]
    limitations_stated: List[str]
    datasets_used: List[str]
    confidence: float = Field(ge=0.0, le=1.0)

class Contradiction(BaseModel):
    paper_a: str
    paper_b: str
    description: str

class ComparatorOutput(BaseModel):
    agreements: List[str]
    contradictions: List[Contradiction]
    unique_contributions: dict
    confidence: float = Field(ge=0.0, le=1.0)

class CriticOutput(BaseModel):
    paper_id: str
    unstated_assumptions: List[str]
    missing_experiments: List[str]
    statistical_weaknesses: List[str]
    suggested_improvements: List[str]
    severity: SeverityLevel

# -- Coder Agent -------------------------------------------
class CoderOutput(BaseModel):
    language: str
    code: str
    explanation: str
    follow_up_questions: List[str]

# -- Summarizer Agent --------------------------------------
class SummarizerOutput(BaseModel):
    title: Optional[str]
    summary: str
    key_points: List[str]
    word_count_original: Optional[int]
    follow_up_questions: List[str]

# -- Verifier ----------------------------------------------
class VerifierFlag(BaseModel):
    field: str
    issue: str
    suggestion: str

class VerifierOutput(BaseModel):
    passed: bool
    flags: List[VerifierFlag]
    confidence: float = Field(ge=0.0, le=1.0)
