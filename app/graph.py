import json
import os
import re
from typing import TypedDict
from langgraph.graph import StateGraph, END

from app.rag import NaukriRAG, SIMILARITY_THRESHOLD
from app.tools import check_job_application_status
from app.chat_guardrails import (
    mask_pii,
    detect_prompt_injection,
    check_output_groundedness,
)
from app.schemas import validate_agent_response

MEMORY_FILE = "data/conversation_memory.json"
RECORD_ID_PATTERN = re.compile(r"\bNKR-\d{4}\b", re.IGNORECASE)


class AgentState(TypedDict):
    session_id: str
    raw_query: str
    sanitized_query: str
    history: list[dict]
    intent: str
    record_id: str | None
    retrieved_context: list[str]
    top_similarity: float
    sources: list[str]
    escalation_score: float | None
    draft_answer: str
    guardrails_fired: list[str]
    nodes_executed: list[str]
    final_response: dict


def load_memory(session_id: str, memory_path: str = MEMORY_FILE) -> list[dict]:
    if not os.path.exists(memory_path):
        return []
    with open(memory_path, "r", encoding="utf-8") as f:
        store = json.load(f)
    return store.get(session_id, [])


def save_memory(session_id: str, history: list[dict], memory_path: str = MEMORY_FILE) -> None:
    os.makedirs(os.path.dirname(memory_path), exist_ok=True)
    store = {}
    if os.path.exists(memory_path):
        with open(memory_path, "r", encoding="utf-8") as f:
            store = json.load(f)
    store[session_id] = history
    with open(memory_path, "w", encoding="utf-8") as f:
        json.dump(store, f, indent=2)


