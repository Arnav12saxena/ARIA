# ARIA — Adaptive Research & Intelligence Assistant

ARIA is a multi-agent AI assistant prototype that routes requests to specialist agents for general chat, research-paper analysis, code generation, and document summarisation. It combines a FastAPI backend, a React interface, structured LLM outputs, and ChromaDB-backed memory.

> **Project status:** Active development. This repository is a prototype; published benchmark results and a representative demo recording have not yet been added.

## What it does

- **Intent routing:** Uses a keyword-based fast path and an LLM fallback to select a specialist agent.
- **General assistant:** Handles open-ended questions and conversational follow-ups.
- **Research assistant:** Extracts paper claims, methodology, results, datasets, and stated limitations, then critiques weaknesses and missing experiments.
- **Coding assistant:** Produces code with an explanation and follow-up questions.
- **Document summarisation:** Summarises uploaded PDF and TXT documents and returns key points.
- **Conversation memory:** Stores session messages and uses ChromaDB to retrieve saved user facts and agent-specific corrections.
- **Model flexibility:** Uses Groq's `llama-3.1-8b-instant` when `GROQ_API_KEY` is configured; otherwise it uses a local Ollama `mistral` model.

## Architecture

```mermaid
flowchart TD
    U[React Frontend] --> API[FastAPI API]
    API --> R[Intent Router]
    R --> C[Chat Agent]
    R --> RE[Research Agent]
    R --> CO[Coder Agent]
    R --> S[Summarizer Agent]
    C --> L[Groq or Ollama]
    RE --> L
    CO --> L
    S --> L
    API --> M[ChromaDB Memory]
    C --> M
    CO --> M
    RE --> M
```

## Technology stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, CSS |
| Backend | Python, FastAPI, Uvicorn, Pydantic |
| Agent orchestration | Custom router and specialist-agent pipeline |
| LLM providers | Groq API or local Ollama |
| Local model fallback | Mistral |
| Memory | ChromaDB |
| Document parsing | pdfplumber (PDF), Python text decoding (TXT) |
| Tests | pytest |

## Repository structure

```text
ARIA/
├── agents/
│   ├── chat/
│   ├── coder/
│   ├── research/
│   ├── summarizer/
│   ├── router.py
│   └── verifier.py
├── api/
│   └── main.py
├── memory/
│   ├── chroma_store.py
│   └── episodic.py
├── models/
│   └── ollama_client.py
├── pipeline/
│   ├── runner.py
│   └── schemas.py
├── tests/
└── frontend/
    └── src/
```

## Run locally

### 1. Backend

Python 3.10+ is recommended.

```bash
git clone https://github.com/Arnav12saxena/ARIA.git
cd ARIA

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file in the repository root if you want to use Groq:

```env
GROQ_API_KEY=your_groq_api_key
```

If `GROQ_API_KEY` is not set, install and start Ollama separately, then pull the local model:

```bash
ollama pull mistral
```

Start the API:

```bash
uvicorn api.main:app --reload
```

The backend runs at `http://127.0.0.1:8000`; interactive API documentation is available at `http://127.0.0.1:8000/docs`.

### 2. Frontend

Open a second terminal:

```bash
cd frontend
npm install
npm start
```

The React development server runs at `http://localhost:3000`. The current frontend points to the local backend at `http://127.0.0.1:8000`; update the API constant in `frontend/src/App.tsx` before using a separately hosted backend.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Backend health response |
| POST | `/chat` | Route and process a message |
| POST | `/upload` | Extract text from PDF or TXT uploads |
| GET | `/sessions` | List saved sessions |
| GET | `/history/{session_id}` | Retrieve a session's messages |
| DELETE | `/history/{session_id}` | Delete a session |
| POST | `/feedback` | Save a correction for future retrieval |

PDF and TXT uploads are currently truncated to the first 10,000 characters before being returned by the upload endpoint.

## Tests

Run the backend test suite from the repository root:

```bash
pytest
```

## Evaluation and benchmarks

No reproducible benchmark results are published in the repository yet. The following measurements should be collected on a documented hardware/model configuration before reporting performance claims.

| Evaluation area | Metric to record | Status |
|---|---|---|
| Intent routing | Accuracy, macro-F1, confusion matrix on a labelled test set | Pending |
| Response latency | Median and p95 end-to-end latency, by agent and model provider | Pending |
| Research critique | Human-rated factuality and usefulness on a fixed paper set | Pending |
| Summarisation | Human evaluation or a clearly specified reference-based metric | Pending |
| Memory retrieval | Retrieval precision/recall on a labelled query-fact set | Pending |

## Demo

A short end-to-end screen recording/GIF is still to be added. It should show routing across at least two specialist agents, one document upload, and a saved-session or memory interaction.

## Current limitations

- Agent quality and latency depend on the selected hosted or local model.
- The frontend currently uses a local API URL; deployment configuration needs to be supplied for a hosted frontend/backend pair.
- The research and summarisation agents operate on bounded text excerpts rather than arbitrarily long documents.
- The API currently enables permissive CORS and does not implement authentication; it should be hardened before public production use.
- The benchmark table above is an evaluation plan, not a claim of measured results.

## Author

**Arnav Saxena**

- GitHub: [@Arnav12saxena](https://github.com/Arnav12saxena)
- LinkedIn: [Arnav Saxena](https://www.linkedin.com/in/arnav-saxena-39113a3a0)
