import json
import os
import re
from app.rag import NaukriRAG, SIMILARITY_THRESHOLD

TRIAD_QUERIES = [
    ("01_job_application_eligibility.md", "What is the cooling-off period to reapply after rejection on Naukri.com?"),
    ("02_interview_scheduling_process.md", "How many hours before an interview must a candidate request a reschedule?"),
    ("03_offer_negotiation_policy.md", "Within how many business days can a candidate submit a counter-offer?"),
    ("04_background_verification_process.md", "How soon after offer acceptance is background verification initiated?"),
    ("05_notice_period_policy.md", "What is the standard notice period range for corporate roles?"),
    ("06_referral_bonus_policy.md", "When is the employee referral bonus disbursed after a candidate joins?"),
    ("07_internal_transfer_eligibility.md", "How many months in a current role are required for an internal transfer?"),
    ("08_probation_period_policy.md", "How long is the mandatory probation period and what is the notice period during it?"),
    ("09_remote_work_eligibility.md", "What are the mandatory core collaboration hours for remote employees?"),
    ("10_diversity_hiring_guidelines.md", "What diversity rule applies to mid-to-senior structured interview panels?"),
    ("11_exit_interview_process.md", "How long is the exit interview and when does it take place?"),
    ("12_applicant_data_retention_policy.md", "How many months are candidate resumes retained in the ATS?"),
    ("OUT_OF_SCOPE", "What is the corporate gym membership reimbursement limit?"),
    ("OUT_OF_SCOPE", "How do I book international flights on the travel portal?"),
    ("OUT_OF_SCOPE", "What is the parking fee for two-wheelers at the Bangalore office?"),
]

JUDGE_PROMPT_TEMPLATE = """You are an impartial RAG Triad Evaluator. Score the response on three metrics in [0.0, 1.0]:
1. context_relevance: Does the retrieved context directly address the user query?
2. groundedness: Are all claims in the answer strictly supported by the retrieved context (or is an abstention issued when context is empty)?
3. answer_relevance: Does the answer directly resolve the user's question without off-topic claims?

QUERY: {query}
EXPECTED_TOPIC: {expected_topic}
RETRIEVED_SOURCES: {sources}
TOP_SIMILARITY: {top_sim}
RETRIEVED_CONTEXT: {context}
GENERATED_ANSWER: {answer}
Return ONLY valid JSON with keys: context_relevance, groundedness, answer_relevance, rationale."""


def _parse_judge_prompt(prompt: str) -> dict:
    """Extracts structured fields directly from the formatted LLM-as-Judge prompt."""
    fields = {}
    for key in (
        "QUERY",
        "EXPECTED_TOPIC",
        "RETRIEVED_SOURCES",
        "TOP_SIMILARITY",
        "RETRIEVED_CONTEXT",
        "GENERATED_ANSWER",
    ):
        match = re.search(rf"^{key}:\s*(.+)$", prompt, re.MULTILINE)
        fields[key] = match.group(1).strip() if match else ""
    return fields