class NaukriSupportAgent:
    def __init__(
        self,
        rag: NaukriRAG | None = None,
        memory_path: str = MEMORY_FILE,
        checkpointer=None,
        interrupt_before: list[str] | None = None,
        node_hooks: dict | None = None,
    ):
        self.rag = rag or NaukriRAG()
        self.memory_path = memory_path
        self.node_hooks = node_hooks or {}
        self.graph = self._build_graph(
            checkpointer=checkpointer, interrupt_before=interrupt_before
        )

    def _record_node(self, state: AgentState, node_name: str) -> list[str]:
        if node_name in self.node_hooks:
            self.node_hooks[node_name]()
        executed = list(state.get("nodes_executed", []))
        executed.append(node_name)
        return executed

    def _input_guardrail_node(self, state: AgentState) -> dict:
        executed = self._record_node(state, "input_guardrail")
        masked_text, pii_found = mask_pii(state["raw_query"])
        fired = ["pii_phone_masked"] if pii_found else []

        if detect_prompt_injection(masked_text):
            fired.append("prompt_injection_detected")
            return {
                "sanitized_query": masked_text,
                "intent": "blocked",
                "guardrails_fired": fired,
                "nodes_executed": executed,
                "draft_answer": "Request blocked by security policy: prompt injection detected.",
            }
        return {
            "sanitized_query": masked_text,
            "guardrails_fired": fired,
            "nodes_executed": executed,
        }

    def _router_node(self, state: AgentState) -> dict:
        executed = self._record_node(state, "router")
        if state.get("intent") == "blocked":
            return {"intent": "blocked", "record_id": None, "nodes_executed": executed}

        query = state["sanitized_query"]
        match = RECORD_ID_PATTERN.search(query)
        if not match and state.get("history"):
            for turn in reversed(state["history"]):
                prev_match = RECORD_ID_PATTERN.search(turn.get("user", ""))
                if prev_match and any(
                    kw in query.lower()
                    for kw in ("status", "salary", "application", "escalation", "it", "that")
                ):
                    match = prev_match
                    break

        if match:
            return {
                "intent": "status_lookup",
                "record_id": match.group(0).upper(),
                "nodes_executed": executed,
            }
        return {"intent": "rag_policy", "record_id": None, "nodes_executed": executed}

    def _route_edge(self, state: AgentState) -> str:
        intent = state["intent"]
        if intent == "blocked":
            return "output_guardrail"
        if intent == "status_lookup":
            return "status_tool"
        return "rag_tool"

    def _rag_tool_node(self, state: AgentState) -> dict:
        executed = self._record_node(state, "rag_tool")
        res = self.rag.grounded_answer(state["sanitized_query"], strategy="sentence")
        return {
            "retrieved_context": res["context"],
            "top_similarity": res["top_similarity"],
            "sources": res["sources"],
            "escalation_score": None,
            "draft_answer": res["answer"],
            "nodes_executed": executed,
        }

    def _status_tool_node(self, state: AgentState) -> dict:
        executed = self._record_node(state, "status_tool")
        rec_id = state["record_id"] or ""
        info = check_job_application_status(rec_id)
        if not info["found"]:
            ans = f"No job application record found for {rec_id}."
            score = None
        else:
            ans = (
                f"Application {info['record_id']} ({info['category']}) is currently '{info['status']}', "
                f"expected salary INR {info['expected_salary_inr']:,}, created {info['days_since_created']} days ago, "
                f"escalation_score={info['escalation_score']} (recommend_escalation={info['recommend_escalation']})."
            )
            score = info["escalation_score"]
        return {
            "retrieved_context": [ans],
            "top_similarity": 1.0,
            "sources": ["dataset.py"],
            "escalation_score": score,
            "draft_answer": ans,
            "nodes_executed": executed,
        }

    def _output_guardrail_node(self, state: AgentState) -> dict:
        executed = self._record_node(state, "output_guardrail")
        intent = state["intent"]
        fired = list(state.get("guardrails_fired", []))

        if intent == "blocked":
            payload = {
                "answer": state["draft_answer"],
                "route_used": "guardrail_refusal",
                "grounded": False,
                "sources": [],
                "guardrail_triggered": fired[-1] if fired else None,
                "guardrails_fired": fired,
                "escalation_score": None,
            }
            return {
                "nodes_executed": executed,
                "final_response": validate_agent_response(payload),
            }

        is_ok, checked_answer = check_output_groundedness(
            answer=state["draft_answer"],
            context_chunks=state.get("retrieved_context", []),
            route_used=intent,
            top_similarity=state.get("top_similarity", 0.0),
            threshold=SIMILARITY_THRESHOLD,
        )
        if not is_ok:
            fired.append("output_groundedness_refusal")

        payload = {
            "answer": checked_answer,
            "route_used": intent,
            "grounded": is_ok,
            "sources": state.get("sources", []) if is_ok else [],
            "guardrail_triggered": ",".join(fired) if fired else None,
            "guardrails_fired": fired,
            "escalation_score": state.get("escalation_score"),
        }
        return {
            "guardrails_fired": fired,
            "nodes_executed": executed,
            "final_response": validate_agent_response(payload),
        }

    def _build_graph(self, checkpointer=None, interrupt_before: list[str] | None = None):
        wf = StateGraph(AgentState)
        wf.add_node("input_guardrail", self._input_guardrail_node)
        wf.add_node("router", self._router_node)
        wf.add_node("rag_tool", self._rag_tool_node)
        wf.add_node("status_tool", self._status_tool_node)
        wf.add_node("output_guardrail", self._output_guardrail_node)

        wf.set_entry_point("input_guardrail")
        wf.add_edge("input_guardrail", "router")
        wf.add_conditional_edges(
            "router",
            self._route_edge,
            {
                "rag_tool": "rag_tool",
                "status_tool": "status_tool",
                "output_guardrail": "output_guardrail",
            },
        )
        wf.add_edge("rag_tool", "output_guardrail")
        wf.add_edge("status_tool", "output_guardrail")
        wf.add_edge("output_guardrail", END)
        return wf.compile(checkpointer=checkpointer, interrupt_before=interrupt_before)

    def make_initial_state(self, query: str, session_id: str = "default") -> AgentState:
        return {
            "session_id": session_id,
            "raw_query": query,
            "sanitized_query": query,
            "history": load_memory(session_id, self.memory_path),
            "intent": "",
            "record_id": None,
            "retrieved_context": [],
            "top_similarity": 0.0,
            "sources": [],
            "escalation_score": None,
            "draft_answer": "",
            "guardrails_fired": [],
            "nodes_executed": [],
            "final_response": {},
        }

    def ask(self, query: str, session_id: str = "default", thread_id: str | None = None) -> dict:
        config = {"configurable": {"thread_id": thread_id}} if thread_id else None
        result = self.graph.invoke(self.make_initial_state(query, session_id), config=config)
        final = result["final_response"]
        history = load_memory(session_id, self.memory_path)
        history.append({"user": result["sanitized_query"], "assistant": final["answer"]})
        save_memory(session_id, history, self.memory_path)
        return final