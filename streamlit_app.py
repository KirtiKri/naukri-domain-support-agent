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
    esc,
    inject_pastel_theme,
    render_sidebar_brand,
    render_sidebar_status,
    render_hero_banner,
    render_guide_panel,
    render_section_header,
    render_kpi_card,
    status_badge_html,
    escalation_meter_html,
    similarity_meter_html,
    render_empty_state,
    render_chat_welcome,
)

st.set_page_config(
    page_title="Naukri AI Studio — Recruitment & Policy Workspace",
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
policy_docs = load_policy_docs()

# ==============================================================================
# SIDEBAR NAVIGATION
# ==============================================================================
with st.sidebar:
    render_sidebar_brand()

    page = st.radio(
        "Workspace Navigation",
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
    render_sidebar_status(policy_count=len(policy_docs), total_records=stats["total"])

# ==============================================================================
# PAGE 1: WORKSPACE OVERVIEW
# ==============================================================================
if page == "🏠 Workspace Overview":
    render_hero_banner(
        title="Welcome back to Naukri AI Studio",
        subtitle="Your recruitment workspace is ready — monitor candidate pipelines, inspect escalation scores, and test grounded HR policy retrieval.",
        eyebrow="RECRUITMENT OPERATIONS OVERVIEW",
        accent_bg=PALETTE["lavender"],
        variant="workspace",
    )
    render_guide_panel(
        "Your recruitment workspace is ready. Here's what's happening across your deterministic 50-application cohort today.",
        accent_bg=PALETTE["butter"],
        icon="🌤️",
    )

    active_pipeline = int(
        df_apps["status"]
        .str.lower()
        .isin(["interview scheduled", "interview_scheduled", "offered", "offer_extended", "shortlisted"])
        .sum()
    )
    flagged_count = int(df_apps["flagged_priority_review"].sum())

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card(
            "Total Applications",
            str(stats["total"]),
            "Deterministic cohort (seed=42)",
            PALETTE["lavender"],
            icon="📁",
        )
    with k2:
        render_kpi_card(
            "Interview & Offer Stage",
            str(active_pipeline),
            "Active late-stage candidates",
            PALETTE["mint"],
            icon="🌱",
        )
    with k3:
        render_kpi_card(
            "Priority Review Flagged",
            f"{flagged_count} ({stats['flagged_pct']}%)",
            f"80th percentile age: {stats['p80_days']} days",
            PALETTE["peach"],
            icon="⚡",
        )
    with k4:
        render_kpi_card(
            "Indexed HR Policies",
            str(len(policy_docs)),
            f"Dual ChromaDB (threshold τ = {SIMILARITY_THRESHOLD})",
            PALETTE["butter"],
            icon="📚",
        )

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    c_left, c_right = st.columns(2)
    with c_left:
        render_section_header("Applications by Role Category", "Distribution across 5 hiring tracks", icon="📊")
        st.bar_chart(df_apps["category"].value_counts(), color="#40334F")
    with c_right:
        render_section_header("Pipeline Distribution by Status", "Current stage breakdown", icon="🧭")
        st.bar_chart(df_apps["status"].value_counts(), color="#7D6296")

    render_section_header("Export Cohort Dataset", "Download full 50-record application table as CSV", icon="📥")
    st.download_button(
        label="⬇️ Download Job Applications CSV",
        data=df_apps.to_csv(index=False).encode("utf-8"),
        file_name="naukri_job_applications.csv",
        mime="text/csv",
    )

# ==============================================================================
# PAGE 2: APPLICATIONS & ESCALATION
# ==============================================================================
elif page == "📋 Applications & Escalation":
    render_hero_banner(
        title="Candidate Applications & Escalation Review",
        subtitle="Filter application records, inspect weighted SLA escalation scores, and record explicit human reviewer decisions.",
        eyebrow="RECRUITMENT OPERATIONS DESK",
        accent_bg=PALETTE["peach"],
        variant="workspace",
    )
    render_guide_panel(
        f"Tip: Filter priority-flagged applications to focus on records scoring ≥ {ESCALATION_THRESHOLD} that may need human attention.",
        accent_bg=PALETTE["peach"],
        icon="💡",
    )

    f1, f2, f3 = st.columns([2, 1, 1])
    search_q = f1.text_input("Search Record ID or Role Category", placeholder="e.g. NKR-1005 or Software Engineer")
    status_filter = f2.selectbox("Application Status", ["All"] + sorted(df_apps["status"].unique().tolist()))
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
        render_empty_state(
            "No matching applications found",
            "Try clearing your search term or switching the status filter back to 'All'.",
            icon="🌸",
        )
    else:
        left_col, right_col = st.columns([3, 2])
        with left_col:
            render_section_header(
                f"Application Queue ({len(filtered)} matching)",
                "Showing top 15 records",
                icon="🗂️",
            )
            for _, row in filtered.head(15).iterrows():
                badge = status_badge_html(row["status"])
                prio_tag = (
                    '<span class="nk-badge" style="background:#FFDCCB; color:#6B2D0F;">⚡ Priority Flag</span>'
                    if row["flagged_priority_review"]
                    else ""
                )
                card_html = (
                    '<div class="nk-card">'
                    '<div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:8px;">'
                    f'<span style="font-weight:700; font-size:1.0rem; color:#40334F;">{esc(row["record_id"])} • {esc(row["category"])}</span>'
                    f'<div>{badge} {prio_tag}</div>'
                    '</div>'
                    '<div>'
                    f'<span class="nk-chip">💰 ₹{int(row["expected_salary_inr"]):,}</span>'
                    f'<span class="nk-chip">⏳ {int(row["days_since_created"])} days open</span>'
                    '</div>'
                    '</div>'
                )
                st.markdown(card_html, unsafe_allow_html=True)

        with right_col:
            render_section_header("Escalation & Human Review", "Live tool evaluation", icon="🔍")
            selected_id = st.selectbox("Select Record ID", filtered["record_id"].tolist())
            lookup = check_job_application_status(selected_id)

            if lookup["found"]:
                st.markdown(
                    f'<div class="nk-card">{escalation_meter_html(lookup["escalation_score"], ESCALATION_THRESHOLD)}</div>',
                    unsafe_allow_html=True,
                )
                with st.expander("View Raw Tool Payload (`check_job_application_status`)", expanded=True):
                    st.json(lookup)

                if "review_decisions" not in st.session_state:
                    st.session_state["review_decisions"] = []

                note = st.text_area("Human Reviewer Notes", placeholder="Document your SLA decision or escalation reason...")
                b_ok, b_esc = st.columns(2)
                if b_ok.button("✅ Approve / SLA OK", use_container_width=True):
                    st.session_state["review_decisions"].insert(
                        0,
                        {
                            "record_id": selected_id,
                            "decision": "Approved (SLA OK)",
                            "score": lookup["escalation_score"],
                            "note": note.strip() or "Within acceptable SLA",
                        },
                    )
                    st.success(f"Recorded human approval for {selected_id}.")
                if b_esc.button("🚨 Escalate to HR Lead", use_container_width=True):
                    st.session_state["review_decisions"].insert(
                        0,
                        {
                            "record_id": selected_id,
                            "decision": "Escalated to HR Lead",
                            "score": lookup["escalation_score"],
                            "note": note.strip() or "Priority escalation triggered",
                        },
                    )
                    st.warning(f"Escalated {selected_id} for senior HR review.")

                if st.session_state["review_decisions"]:
                    render_section_header("Session Decision History", "Explicit human audit trail", icon="📝")
                    st.dataframe(pd.DataFrame(st.session_state["review_decisions"]), use_container_width=True)

# ==============================================================================
# PAGE 3: AI SUPPORT ASSISTANT
# ==============================================================================
elif page == "💬 AI Support Assistant":
    render_hero_banner(
        title="Naukri HR & Policy AI Assistant",
        subtitle="Conversational support powered by a 5-node LangGraph router, persisted session memory, PII masking, and strict groundedness checks.",
        eyebrow="EVIDENCE-BACKED CONVERSATIONAL AGENT",
        accent_bg=PALETTE["mint"],
        variant="chat",
    )
    render_guide_panel(
        "Not sure where to start? Try one of the suggested prompts below or type any HR policy question or NKR record ID.",
        accent_bg=PALETTE["mint"],
        icon="🤖",
    )

    p1, p2, p3, p4 = st.columns(4)
    quick_q = None
    if p1.button("📘 Probation & Notice Rules", use_container_width=True):
        quick_q = "How long is the mandatory probation period and what is the notice period during it?"
    if p2.button("🔎 Check NKR-1005 Status", use_container_width=True):
        quick_q = "Check status and escalation score for application NKR-1005"
    if p3.button("🛡️ Test Phone PII Masking", use_container_width=True):
        quick_q = "My number is +91-9876543210, what is the referral bonus policy?"
    if p4.button("🚫 Test Out-of-Scope Guard", use_container_width=True):
        quick_q = "What is the reimbursement limit for international flights?"

    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

    if not st.session_state["chat_history"] and not quick_q:
        render_chat_welcome()

    def render_turn_badges(m: dict) -> None:
        g_label = m.get("guardrail_triggered") or "None"
        esc_label = f"{m['escalation_score']:.3f}" if m.get("escalation_score") is not None else "N/A"
        ground_bg = "#D8F0DF" if m.get("grounded") else "#F6DCE8"
        badges_html = (
            '<div style="display:flex; flex-wrap:wrap; gap:6px; margin-top:6px;">'
            f'<span class="nk-badge" style="background:#E9E1FF; color:#38285C;">Route: {esc(m["route_used"])}</span>'
            f'<span class="nk-badge" style="background:{ground_bg}; color:#302C38;">Grounded: {esc(m["grounded"])}</span>'
            f'<span class="nk-badge" style="background:#FFF0A8; color:#5C4908;">Guardrails: {esc(g_label)}</span>'
            f'<span class="nk-badge" style="background:#FFDCCB; color:#6B2D0F;">Escalation: {esc(esc_label)}</span>'
            '</div>'
        )
        st.markdown(badges_html, unsafe_allow_html=True)
        if m.get("sources"):
            st.caption(f"📄 Cited Sources: `{', '.join(m['sources'])}`")

    for msg in st.session_state["chat_history"]:
        avatar = "🧑‍💼" if msg["role"] == "user" else "🤖"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])
            if "meta" in msg:
                render_turn_badges(msg["meta"])

    typed_q = st.chat_input("Ask about Naukri HR policies or enter an application ID (e.g., NKR-1008)...")
    active_q = quick_q or typed_q

    if active_q:
        st.session_state["chat_history"].append({"role": "user", "content": active_q})
        with st.chat_message("user", avatar="🧑‍💼"):
            st.markdown(active_q)

        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("Running 5-node LangGraph agent..."):
                t0 = time.perf_counter()
                response = agent.ask(query=active_q, session_id=session_id)
                latency_ms = round((time.perf_counter() - t0) * 1000, 2)

            def stream_words(text: str):
                for word in text.split(" "):
                    yield word + " "
                    time.sleep(0.015)

            st.write_stream(stream_words(response["answer"]))
            render_turn_badges(response)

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
# PAGE 4: POLICY KNOWLEDGE BASE
# ==============================================================================
elif page == "📚 Policy Knowledge Base":
    render_hero_banner(
        title="HR Policy Digital Library & Dual RAG",
        subtitle="Compare sentence-level vs. fixed-overlap ChromaDB collections and index new HR policy rules in real time.",
        eyebrow="DUAL-COLLECTION VECTOR KNOWLEDGE BASE",
        accent_bg=PALETTE["butter"],
        variant="library",
    )
    render_guide_panel(
        "Compare retrieval strategies to see how sentence chunking preserves self-contained policy rules versus fixed character windows.",
        accent_bg=PALETTE["lavender"],
        icon="📚",
    )

    col_search, col_add = st.columns([2, 1])
    with col_search:
        render_section_header("Semantic Policy Search", f"Threshold τ = {SIMILARITY_THRESHOLD}", icon="🔎")
        query_txt = st.text_input(
            "Query HR Policies",
            value="What is the cooling-off period to reapply after rejection?",
        )
        strat = st.radio(
            "ChromaDB Collection Strategy",
            ["sentence", "fixed"],
            horizontal=True,
            help="sentence = sentence-boundary chunks (naukri_sentence_chunks); fixed = 220-char windows with 50-char overlap (naukri_fixed_chunks).",
        )
        if query_txt.strip():
            hits = rag_engine.retrieve(query_txt, strategy=strat, top_k=3)
            for h in hits:
                card_html = (
                    '<div class="nk-card">'
                    f'<div style="font-weight:700; color:#40334F; margin-bottom:4px;">📄 {esc(h["doc_id"])}</div>'
                    f'<div style="font-size:0.90rem; color:#302C38; line-height:1.45;">{esc(h["text"])}</div>'
                    f'{similarity_meter_html(h["similarity"], SIMILARITY_THRESHOLD)}'
                    '</div>'
                )
                st.markdown(card_html, unsafe_allow_html=True)

    with col_add:
        render_section_header("Index New Policy", "Adds to both collections", icon="➕")
        new_id = st.text_input("Document Filename", placeholder="13_relocation_policy.md")
        new_body = st.text_area("Policy Rules (2–5 sentences)", height=150)
        if st.button("✨ Add & Index Document", use_container_width=True):
            if new_id.strip() and len(new_body.strip()) >= 10:
                chunks = rag_engine.add_document(new_id.strip(), new_body.strip())
                st.success(f"Indexed {chunks} chunks into sentence & fixed collections!")
            else:
                st.warning("Provide a filename and at least 10 characters of policy text.")

    st.divider()
    render_section_header(f"Active Policy Documents ({len(policy_docs)} files)", "data/policies/", icon="📂")
    for doc in policy_docs:
        with st.expander(f"📄 {doc['doc_id']}"):
            st.write(doc["text"])

