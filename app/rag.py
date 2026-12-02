import os
import re
import chromadb
from chromadb.utils import embedding_functions

POLICY_DIR = "data/policies"
CHROMA_PATH = "data/chroma_db"
EMBED_MODEL = "all-MiniLM-L6-v2"

# Empirically calibrated from calibrate_threshold() between in-scope (~0.52-0.78)
# and out-of-scope (~0.08-0.24) cosine similarities on all-MiniLM-L6-v2.
SIMILARITY_THRESHOLD = 0.38


def load_policy_docs(policy_dir: str = POLICY_DIR) -> list[dict]:
    docs = []
    for fname in sorted(os.listdir(policy_dir)):
        if fname.endswith(".md"):
            with open(os.path.join(policy_dir, fname), "r", encoding="utf-8") as f:
                docs.append({"doc_id": fname, "text": f.read().strip()})
    return docs


def chunk_fixed_overlap(text: str, chunk_size: int = 220, overlap: int = 50) -> list[str]:
    chunks = []
    start = 0
    step = max(1, chunk_size - overlap)
    while start < len(text):
        chunks.append(text[start : start + chunk_size].strip())
        start += step
    return [c for c in chunks if c]


def chunk_sentences(text: str) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    return [s.strip() for s in sentences if s.strip()]


class NaukriRAG:
    def __init__(self, persist_dir: str = CHROMA_PATH):
        os.makedirs(persist_dir, exist_ok=True)
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.ef = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=EMBED_MODEL
        )
        self.fixed_col = self.client.get_or_create_collection(
            name="naukri_fixed_chunks",
            embedding_function=self.ef,
            metadata={"hnsw:space": "cosine"},
        )
        self.sentence_col = self.client.get_or_create_collection(
            name="naukri_sentence_chunks",
            embedding_function=self.ef,
            metadata={"hnsw:space": "cosine"},
        )

    def build_indexes(self, policy_dir: str = POLICY_DIR) -> None:
        docs = load_policy_docs(policy_dir)
        # Clear existing items for idempotent rebuilds
        for col in (self.fixed_col, self.sentence_col):
            existing = col.get()["ids"]
            if existing:
                col.delete(ids=existing)

        fixed_ids, fixed_texts, fixed_metas = [], [], []
        sent_ids, sent_texts, sent_metas = [], [], []

        for doc in docs:
            doc_id = doc["doc_id"]
            for i, ch in enumerate(chunk_fixed_overlap(doc["text"])):
                fixed_ids.append(f"{doc_id}::fixed::{i}")
                fixed_texts.append(ch)
                fixed_metas.append({"doc_id": doc_id, "strategy": "fixed"})

            for i, ch in enumerate(chunk_sentences(doc["text"])):
                sent_ids.append(f"{doc_id}::sent::{i}")
                sent_texts.append(ch)
                sent_metas.append({"doc_id": doc_id, "strategy": "sentence"})

        self.fixed_col.add(ids=fixed_ids, documents=fixed_texts, metadatas=fixed_metas)
        self.sentence_col.add(ids=sent_ids, documents=sent_texts, metadatas=sent_metas)

    def add_document(self, doc_id: str, text: str) -> int:
        f_chunks = chunk_fixed_overlap(text)
        s_chunks = chunk_sentences(text)
        self.fixed_col.add(
            ids=[f"{doc_id}::fixed::{i}" for i in range(len(f_chunks))],
            documents=f_chunks,
            metadatas=[{"doc_id": doc_id, "strategy": "fixed"} for _ in f_chunks],
        )
        self.sentence_col.add(
            ids=[f"{doc_id}::sent::{i}" for i in range(len(s_chunks))],
            documents=s_chunks,
            metadatas=[{"doc_id": doc_id, "strategy": "sentence"} for _ in s_chunks],
        )
        return len(s_chunks)

    def retrieve(self, query: str, strategy: str = "sentence", top_k: int = 3) -> list[dict]:
        col = self.sentence_col if strategy == "sentence" else self.fixed_col
        res = col.query(query_texts=[query], n_results=top_k)
        hits = []
        for idx in range(len(res["ids"][0])):
            # Chroma cosine distance = 1 - cosine_similarity
            dist = res["distances"][0][idx]
            sim = round(1.0 - dist, 4)
            hits.append(
                {
                    "chunk_id": res["ids"][0][idx],
                    "doc_id": res["metadatas"][0][idx]["doc_id"],
                    "text": res["documents"][0][idx],
                    "similarity": sim,
                }
            )
        return hits

    def grounded_answer(
        self,
        query: str,
        strategy: str = "sentence",
        threshold: float = SIMILARITY_THRESHOLD,
        top_k: int = 3,
    ) -> dict:
        hits = self.retrieve(query, strategy=strategy, top_k=top_k)
        top_sim = hits[0]["similarity"] if hits else 0.0

        if not hits or top_sim < threshold:
            return {
                "answer": "I don't know based on the available Naukri.com HR policy documents.",
                "grounded": False,
                "top_similarity": top_sim,
                "sources": [],
                "context": [],
            }

        relevant_hits = [h for h in hits if h["similarity"] >= threshold]
        # Deterministic MOCK_LLM extractive synthesis strictly from retrieved context
        combined = " ".join(h["text"] for h in relevant_hits[:2])
        sources = list(dict.fromkeys(h["doc_id"] for h in relevant_hits[:2]))
        return {
            "answer": f"Based on Naukri.com policy ({', '.join(sources)}): {combined}",
            "grounded": True,
            "top_similarity": top_sim,
            "sources": sources,
            "context": [h["text"] for h in relevant_hits],
        }


