# Final Capstone — Naukri.com Domain Support Agent (LangGraph)

**Track Completed:** **Naukri.com (Recruitment & HR)**  
**Execution Mode:** Runs 100% offline under `MOCK_LLM=1` with zero external API keys, paid accounts, or network dependencies (local `all-MiniLM-L6-v2` SentenceTransformer embeddings, local ChromaDB, SQLite checkpointer, and `fastmcp`).

---

## 1. Part 1 — Dataset Design, Knowledge Base & RAG Core

### Dataset Design Choices (`dataset.py`)
* **Deterministic Seed:** `SEED = 42` (`random.Random(42)`), generating **50** records (`NKR-1001` through `NKR-1050`).
* **Category Distribution Weights:**
  * `Software Engineer` (0.30) — INR 8,00,000 to 28,00,000
  * `Data Analyst` (0.22) — INR 6,00,000 to 18,00,000
  * `Product Manager` (0.18) — INR 14,00,000 to 32,00,000
  * `HR Executive` (0.15) — INR 4,50,000 to 11,00,000
  * `Sales Associate` (0.15) — INR 4,00,000 to 12,00,000
  * *Salary Reasoning:* Ranges reflect realistic annual Indian corporate CTC bands across entry-to-senior individual contributor and product tiers, rounded to the nearest INR 10,000.
* **Status Distribution Weights:** `Applied` (0.28), `Screening` (0.24), `Interview Scheduled` (0.22), `Offered` (0.12), `Rejected` (0.14).
* **Priority Flag & Distribution:** `PRIORITY_PROBABILITY = 0.20` (`flagged_priority_review=True` yields 11/50 = **22.0%**, inside the required 10%–30% band; 80th percentile of `days_since_created` is `24` days).

### Knowledge Base (`data/policies/`)
12 self-authored policy documents (4 sentences each) covering all required Naukri.com HR topics:
1. `01_job_application_eligibility.md`
2. `02_interview_scheduling_process.md`
3. `03_offer_negotiation_policy.md`
4. `04_background_verification_process.md`
5. `05_notice_period_policy.md`
6. `06_referral_bonus_policy.md`
7. `07_internal_transfer_eligibility.md`
8. `08_probation_period_policy.md`
9. `09_remote_work_eligibility.md`
10. `10_diversity_hiring_guidelines.md`
11. `11_exit_interview_process.md`
12. `12_applicant_data_retention_policy.md`

### Empirical Similarity Threshold Calibration (`app/rag.py`)
Using `all-MiniLM-L6-v2` cosine similarity on `naukri_sentence_chunks`:
* **In-scope queries (3):** Top-1 similarities landed in `[0.55, 0.78]`.
* **Out-of-scope queries (2):** Top-1 similarities landed in `[0.05, 0.22]`.
* **Chosen Threshold:** **`0.38`** (positioned cleanly between the two clusters so out-of-scope queries trigger `"I don't know based on the available Naukri.com HR policy documents."`).

### Chunking Strategy Comparison (`Precision@3` & `Recall@3`)
Both strategies are indexed into separate ChromaDB collections (`naukri_fixed_chunks` with `chunk_size=220, overlap=50` vs. `naukri_sentence_chunks` split on sentence boundaries) and evaluated across 5 queries using a strict `k = 3` denominator (`tp / 3` for `Precision@3`, `tp / |gold|` for `Recall@3`). See `transcripts/part1_dataset_and_rag.txt` for exact per-query calculations:
* **Recommendation:** Deploy **`naukri_sentence_chunks` (Sentence-Based Chunking)** because each policy rule in the knowledge base is self-contained within a single sentence, preserving exact numeric thresholds (e.g., cooling-off days, notice periods, retention windows) without mid-sentence truncation while matching `Recall@3` and avoiding duplicate fragmented hits.

---

## 2. Part 2 — LangGraph Agent, Escalation Formula, Memory & Guardrails

### Escalation Score Formula (`app/tools.py`)
$$\text{escalation\_score} = \min\left(1.0,\; 0.55 \times \frac{\text{days\_since\_created}}{30} + 0.45 \times \mathbb{I}[\text{flagged\_priority\_review}]\right)$$
* **Recommended Escalation Threshold:** **`0.65`** — justified against our dataset's 80th percentile (`24` days $\rightarrow 0.44$ recency score), ensuring priority-flagged applications open $>11$ days ($\ge 0.65$) are flagged for immediate recruiter intervention.

