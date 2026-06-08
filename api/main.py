import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uuid
import pdfplumber
import io

from pipeline.runner import run_pipeline
from memory.chroma_store import (
    get_session_history,
    get_all_sessions,
    delete_session,
    save_error,
    get_user_facts,
)

app = FastAPI(title="ARIA")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    session_id: Optional[str] = None
    message: str
    document: Optional[str] = None
    temporary: bool = False

class ChatResponse(BaseModel):
    session_id: str
    agent_used: str
    content: str
    code: Optional[str] = None
    language: Optional[str] = None
    key_points: Optional[List[str]] = None
    follow_up_questions: List[str]
    needs_clarification: bool
    confidence: float

class FeedbackRequest(BaseModel):
    session_id: str
    agent: str
    wrong_output: str
    correction: str
    context: Optional[str] = ""

@app.get("/")
def root():
    return {"status": "ARIA is running"}

@app.get("/debug/facts")
def debug_facts():
    facts = get_user_facts()
    return {"facts": facts, "count": len(facts)}

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    session_id = req.session_id or str(uuid.uuid4())
    if req.temporary:
        session_id = "temp_" + str(uuid.uuid4())

    result = run_pipeline(
        user_message=req.message,
        history=[],
        session_id=session_id,
        document=req.document,
        temporary=req.temporary,
    )

    return ChatResponse(
        session_id=session_id,
        agent_used=result.get("agent_used", "unknown"),
        content=result.get("content", ""),
        code=result.get("code"),
        language=result.get("language"),
        key_points=result.get("key_points"),
        follow_up_questions=result.get("follow_up_questions", []),
        needs_clarification=result.get("needs_clarification", False),
        confidence=result.get("confidence", 1.0),
    )

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    contents = await file.read()
    filename = file.filename.lower()
    if filename.endswith(".pdf"):
        try:
            with pdfplumber.open(io.BytesIO(contents)) as pdf:
                text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"PDF read failed: {e}")
    elif filename.endswith(".txt"):
        text = contents.decode("utf-8", errors="ignore")
    else:
        raise HTTPException(status_code=400, detail="Only PDF and TXT files supported")
    return {"filename": file.filename, "text": text[:10000], "char_count": len(text)}

@app.get("/sessions")
def list_sessions():
    return {"sessions": get_all_sessions()}

@app.get("/history/{session_id}")
def get_history(session_id: str):
    history = get_session_history(session_id)
    if not history:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"session_id": session_id, "messages": history}

@app.delete("/history/{session_id}")
def clear_history(session_id: str):
    delete_session(session_id)
    return {"status": "deleted", "session_id": session_id}

@app.post("/feedback")
def feedback(req: FeedbackRequest):
    save_error(
        agent=req.agent,
        wrong_output=req.wrong_output,
        correction=req.correction,
        context=req.context or "",
    )
    return {"status": "feedback saved"}