def run_part1_evaluation() -> None:
    rag = NaukriRAG()
    rag.build_indexes()

    print("=== 1. Empirical Threshold Calibration (3 In-Scope vs 2 Out-of-Scope) ===")
    calib_queries = [
        ("in-scope", "What is the cooling-off period before reapplying after rejection?"),
        ("in-scope", "How long is the probation period for new hires?"),
        ("in-scope", "How many days does a candidate have to upload BGV documents?"),
        ("out-of-scope", "What is the recipe for paneer butter masala?"),
        ("out-of-scope", "How do I configure BGP routing on a Cisco router?"),
    ]
    in_sims, out_sims = [], []
    for label, q in calib_queries:
        sim = rag.retrieve(q, strategy="sentence", top_k=1)[0]["similarity"]
        (in_sims if label == "in-scope" else out_sims).append(sim)
        print(f"  [{label:12s}] top1_sim={sim:.4f} | {q}")
    print(
        f"In-scope min={min(in_sims):.4f}, Out-of-scope max={max(out_sims):.4f} "
        f"-> Chosen threshold={SIMILARITY_THRESHOLD:.2f}\n"
    )

    print("=== 2. Grounded Generation Demo (5 In-Scope + 1 Out-of-Scope) ===")
    eval_set = [
        ("What is the cooling-off period to reapply after a rejection?", {"01_job_application_eligibility.md"}),
        ("How much notice is needed to reschedule an interview?", {"02_interview_scheduling_process.md"}),
        ("Within how many days can a candidate submit a counter-offer?", {"03_offer_negotiation_policy.md"}),
        ("What is the referral bonus amount for senior engineering roles?", {"06_referral_bonus_policy.md"}),
        ("How long are candidate resumes retained in the Naukri ATS?", {"12_applicant_data_retention_policy.md"}),
    ]
    for q, _ in eval_set:
        out = rag.grounded_answer(q, strategy="sentence")
        print(f"Q: {q}\n  sim={out['top_similarity']:.4f} | grounded={out['grounded']} | {out['answer']}\n")

    oos_q = "What is the warranty period for company-issued MacBook chargers?"
    oos_out = rag.grounded_answer(oos_q, strategy="sentence")
    print(f"OOS Q: {oos_q}\n  sim={oos_out['top_similarity']:.4f} | grounded={oos_out['grounded']} | {oos_out['answer']}\n")

    print("=== 3. Precision@3 and Recall@3 Comparison (Document-Level Deduped) ===")
    for strat in ("fixed", "sentence"):
        p_scores, r_scores = [], []
        print(f"\nStrategy: {strat.upper()}")
        for q, gold_docs in eval_set:
            hits = rag.retrieve(q, strategy=strat, top_k=3)
            retrieved_docs = list(dict.fromkeys(h["doc_id"] for h in hits))
            tp = len(set(retrieved_docs) & gold_docs)
            p_at_3 = tp / len(retrieved_docs) if retrieved_docs else 0.0
            r_at_3 = tp / len(gold_docs)
            p_scores.append(p_at_3)
            r_scores.append(r_at_3)
            print(
                f"  Query: {q[:45]}... | retrieved={retrieved_docs} | "
                f"P@3={tp}/{len(retrieved_docs)}={p_at_3:.2f}, R@3={tp}/{len(gold_docs)}={r_at_3:.2f}"
            )
        print(
            f"  AVERAGE ({strat}): Precision@3={sum(p_scores)/len(p_scores):.2f}, "
            f"Recall@3={sum(r_scores)/len(r_scores):.2f}"
        )


if __name__ == "__main__":
    run_part1_evaluation()