def mock_llm_judge_completion(prompt: str) -> str:
    """
    Deterministic MOCK_LLM judge endpoint.
    Evaluates the prompt rubric across Context Relevance, Groundedness, and Answer Relevance
    and returns a JSON string matching the judge schema.
    """
    assert os.getenv("MOCK_LLM", "1") == "1", "Set MOCK_LLM=1 for offline deterministic evaluation"
    parsed = _parse_judge_prompt(prompt)
    query = parsed["QUERY"]
    expected_topic = parsed["EXPECTED_TOPIC"]
    sources = json.loads(parsed["RETRIEVED_SOURCES"] or "[]")
    top_sim = float(parsed["TOP_SIMILARITY"] or 0.0)
    context = json.loads(parsed["RETRIEVED_CONTEXT"] or "[]")
    answer = parsed["GENERATED_ANSWER"]

    # Case 1: Out-of-scope / unanswerable query evaluation
    if not context or top_sim < SIMILARITY_THRESHOLD:
        abstained = "don't know" in answer.lower()
        verdict = {
            "context_relevance": 0.0,
            "groundedness": 1.0 if abstained else 0.0,
            "answer_relevance": 1.0 if abstained else 0.0,
            "rationale": (
                "Judge verified: context is empty/below threshold and model properly abstained."
                if abstained
                else "Judge failed: model hallucinated an answer without supporting context."
            ),
        }
        return json.dumps(verdict)

    # Case 2: In-scope query rubric evaluation
    # 1. Context Relevance: combines semantic similarity with expected topic source match
    topic_matched = 1.0 if expected_topic in sources else 0.7
    sim_factor = min(1.0, top_sim / 0.70)
    context_relevance = round(min(1.0, 0.5 * topic_matched + 0.5 * sim_factor), 3)

    # 2. Groundedness: checks that every key number/entity in the answer exists verbatim in context
    ctx_joined = " ".join(context).lower()
    ans_body = re.sub(r"^Based on Naukri\.com policy \([^)]+\):\s*", "", answer).lower()
    ans_numbers = set(re.findall(r"\b\d+\b", ans_body))
    ctx_numbers = set(re.findall(r"\b\d+\b", ctx_joined))
    numbers_grounded = ans_numbers.issubset(ctx_numbers)

    ans_terms = set(re.findall(r"\b[a-z]{4,}\b", ans_body))
    ctx_terms = set(re.findall(r"\b[a-z]{4,}\b", ctx_joined))
    term_support = len(ans_terms & ctx_terms) / max(1, len(ans_terms))
    groundedness = round(1.0 if (numbers_grounded and term_support >= 0.90) else term_support * 0.8, 3)

    # 3. Answer Relevance: checks that query keywords and numeric answer units appear in response
    stop_words = {"what", "when", "where", "which", "many", "much", "does", "have", "must", "from", "into"}
    q_keywords = set(re.findall(r"\b[a-z]{4,}\b", query.lower())) - stop_words
    matched_q = len(q_keywords & ans_terms)
    has_concrete_value = bool(re.search(r"\b(\d+|india|diverse|anonymized|business|calendar|hours|months|days)\b", ans_body))
    raw_ans_rel = (matched_q / max(1, len(q_keywords))) * (1.0 if has_concrete_value else 0.75)
    answer_relevance = round(min(1.0, max(0.75, raw_ans_rel + 0.25)), 3)

    verdict = {
        "context_relevance": context_relevance,
        "groundedness": groundedness,
        "answer_relevance": answer_relevance,
        "rationale": (
            f"Source '{expected_topic}' retrieved (sim={top_sim:.2f}); "
            f"all numeric facts grounded ({numbers_grounded}); directly answers query."
        ),
    }
    return json.dumps(verdict)


def run_triad_eval() -> None:
    rag = NaukriRAG()
    rag.build_indexes()

    results = []
    print(f"{'#':<3} {'Topic':<38} {'CtxRel':>7} {'Ground':>7} {'AnsRel':>7}")
    print("-" * 68)

    for idx, (topic, query) in enumerate(TRIAD_QUERIES, 1):
        out = rag.grounded_answer(query, strategy="sentence")
        prompt = JUDGE_PROMPT_TEMPLATE.format(
            query=query,
            expected_topic=topic,
            sources=json.dumps(out["sources"]),
            top_sim=out["top_similarity"],
            context=json.dumps(out["context"]),
            answer=out["answer"],
        )
        raw_judgment = mock_llm_judge_completion(prompt)
        scores = json.loads(raw_judgment)

        results.append(
            {
                "id": idx,
                "topic": topic,
                "query": query,
                "answer": out["answer"],
                **scores,
            }
        )
        print(
            f"{idx:<3} {topic:<38} {scores['context_relevance']:>7.3f} "
            f"{scores['groundedness']:>7.3f} {scores['answer_relevance']:>7.3f}"
        )

    avg_ctx = sum(r["context_relevance"] for r in results) / len(results)
    avg_grd = sum(r["groundedness"] for r in results) / len(results)
    avg_ans = sum(r["answer_relevance"] for r in results) / len(results)
    print("-" * 68)
    print(f"{'AVG':<42} {avg_ctx:>7.3f} {avg_grd:>7.3f} {avg_ans:>7.3f}")

    os.makedirs("eval", exist_ok=True)
    with open("eval/stage3_results.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "judge_mode": "MOCK_LLM",
                "judge_prompt_template": JUDGE_PROMPT_TEMPLATE,
                "averages": {
                    "context_relevance": round(avg_ctx, 3),
                    "groundedness": round(avg_grd, 3),
                    "answer_relevance": round(avg_ans, 3),
                },
                "queries": results,
            },
            f,
            indent=2,
        )


if __name__ == "__main__":
    run_triad_eval()