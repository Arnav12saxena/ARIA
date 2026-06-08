import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import chromadb
import hashlib
from datetime import datetime

client = chromadb.PersistentClient(path="./memory/chroma_db")

conv_collection = client.get_or_create_collection("conversations")
error_collection = client.get_or_create_collection("errors")
facts_collection = client.get_or_create_collection("user_facts")

GLOBAL_USER_ID = "global_user"

def _make_id(text: str) -> str:
    return hashlib.md5(text.encode()).hexdigest()


# -- User Facts — global, not per session -----------------

def save_user_fact(fact: str):
    doc_id = _make_id(fact)
    try:
        facts_collection.upsert(
            documents=[fact],
            metadatas=[{
                "user_id": GLOBAL_USER_ID,
                "timestamp": datetime.now().isoformat(),
            }],
            ids=[doc_id],
        )
    except Exception:
        pass

def get_user_facts() -> list:
    try:
        results = facts_collection.get(
            where={"user_id": GLOBAL_USER_ID}
        )
        return results.get("documents", [])
    except Exception:
        return []


# -- Conversation Memory -----------------------------------

def save_message(session_id: str, role: str, content: str, agent: str = "", temporary: bool = False):
    if temporary:
        return
    doc_id = _make_id(f"{session_id}{role}{content}{datetime.now().isoformat()}")
    try:
        conv_collection.add(
            documents=[content],
            metadatas=[{
                "session_id": session_id,
                "role": role,
                "agent": agent,
                "timestamp": datetime.now().isoformat(),
            }],
            ids=[doc_id],
        )
    except Exception:
        pass

def get_session_history(session_id: str, limit: int = 20) -> list:
    try:
        results = conv_collection.get(where={"session_id": session_id})
        if not results["documents"]:
            return []
        combined = list(zip(results["documents"], results["metadatas"]))
        combined.sort(key=lambda x: x[1].get("timestamp", ""))
        combined = combined[-limit:]
        return [{"role": m["role"], "content": d} for d, m in combined]
    except Exception:
        return []

def get_all_sessions() -> list:
    try:
        results = conv_collection.get()
        if not results["metadatas"]:
            return []
        seen = {}
        for meta, doc in zip(results["metadatas"], results["documents"]):
            sid = meta.get("session_id", "")
            if sid.startswith("temp_"):
                continue
            ts = meta.get("timestamp", "")
            if sid not in seen or ts > seen[sid]["timestamp"]:
                seen[sid] = {
                    "session_id": sid,
                    "timestamp": ts,
                    "preview": doc[:60],
                }
        return sorted(seen.values(), key=lambda x: x["timestamp"], reverse=True)
    except Exception:
        return []

def delete_session(session_id: str):
    try:
        results = conv_collection.get(where={"session_id": session_id})
        if results["ids"]:
            conv_collection.delete(ids=results["ids"])
    except Exception:
        pass


# -- Error Memory ------------------------------------------

def save_error(agent: str, wrong_output: str, correction: str, context: str = ""):
    doc_id = _make_id(f"{agent}{wrong_output}{datetime.now().isoformat()}")
    try:
        error_collection.add(
            documents=[f"MISTAKE: {wrong_output} | CORRECTION: {correction}"],
            metadatas=[{
                "agent": agent,
                "context": context[:200],
                "timestamp": datetime.now().isoformat(),
            }],
            ids=[doc_id],
        )
    except Exception:
        pass

def retrieve_errors(query: str, agent: str = None, n: int = 3) -> list:
    where = {"agent": agent} if agent else None
    try:
        results = error_collection.query(
            query_texts=[query],
            n_results=n,
            where=where,
        )
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        return [{"content": d, "meta": m} for d, m in zip(docs, metas)]
    except Exception:
        return []
