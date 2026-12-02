import json
import os
import time
import uuid
import pandas as pd
import streamlit as st

from dataset import JOB_APPLICATIONS, validate_and_report
from app.rag import NaukriRAG, load_policy_docs, SIMILARITY_THRESHOLD
from app.tools import check_job_application_status, ESCALATION_THRESHOLD
from app.graph import NaukriSupportAgent
from app.chat_guardrails import mask_pii
from app.pastel_ui import (
    PALETTE,
    inject_pastel_theme,
    render_hero_banner,
    render_kpi_card,
    status_badge_html,
    render_guide_tip,
)

st.set_page_config(
    page_title="Naukri.com AI Recruitment & Support Studio",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_pastel_theme()


@st.cache_resource
def init_backend():
    rag = NaukriRAG()
    if rag.sentence_col.count() == 0:
        rag.build_indexes()
    agent = NaukriSupportAgent(rag=rag)
    return rag, agent


rag_engine, agent = init_backend()
df_apps = pd.DataFrame(JOB_APPLICATIONS)
stats = validate_and_report(JOB_APPLICATIONS)

# ==============================================================================
# SIDEBAR NAVIGATION
# ==============================================================================
with st.sidebar:
    st.markdown(
        """
        <div style="background:#FFFFFF; border-radius:16px; padding:14px 16px; margin-bottom:14px;
                    border:1px solid rgba(64,51,79,0.08); box-shadow:0 4px 12px rgba(64,51,79,0.04);">
            <div style="font-weight:700; font-size:1.08rem; color:#40334F;">💼 Naukri AI Studio</div>
            <div style="font-size:0.80rem; color:#817989; margin-top:2px;">Recruitment & Policy Support</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page = st.radio(
        "Navigation",
        [
            "🏠 Workspace Overview",
            "📋 Applications & Escalation",
            "💬 AI Support Assistant",
            "📚 Policy Knowledge Base",
            "🛡️ Guardrails, Eval & Logs",
        ],
        label_visibility="collapsed",
    )

    st.divider()
    session_id = st.text_input("Active Session ID", value="naukri-studio-1")
    if st.button("🔄 Reset Chat Session", use_container_width=True):
        st.session_state["chat_history"] = []
        st.rerun()

    st.divider()
    st.markdown(
        """
        <div style="background:#E9E1FF; border-radius:14px; padding:12px 14px; font-size:0.82rem; color:#302C38;">
            <strong>🤖 Offline Determinism</strong><br/>
            Running with <code>MOCK_LLM=1</code>, dual ChromaDB collections, and 5-node LangGraph guardrails.
        </div>
        """,
        unsafe_allow_html=True,
    )

# ==============================================================================
# PAGE 1: WORKSPACE OVERVIEW (DASHBOARD)
# ==============================================================================
if page == "🏠 Workspace Overview":
    render_hero_banner(
        "Welcome back to Naukri.com AI Recruitment Support",
        "Your workspace is ready — inspect live application queues, test grounded HR policies, and monitor escalation risks.",
    )

    shortlisted_count = int(
        df_apps["status"].str.lower().isin(["interview_scheduled", "offer_extended"]).sum()
    )
    flagged_count = int(df_apps["flagged_priority_review"].sum())
    policy_count = len(load_policy_docs())

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card(
            "Total Applications",
            str(stats["total"]),
            "Seeded deterministic cohort (seed=42)",
            PALETTE["lavender"],
        )
    with k2:
        render_kpi_card(
            "Shortlisted Candidates",
            str(shortlisted_count),
            "Ready for interview or offer workflows",
            PALETTE["mint"],
        )
    with k3:
        render_kpi_card(
            "Priority Review Flagged",
            f"{flagged_count} ({stats['flagged_pct']}%)",
            f"80th percentile age: {stats['p80_days']} days",
            PALETTE["peach"],
        )
    with k4:
        render_kpi_card(
            "Indexed HR Policies",
            str(policy_count),
            f"Dual ChromaDB collections (τ = {SIMILARITY_THRESHOLD})",
            PALETTE["butter"],
        )

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown("#### 📊 Applications by Role Category")
        st.bar_chart(df_apps["category"].value_counts(), color="#40334F")
    with c_right:
        st.markdown("#### 🧭 Pipeline Distribution by Status")
        st.bar_chart(df_apps["status"].value_counts(), color="#8B6F9E")

    st.markdown("#### 📥 Export Cohort Data")
    csv_bytes = df_apps.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Job Applications CSV",
        data=csv_bytes,
        file_name="naukri_job_applications.csv",
        mime="text/csv",
    )

# ==============================================================================
# PAGE 2: APPLICATIONS & ESCALATION REVIEW
# ==============================================================================
elif page == "📋 Applications & Escalation":
    render_hero_banner(
        "Candidate Applications & Priority Escalation",
        "Filter records from dataset.py and compute weighted escalation scores using check_job_application_status.",
    )
    render_guide_tip(
        f"💡 <strong>Escalation Rule:</strong> Records scoring ≥ <code>{ESCALATION_THRESHOLD}</code> "
        f"(combining age, salary band, priority flag, and status weight) are flagged for human review."
    )

    f1, f2, f3 = st.columns([2, 1, 1])
    search_q = f1.text_input("Search by Record ID or Category", placeholder="e.g. NKR-1005 or Engineering")
    status_filter = f2.selectbox("Filter Status", ["All"] + sorted(df_apps["status"].unique().tolist()))
    priority_only = f3.checkbox("Priority Flagged Only", value=False)

    filtered = df_apps.copy()
    if search_q.strip():
        q_low = search_q.strip().lower()
        filtered = filtered[
            filtered["record_id"].str.lower().str.contains(q_low)
            | filtered["category"].str.lower().str.contains(q_low)
        ]
    if status_filter != "All":
        filtered = filtered[filtered["status"] == status_filter]
    if priority_only:
        filtered = filtered[filtered["flagged_priority_review"] == True]  # noqa: E712

    if filtered.empty:
        st.info("🌸 No matching application records found. Try clearing one of your filters!")
    else:
        left_col, right_col = st.columns([3, 2])
        with left_col:
            st.markdown(f"Showing **{len(filtered)}** application records")
            for _, row in filtered.head(15).iterrows():
                badge = status_badge_html(row["status"])
                prio_tag = (
                    '<span class="pill-badge" style="background:#FFDCCB; color:#6B2D0F;">⚡ Priority Flag</span>'
                    if row["flagged_priority_review"]
                    else ""
                )
                st.markdown(
                    f"""
                    <div class="app-card">
                        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                            <span style="font-weight:700; font-size:1.02rem; color:#40334F;">{row['record_id']} • {row['category']}</span>
                            <div>{badge} {prio_tag}</div>
                        </div>
                        <div>
                            <span class="tag-chip">💰 ₹{int(row['expected_salary_inr']):,}</span>
                            <span class="tag-chip">⏳ {int(row['days_since_created'])} days old</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with right_col:
            st.markdown("#### 🔍 Live Escalation Inspector")
            selected_id = st.selectbox("Select Record ID to Inspect", filtered["record_id"].tolist())
            lookup = check_job_application_status(selected_id)
            if lookup["found"]:
                card_bg = PALETTE["pink"] if lookup["recommend_escalation"] else PALETTE["mint"]
                render_kpi_card(
                    f"Escalation Score ({lookup['record_id']})",
                    f"{lookup['escalation_score']:.3f}",
                    "Recommend Escalation: YES" if lookup["recommend_escalation"] else "Within Normal SLA",
                    card_bg,
                )
                st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
                st.json(lookup)

                reviewer_note = st.text_area("Human Reviewer Decision Note", placeholder="Add explicit audit note...")
                b_approve, b_escalate = st.columns(2)
                if b_approve.button("✅ Confirm SLA OK", use_container_width=True):
                    st.success(f"Recorded human confirmation for {selected_id}.")
                if b_escalate.button("🚨 Escalate to HR Lead", use_container_width=True):
                    st.warning(f"Escalated {selected_id} for human review. Note: {reviewer_note or 'None'}")

# ==============================================================================
# PAGE 3: AI SUPPORT ASSISTANT (REAL-TIME STREAMING + GUARDRAILS)
# ==============================================================================
elif page == "💬 AI Support Assistant":
    render_hero_banner(
        "Naukri.com Evidence-Backed Support Assistant",
        "Ask HR policy questions or look up application status IDs — protected by PII masking, injection detection, and groundedness checks.",
    )

    p1, p2, p3, p4 = st.columns(4)
    quick_q = None
    if p1.button("📘 Probation Policy", use_container_width=True):
        quick_q = "How long is the mandatory probation period and what is the notice period during it?"
    if p2.button("🔎 Lookup NKR-1005", use_container_width=True):
        quick_q = "Check status and escalation score for application NKR-1005"
    if p3.button("🛡️ Test PII Masking", use_container_width=True):
        quick_q = "My number is +91-9876543210, what is the referral bonus policy?"
    if p4.button("🚫 Test Out-of-Scope", use_container_width=True):
        quick_q = "What is the reimbursement limit for international flights?"

    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

    def render_response_badges(m: dict) -> None:
        c1, c2, c3, c4 = st.columns(4)
        c1.caption(f"**Route:** `{m['route_used']}`")
        c2.caption(f"**Grounded:** `{m['grounded']}`")
        c3.caption(f"**Guardrails:** `{m['guardrail_triggered'] or 'None'}`")
        c4.caption(f"**Escalation:** `{m['escalation_score'] if m['escalation_score'] is not None else 'N/A'}`")
        if m.get("sources"):
            st.caption(f"📄 **Cited Policy Sources:** `{', '.join(m['sources'])}`")

    for msg in st.session_state["chat_history"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "meta" in msg:
                render_response_badges(msg["meta"])

    typed_q = st.chat_input("Ask a Naukri policy question or enter an ID (e.g., NKR-1008)...")
    active_q = quick_q or typed_q

    if active_q:
        st.session_state["chat_history"].append({"role": "user", "content": active_q})
        with st.chat_message("user"):
            st.markdown(active_q)

        with st.chat_message("assistant"):
            with st.spinner("Running 5-node LangGraph agent..."):
                t0 = time.perf_counter()
                response = agent.ask(query=active_q, session_id=session_id)
                latency_ms = round((time.perf_counter() - t0) * 1000, 2)

            def stream_tokens(text: str):
                for tok in text.split(" "):
                    yield tok + " "
                    time.sleep(0.015)

            st.write_stream(stream_tokens(response["answer"]))
            render_response_badges(response)

        st.session_state["chat_history"].append(
            {"role": "assistant", "content": response["answer"], "meta": response}
        )

        os.makedirs("logs", exist_ok=True)
        masked_q, _ = mask_pii(active_q)
        with open("logs/requests.jsonl", "a", encoding="utf-8") as lf:
            lf.write(
                json.dumps(
                    {
                        "trace_id": str(uuid.uuid4()),
                        "endpoint": "streamlit_chat",
                        "session_id": session_id,
                        "masked_query": masked_q,
                        "route_used": response["route_used"],
                        "guardrail_triggered": response["guardrail_triggered"],
                        "guardrails_fired": response.get("guardrails_fired", []),
                        "latency_ms": latency_ms,
                    }
                )
                + "\n"
            )

# ==============================================================================
# PAGE 4: POLICY KNOWLEDGE BASE & DUAL-COLLECTION RAG
# ==============================================================================
elif page == "📚 Policy Knowledge Base":
    render_hero_banner(
        "Dual-Collection ChromaDB Knowledge Base",
        "Compare sentence-level vs. fixed-size chunk retrieval and dynamically index new HR policy documents.",
    )

    col_search, col_add = st.columns([2, 1])
    with col_search:
        query_txt = st.text_input(
            "Test Semantic Policy Retrieval",
            value="What is the cooling-off period to reapply after rejection?",
        )
        strat = st.radio("ChromaDB Collection Strategy", ["sentence", "fixed"], horizontal=True)
        if query_txt.strip():
            hits = rag_engine.retrieve(query_txt, strategy=strat, top_k=3)
            for h in hits:
                passed = h["similarity"] >= SIMILARITY_THRESHOLD
                badge_bg = PALETTE["mint"] if passed else PALETTE["pink"]
                st.markdown(
                    f"""
                    <div class="app-card">
                        <div style="display:flex; justify-content:space-between; margin-bottom:6px;">
                            <strong>📄 {h['doc_id']}</strong>
                            <span class="pill-badge" style="background:{badge_bg};">
                                Cosine Sim: {h['similarity']:.4f} ({'Above τ' if passed else 'Below τ'})
                            </span>
                        </div>
                        <div style="font-size:0.90rem; color:#302C38;">{h['text']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with col_add:
        st.markdown("#### ➕ Index New HR Policy")
        new_id = st.text_input("Document Filename", placeholder="13_relocation_policy.md")
        new_body = st.text_area("Policy Content (2–5 sentences)", height=150)
        if st.button("✨ Add to Both Collections", use_container_width=True):
            if new_id.strip() and len(new_body.strip()) >= 10:
                chunks = rag_engine.add_document(new_id.strip(), new_body.strip())
                st.success(f"Indexed {chunks} chunks into `sentence` & `fixed` collections!")
            else:
                st.warning("Provide a filename and at least 10 characters.")

    st.divider()
    st.markdown("#### 📂 Active Policy Documents (`data/policies/`)")
    for doc in load_policy_docs():
        with st.expander(f"📄 {doc['doc_id']}"):
            st.write(doc["text"])

# ==============================================================================
# PAGE 5: GUARDRAILS, RAG TRIAD EVAL & LOGS
# ==============================================================================
elif page == "🛡️ Guardrails, Eval & Logs":
    render_hero_banner(
        "RAG Triad Evaluation, Checkpoints & Structured Logs",
        "Inspect offline MOCK_LLM Triad metrics (eval/stage3_results.json) and PII-masked JSONL request logs.",
    )

    eval_path = "eval/stage3_results.json"
    if os.path.exists(eval_path):
        with open(eval_path, "r", encoding="utf-8") as ef:
            eval_data = json.load(ef)
        avgs = eval_data.get("averages", {})
        e1, e2, e3 = st.columns(3)
        with e1:
            render_kpi_card("Context Relevance", f"{avgs.get('context_relevance', 0):.3f}", "15-query benchmark", PALETTE["lavender"])
        with e2:
            render_kpi_card("Groundedness", f"{avgs.get('groundedness', 0):.3f}", "Strict context support", PALETTE["mint"])
        with e3:
            render_kpi_card("Answer Relevance", f"{avgs.get('answer_relevance', 0):.3f}", "Including OOS abstentions", PALETTE["butter"])

        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
        st.dataframe(pd.DataFrame(eval_data.get("queries", [])), use_container_width=True)
    else:
        st.info("Run `python generate_all_transcripts.py` to populate `eval/stage3_results.json`.")

    st.divider()
    st.markdown("#### 📜 Live Masked Request Logs (`logs/requests.jsonl`)")
    log_path = "logs/requests.jsonl"
    if os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8") as lf:
            rows = [json.loads(line) for line in lf if line.strip()]
        st.dataframe(pd.DataFrame(rows[::-1]), use_container_width=True)
    else:
        st.info("No requests logged yet. Send a message in **💬 AI Support Assistant** to see live logs.")