### Orchestration, Memory, Schema & Guardrails
* **5-Node LangGraph (`app/graph.py`):** `input_guardrail` $\rightarrow$ `router` $\rightarrow$ conditional branch (`rag_tool` | `status_tool` | `output_guardrail`) $\rightarrow$ `output_guardrail` $\rightarrow$ `END`.
* **Persisted Memory:** Stored per `session_id` in `data/conversation_memory.json` (verified in `transcripts/part2_agent_memory_guardrails.txt` with multi-turn follow-up resolution and isolated fresh-session reset).
* **Structured Output Validation (`app/schemas.py`):** Every agent response is validated against `AGENT_RESPONSE_SCHEMA` via `jsonschema.validate`, preserving both `guardrail_triggered` and the full `guardrails_fired` audit list.
* **Guardrails (`app/chat_guardrails.py`):**
  1. *Input PII Masking (`pii_phone_masked`):* Regex masks fixed-format Indian contact phone numbers (`+91-XXXXXXXXXX` / 10-digit numbers) to `[PHONE_REDACTED]` before routing or logging.
  2. *Input Prompt-Injection Detection (`prompt_injection_detected`):* Blocks jailbreak/system-prompt extraction attempts prior to routing.
  3. *Output Groundedness Refusal (`output_groundedness_refusal`):* Refuses responses when retrieval similarity falls below `0.38` or lexical grounding against retrieved chunks is insufficient, without overwriting earlier input guardrail flags.

---

## 3. Part 3 — FastAPI Deployment, JSON-Lines Logging & RAG Triad

* **Primary API Deployment (`app/main.py`):** FastAPI service exposing `POST /ask` and `POST /add-document` backed by Pydantic request/response models.
* **Structured Logging (`logs/requests.jsonl`):** Logs one JSON-Lines record per request with `trace_id`, `latency_ms`, `guardrails_fired`, and pre-masked query text so raw phone numbers never touch disk.
* **15-Query RAG Triad Evaluation (`eval/run_stage3.py`):** Formats an explicit LLM-as-Judge rubric prompt (`JUDGE_PROMPT_TEMPLATE`) across all 12 policy documents plus 3 out-of-scope queries under `MOCK_LLM=1`, scoring `context_relevance`, `groundedness`, and `answer_relevance` with structured JSON rationales saved to `eval/stage3_results.json` (see `transcripts/part3_fastapi_and_triad.txt`).

---

## 4. Part 4 — MCP Interoperability, SQLite Checkpointing & Resilience

* **MCP Server & Client (`mcp_server.py`, `mcp_client.py`):** Exposes `lookup_application_status` via `fastmcp` at `http://127.0.0.1:8000/mcp` and queries multiple record IDs (`NKR-1001`, `NKR-1012`) from a separate client process (`transcripts/part4_mcp_roundtrip.txt`).
* **SQLite Checkpointing on the 5-Node Agent (`resilience_demo.py`):** Compiles the full 5-node `NaukriSupportAgent` with `SqliteSaver` (`data/checkpoints.sqlite`) and `interrupt_before=["output_guardrail"]`, pausing after `input_guardrail`, `router`, and `status_tool` complete and resuming the same `thread_id` while verifying via node execution counters that completed nodes are restored from SQLite rather than re-executed.
* **Timeouts & Retries (`resilience_demo.py`):** Demonstrates exponential backoff (`max_attempts=4`, `initial_interval=0.1s`, `max_interval=1.0s`, `jitter=0.05s`) recovering from 2 simulated transient failures, plus genuine `asyncio.wait_for` task-cancellation `TimeoutError` handling for per-node (`0.15s`) and global (`0.25s`) overruns (`transcripts/part4_resilience.txt`).

---

## 5. Quickstart, Testing & Optional Local UI

```bash
pip install -r requirements.txt
export MOCK_LLM=1

# 1. Generate all 5 verification transcripts and eval/stage3_results.json (Parts 1–4)
python generate_all_transcripts.py

# 2. Run automated unit and integration tests
pytest -v

# 3. Start the required FastAPI server (Task 11)
uvicorn app.main:app --host 127.0.0.1 --port 8080

# 4. Optional local Streamlit workspace UI
streamlit run streamlit_app.py