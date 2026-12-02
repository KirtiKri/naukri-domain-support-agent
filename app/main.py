import json
import os
import time
import uuid
from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.rag import NaukriRAG
from app.graph import NaukriSupportAgent
from app.chat_guardrails import mask_pii

LOG_PATH = "logs/requests.jsonl"
os.makedirs("logs", exist_ok=True)

rag_engine = NaukriRAG()
if rag_engine.sentence_col.count() == 0:
    rag_engine.build_indexes()
agent = NaukriSupportAgent(rag=rag_engine)

app = FastAPI(title="Naukri.com Domain Support Agent", version="1.0.0")


class AskRequest(BaseModel):
    query: str = Field(..., min_length=1)
    session_id: str = Field(default="api-session-1")


class AskResponse(BaseModel):
    trace_id: str
    answer: str
    route_used: str
    grounded: bool
    sources: list[str]
    guardrail_triggered: str | None
    guardrails_fired: list[str] = []
    escalation_score: float | None


class AddDocRequest(BaseModel):
    doc_id: str = Field(..., min_length=1)
    text: str = Field(..., min_length=10)


class AddDocResponse(BaseModel):
    trace_id: str
    doc_id: str
    chunks_indexed: int


def write_jsonl_log(entry: dict) -> None:
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


@app.post("/ask", response_model=AskResponse)
def ask_endpoint(req: AskRequest) -> AskResponse:
    trace_id = str(uuid.uuid4())
    t0 = time.perf_counter()
    masked_query, _ = mask_pii(req.query)

    result = agent.ask(query=req.query, session_id=req.session_id)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

    write_jsonl_log(
        {
            "trace_id": trace_id,
            "endpoint": "/ask",
            "session_id": req.session_id,
            "masked_query": masked_query,
            "route_used": result["route_used"],
            "guardrail_triggered": result["guardrail_triggered"],
            "guardrails_fired": result.get("guardrails_fired", []),
            "latency_ms": elapsed_ms,
        }
    )
    return AskResponse(trace_id=trace_id, **result)


@app.post("/add-document", response_model=AddDocResponse)
def add_document_endpoint(req: AddDocRequest) -> AddDocResponse:
    trace_id = str(uuid.uuid4())
    t0 = time.perf_counter()
    masked_text, _ = mask_pii(req.text)

    chunks_added = rag_engine.add_document(doc_id=req.doc_id, text=masked_text)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

    write_jsonl_log(
        {
            "trace_id": trace_id,
            "endpoint": "/add-document",
            "doc_id": req.doc_id,
            "chunks_indexed": chunks_added,
            "latency_ms": elapsed_ms,
        }
    )
    return AddDocResponse(trace_id=trace_id, doc_id=req.doc_id, chunks_indexed=chunks_added)