# ==============================================================================
# PAGE 5: GUARDRAILS, EVAL & LOGS
# ==============================================================================
elif page == "🛡️ Guardrails, Eval & Logs":
    render_hero_banner(
        title="Guardrails, RAG Triad & Structured Logs",
        subtitle="Inspect offline MOCK_LLM Triad benchmark scores, SQLite checkpoint persistence, and PII-masked request telemetry.",
        eyebrow="OBSERVABILITY & SAFETY MONITORING",
        accent_bg=PALETTE["pink"],
        variant="shield",
    )
    render_guide_panel(
        "Explore how the system evaluates grounded responses across 15 queries and logs every interaction with phone PII redacted.",
        accent_bg=PALETTE["pink"],
        icon="🛡️",
    )

    eval_path = "eval/stage3_results.json"
    if os.path.exists(eval_path):
        with open(eval_path, "r", encoding="utf-8") as ef:
            eval_data = json.load(ef)
        avgs = eval_data.get("averages", {})

        render_section_header("15-Query RAG Triad Averages", f"Mode: {eval_data.get('judge_mode', 'MOCK_LLM')}", icon="📐")
        e1, e2, e3 = st.columns(3)
        with e1:
            render_kpi_card(
                "Context Relevance",
                f"{avgs.get('context_relevance', 0):.3f}",
                "12 in-scope + 3 OOS queries",
                PALETTE["lavender"],
                icon="🎯",
            )
        with e2:
            render_kpi_card(
                "Groundedness",
                f"{avgs.get('groundedness', 0):.3f}",
                "Strict context & numeric support",
                PALETTE["mint"],
                icon="✅",
            )
        with e3:
            render_kpi_card(
                "Answer Relevance",
                f"{avgs.get('answer_relevance', 0):.3f}",
                "Direct resolution + safe abstention",
                PALETTE["butter"],
                icon="✨",
            )

        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
        render_section_header("Per-Query Triad Breakdown", "eval/stage3_results.json", icon="📊")
        st.dataframe(pd.DataFrame(eval_data.get("queries", [])), use_container_width=True)
    else:
        render_empty_state(
            "Evaluation results not generated yet",
            "Run `python generate_all_transcripts.py` to populate `eval/stage3_results.json`.",
            icon="📐",
        )

    st.divider()
    render_section_header("Structured Request Logs (PII-Masked)", "logs/requests.jsonl", icon="🔒")
    log_path = "logs/requests.jsonl"
    if os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8") as lf:
            rows = [json.loads(line) for line in lf if line.strip()]
        if rows:
            st.dataframe(pd.DataFrame(rows[::-1]), use_container_width=True)
        else:
            render_empty_state("Log file is currently empty", "Send a chat message or API call to record trace entries.", icon="📜")
    else:
        render_empty_state("No log file found yet", "Send a message in AI Support Assistant to create `logs/requests.jsonl`.", icon="📜")