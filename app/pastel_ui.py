import html
import streamlit as st

PALETTE = {
    "cream": "#FFF9F0",
    "surface": "#FFFFFF",
    "lavender": "#E9E1FF",
    "peach": "#FFDCCB",
    "butter": "#FFF0A8",
    "mint": "#D8F0DF",
    "pink": "#F6DCE8",
    "plum": "#40334F",
    "text": "#302C38",
    "muted": "#817989",
}

STATUS_BADGE_MAP = {
    "shortlisted": ("#D8F0DF", "#1F4E32", "Shortlisted"),
    "offer_extended": ("#D8F0DF", "#1F4E32", "Offer Extended"),
    "offered": ("#D8F0DF", "#1F4E32", "Offered"),
    "under_review": ("#E9E1FF", "#38285C", "Under Review"),
    "screening": ("#E9E1FF", "#38285C", "Screening"),
    "interview_scheduled": ("#E9E1FF", "#38285C", "Interview Scheduled"),
    "applied": ("#FFF0A8", "#5C4908", "Applied • Pending"),
    "pending": ("#FFF0A8", "#5C4908", "Pending Review"),
    "rejected": ("#F6DCE8", "#61223E", "Rejected"),
}


def esc(value: object) -> str:
    """Safely escapes any dynamic text interpolated into HTML templates."""
    return html.escape(str(value), quote=True)


def inject_pastel_theme() -> None:
    """Injects the Naukri AI Studio pastel design system with unique class prefixes."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            color: #302C38;
        }

        .stApp {
            background-color: #FFF9F0;
        }

        /* Sidebar Styling */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #FDF6EC 0%, #F6EEFA 100%);
            border-right: 1px solid rgba(64, 51, 79, 0.09);
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] > label {
            background: rgba(255, 255, 255, 0.72);
            border: 1px solid rgba(64, 51, 79, 0.07);
            border-radius: 12px;
            padding: 8px 12px;
            margin-bottom: 6px;
            transition: transform 0.16s ease, background-color 0.16s ease, box-shadow 0.16s ease;
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
            background: #FFFFFF;
            transform: translateX(3px);
            box-shadow: 0 4px 12px rgba(64, 51, 79, 0.06);
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"] {
            background: #E9E1FF;
            border-color: rgba(64, 51, 79, 0.22);
            font-weight: 700;
        }

        /* Lightweight Motion Keyframes */
        @keyframes nkFloat {
            0%, 100% { transform: translateY(0px) rotate(0deg); }
            50% { transform: translateY(-6px) rotate(2deg); }
        }
        @keyframes nkFloatAlt {
            0%, 100% { transform: translateY(0px) rotate(0deg); }
            50% { transform: translateY(5px) rotate(-2deg); }
        }
        @keyframes nkSlowSpin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        @keyframes nkPulse {
            0%, 100% { opacity: 0.78; transform: scale(1); }
            50% { opacity: 1; transform: scale(1.07); }
        }

        @media (prefers-reduced-motion: reduce) {
            .nk-float, .nk-float-alt, .nk-spin, .nk-pulse {
                animation: none !important;
            }
        }

        .nk-float {
            pointer-events: none;
            animation: nkFloat 4.8s ease-in-out infinite;
        }
        .nk-float-alt {
            pointer-events: none;
            animation: nkFloatAlt 5.4s ease-in-out infinite;
        }
        .nk-spin {
            pointer-events: none;
            animation: nkSlowSpin 22s linear infinite;
        }
        .nk-pulse {
            pointer-events: none;
            display: inline-block;
            animation: nkPulse 3.2s ease-in-out infinite;
        }

        /* Brand Card in Sidebar */
        .nk-brand-box {
            background: #FFFFFF;
            border-radius: 18px;
            padding: 14px 16px;
            margin-bottom: 14px;
            border: 1px solid rgba(64, 51, 79, 0.09);
            box-shadow: 0 6px 18px rgba(64, 51, 79, 0.05);
            display: flex;
            align-items: center;
            gap: 12px;
        }

        /* Hero Banner */
        .nk-hero {
            position: relative;
            background: #FFFFFF;
            border-radius: 24px;
            padding: 24px 28px;
            margin-bottom: 18px;
            border: 1px solid rgba(64, 51, 79, 0.09);
            box-shadow: 0 10px 28px rgba(64, 51, 79, 0.06);
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 20px;
            overflow: hidden;
        }
        .nk-hero-copy {
            position: relative;
            z-index: 2;
            max-width: 63%;
        }
        .nk-eyebrow {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 700;
            letter-spacing: 0.03em;
            color: #40334F;
            margin-bottom: 10px;
            border: 1px solid rgba(64, 51, 79, 0.10);
        }
        .nk-hero h1 {
            margin: 0 0 8px 0;
            font-size: 1.58rem;
            font-weight: 700;
            line-height: 1.24;
            color: #40334F;
        }
        .nk-hero p {
            margin: 0 0 14px 0;
            font-size: 0.94rem;
            line-height: 1.5;
            color: #534C5E;
        }
        .nk-pill-row {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }
        .nk-feature-pill {
            background: #FFF9F0;
            color: #40334F;
            font-size: 0.77rem;
            font-weight: 600;
            padding: 5px 12px;
            border-radius: 999px;
            border: 1px solid rgba(64, 51, 79, 0.11);
        }
        .nk-hero-stage {
            position: relative;
            z-index: 2;
            width: 300px;
            min-width: 260px;
            height: 176px;
            flex-shrink: 0;
        }

        /* Instruction / Helper Panel */
        .nk-guide {
            background: #FFFFFF;
            border-radius: 16px;
            padding: 12px 16px;
            margin-bottom: 18px;
            border: 1px solid rgba(64, 51, 79, 0.08);
            box-shadow: 0 4px 12px rgba(64, 51, 79, 0.04);
            display: flex;
            align-items: center;
            gap: 12px;
            font-size: 0.89rem;
            color: #302C38;
        }

        /* KPI Cards */
        .nk-kpi {
            border-radius: 20px;
            padding: 18px 20px;
            border: 1px solid rgba(64, 51, 79, 0.08);
            box-shadow: 0 6px 18px rgba(64, 51, 79, 0.05);
            transition: transform 0.18s ease, box-shadow 0.18s ease;
            height: 100%;
        }
        .nk-kpi:hover {
            transform: translateY(-3px);
            box-shadow: 0 12px 24px rgba(64, 51, 79, 0.09);
        }
        .nk-kpi-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 8px;
        }
        .nk-kpi-label {
            font-size: 0.76rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #40334F;
            opacity: 0.85;
        }
        .nk-kpi-val {
            font-size: 1.8rem;
            font-weight: 700;
            color: #302C38;
            line-height: 1.15;
            margin-bottom: 6px;
        }
        .nk-kpi-sub {
            font-size: 0.81rem;
            color: #534C5E;
        }

        /* Section Header */
        .nk-sec-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin: 8px 0 12px 0;
            padding-bottom: 6px;
            border-bottom: 1px dashed rgba(64, 51, 79, 0.14);
        }
        .nk-sec-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #40334F;
        }
        .nk-sec-sub {
            font-size: 0.80rem;
            color: #817989;
        }

        /* Record & Result Cards */
        .nk-card {
            background: #FFFFFF;
            border-radius: 18px;
            padding: 16px 20px;
            margin-bottom: 12px;
            border: 1px solid rgba(64, 51, 79, 0.09);
            box-shadow: 0 4px 14px rgba(64, 51, 79, 0.04);
            transition: transform 0.18s ease, box-shadow 0.18s ease;
        }
        .nk-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 22px rgba(64, 51, 79, 0.08);
        }
        .nk-badge {
            display: inline-block;
            padding: 4px 11px;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 600;
        }
        .nk-chip {
            display: inline-block;
            background: #FFF9F0;
            border: 1px solid rgba(64, 51, 79, 0.12);
            color: #40334F;
            padding: 3px 10px;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 500;
            margin-right: 6px;
        }

        /* Progress Bar Visuals */
        .nk-meter-track {
            width: 100%;
            height: 8px;
            background: #F3ECE2;
            border-radius: 999px;
            overflow: hidden;
            margin: 8px 0 4px 0;
        }
        .nk-meter-fill {
            height: 100%;
            border-radius: 999px;
            transition: width 0.3s ease;
        }

        /* Empty & Welcome Card */
        .nk-empty {
            background: #FFFFFF;
            border-radius: 20px;
            padding: 24px;
            text-align: center;
            border: 1px dashed rgba(64, 51, 79, 0.20);
            margin: 10px 0 16px 0;
        }

        /* Buttons */
        .stButton > button, .stDownloadButton > button {
            border-radius: 13px !important;
            border: 1px solid rgba(64, 51, 79, 0.15) !important;
            background-color: #FFFFFF !important;
            color: #40334F !important;
            font-weight: 600 !important;
            transition: transform 0.15s ease, box-shadow 0.15s ease, background-color 0.15s ease !important;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
            background-color: #E9E1FF !important;
            transform: translateY(-1px);
            box-shadow: 0 6px 14px rgba(64, 51, 79, 0.09);
        }

        @media (max-width: 900px) {
            .nk-hero {
                flex-direction: column;
                align-items: flex-start;
            }
            .nk-hero-copy {
                max-width: 100%;
            }
            .nk-hero-stage {
                width: 100%;
                height: 160px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def mascot_svg(size: int = 44) -> str:
    """Cute inline SVG robot recruitment assistant."""
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        '<circle cx="32" cy="32" r="30" fill="#E9E1FF"/>'
        '<line x1="32" y1="9" x2="32" y2="16" stroke="#40334F" stroke-width="3" stroke-linecap="round"/>'
        '<circle cx="32" cy="8" r="4" fill="#FFDCCB" stroke="#40334F" stroke-width="2"/>'
        '<rect x="15" y="17" width="34" height="28" rx="11" fill="#FFFFFF" stroke="#40334F" stroke-width="2.5"/>'
        '<circle cx="25" cy="29" r="3.2" fill="#40334F"/>'
        '<circle cx="39" cy="29" r="3.2" fill="#40334F"/>'
        '<circle cx="20" cy="34" r="2.5" fill="#F6DCE8"/>'
        '<circle cx="44" cy="34" r="2.5" fill="#F6DCE8"/>'
        '<path d="M26 36C28 38.5 36 38.5 38 36" stroke="#40334F" stroke-width="2.5" stroke-linecap="round"/>'
        '<rect x="22" y="48" width="20" height="8" rx="4" fill="#D8F0DF" stroke="#40334F" stroke-width="2"/>'
        '</svg>'
    )


def render_sidebar_brand() -> None:
    html_str = (
        '<div class="nk-brand-box">'
        f"{mascot_svg(44)}"
        '<div>'
        '<div style="font-weight:700; font-size:1.05rem; color:#40334F; line-height:1.2;">Naukri AI Studio</div>'
        '<div style="font-size:0.78rem; color:#817989; margin-top:2px;">Playful HR &amp; Policy Workspace</div>'
        '</div>'
        '</div>'
    )
    st.markdown(html_str, unsafe_allow_html=True)


def render_sidebar_status(policy_count: int, total_records: int) -> None:
    html_str = (
        '<div style="background:#FFFFFF; border-radius:16px; padding:13px 14px; '
        'border:1px solid rgba(64,51,79,0.09); box-shadow:0 4px 12px rgba(64,51,79,0.04);">'
        '<div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:6px;">'
        '<span style="font-size:0.78rem; font-weight:700; color:#40334F;">🤖 Agent Runtime</span>'
        '<span class="nk-badge" style="background:#D8F0DF; color:#1F4E32; font-size:0.70rem;">MOCK_LLM=1</span>'
        '</div>'
        f'<div style="font-size:0.79rem; color:#534C5E; line-height:1.45;">'
        f'• <strong>5-Node LangGraph</strong> active<br/>'
        f'• <strong>{int(policy_count)} HR policies</strong> in dual ChromaDB<br/>'
        f'• <strong>{int(total_records)} records</strong> indexed for SLA checks'
        '</div>'
        '</div>'
    )
    st.markdown(html_str, unsafe_allow_html=True)


def _hero_stage_html(variant: str = "workspace") -> str:
    """Renders floating resumes, folders, shields, paper planes, and robot mascot per page theme."""
    if variant == "library":
        card_a_title, card_a_sub, card_a_pill, card_a_bg = "08_probation.md", "Sentence Chunk", "✓ τ = 0.38", "#D8F0DF"
        card_b_title, card_b_sub, card_b_pill, card_b_bg = "12_retention.md", "Fixed Overlap", "📁 ChromaDB", "#E9E1FF"
        medallion = "📚 Dual Vector Index"
    elif variant == "shield":
        card_a_title, card_a_sub, card_a_pill, card_a_bg = "PII Redactor", "Phone Guard", "🛡️ Active", "#D8F0DF"
        card_b_title, card_b_sub, card_b_pill, card_b_bg = "RAG Triad", "15-Query Eval", "✦ Grounded", "#FFF0A8"
        medallion = "🔒 Audit Logs Live"
    elif variant == "chat":
        card_a_title, card_a_sub, card_a_pill, card_a_bg = "Policy Route", "Citation Check", "✓ Verified", "#D8F0DF"
        card_b_title, card_b_sub, card_b_pill, card_b_bg = "Status Tool", "NKR-1001..50", "⚡ Instant", "#FFDCCB"
        medallion = "💬 Memory Persisted"
    else:
        card_a_title, card_a_sub, card_a_pill, card_a_bg = "NKR-1005", "Software Eng", "✓ SLA Checked", "#D8F0DF"
        card_b_title, card_b_sub, card_b_pill, card_b_bg = "Resume File", "Priority Queue", "⚡ Escalation", "#FFF0A8"
        medallion = "🤖 HR Copilot Ready"

    parts = [
        '<div class="nk-hero-stage" aria-hidden="true">',
        '<svg viewBox="0 0 300 176" width="300" height="176" fill="none" xmlns="http://www.w3.org/2000/svg">',
        '<ellipse cx="156" cy="92" rx="122" ry="70" fill="#FFF9F0"/>',
        '<circle cx="44" cy="30" r="16" fill="#E9E1FF"/>',
        '<circle cx="268" cy="144" r="20" fill="#FFDCCB"/>',
        '<circle cx="256" cy="28" r="11" fill="#D8F0DF"/>',
        '</svg>',
        f'<div class="nk-float-alt" style="position:absolute; top:10px; left:8px; width:126px; background:#FFFFFF; border-radius:15px; padding:10px 12px; box-shadow:0 8px 18px rgba(64,51,79,0.09); border:1px solid rgba(64,51,79,0.10);">',
        '<div style="display:flex; align-items:center; gap:7px; margin-bottom:6px;">',
        '<div style="width:22px; height:22px; border-radius:50%; background:#E9E1FF; color:#40334F; font-size:0.68rem; font-weight:700; display:flex; align-items:center; justify-content:center;">📄</div>',
        f'<div><div style="font-size:0.70rem; font-weight:700; color:#40334F; line-height:1.1;">{esc(card_a_title)}</div><div style="font-size:0.60rem; color:#817989;">{esc(card_a_sub)}</div></div>',
        '</div>',
        '<div style="height:5px; width:86%; background:#F1ECF8; border-radius:4px; margin-bottom:4px;"></div>',
        '<div style="height:5px; width:62%; background:#F1ECF8; border-radius:4px; margin-bottom:6px;"></div>',
        f'<span style="display:inline-block; background:{card_a_bg}; color:#302C38; font-size:0.60rem; font-weight:700; padding:2px 8px; border-radius:999px;">{esc(card_a_pill)}</span>',
        '</div>',
        f'<div class="nk-float" style="position:absolute; top:42px; right:10px; width:132px; background:#FFFFFF; border-radius:15px; padding:10px 12px; box-shadow:0 10px 22px rgba(64,51,79,0.11); border:1px solid rgba(64,51,79,0.10); animation-delay:0.8s;">',
        '<div style="display:flex; align-items:center; gap:7px; margin-bottom:6px;">',
        '<div style="width:22px; height:22px; border-radius:50%; background:#FFDCCB; color:#40334F; font-size:0.68rem; font-weight:700; display:flex; align-items:center; justify-content:center;">📁</div>',
        f'<div><div style="font-size:0.70rem; font-weight:700; color:#40334F; line-height:1.1;">{esc(card_b_title)}</div><div style="font-size:0.60rem; color:#817989;">{esc(card_b_sub)}</div></div>',
        '</div>',
        '<div style="height:5px; width:90%; background:#FFF3E8; border-radius:4px; margin-bottom:4px;"></div>',
        '<div style="height:5px; width:70%; background:#FFF3E8; border-radius:4px; margin-bottom:6px;"></div>',
        f'<span style="display:inline-block; background:{card_b_bg}; color:#302C38; font-size:0.60rem; font-weight:700; padding:2px 8px; border-radius:999px;">{esc(card_b_pill)}</span>',
        '</div>',
        f'<div class="nk-float" style="position:absolute; bottom:6px; left:24px; background:#40334F; color:#FFF9F0; border-radius:999px; padding:6px 13px; font-size:0.72rem; font-weight:600; box-shadow:0 8px 18px rgba(64,51,79,0.18); animation-delay:1.3s;">{esc(medallion)}</div>',
        '<div class="nk-float-alt" style="position:absolute; top:4px; right:48px; font-size:1.1rem; animation-delay:0.4s;">✈️</div>',
        '<div class="nk-pulse" style="position:absolute; bottom:18px; right:150px; font-size:1.05rem; color:#40334F;">✿</div>',
        '</div>',
    ]
    return "".join(parts)


def render_hero_banner(
    title: str,
    subtitle: str,
    eyebrow: str = "NAUKRI.COM INTELLIGENT HIRING WORKSPACE",
    accent_bg: str = "#E9E1FF",
    variant: str = "workspace",
) -> None:
    html_str = (
        '<div class="nk-hero">'
        '<div class="nk-hero-copy">'
        f'<div class="nk-eyebrow" style="background:{accent_bg};"><span class="nk-pulse">✦</span> {esc(eyebrow)}</div>'
        f"<h1>{esc(title)}</h1>"
        f"<p>{esc(subtitle)}</p>"
        '<div class="nk-pill-row">'
        '<span class="nk-feature-pill">📄 12 Grounded HR Policies</span>'
        '<span class="nk-feature-pill">🛡️ PII &amp; Injection Guardrails</span>'
        '<span class="nk-feature-pill">⚡ Weighted Escalation Engine</span>'
        "</div>"
        "</div>"
        f"{_hero_stage_html(variant)}"
        "</div>"
    )
    st.markdown(html_str, unsafe_allow_html=True)


def render_guide_panel(text: str, accent_bg: str = "#FFF0A8", icon: str = "✨") -> None:
    html_str = (
        f'<div class="nk-guide" style="border-left: 5px solid #40334F;">'
        f'<div style="width:32px; height:32px; border-radius:10px; background:{accent_bg}; '
        f'display:flex; align-items:center; justify-content:center; flex-shrink:0; font-size:1rem;">{esc(icon)}</div>'
        f'<div>{esc(text)}</div>'
        '</div>'
    )
    st.markdown(html_str, unsafe_allow_html=True)


def render_section_header(title: str, subtitle: str = "", icon: str = "✦") -> None:
    sub_html = f'<span class="nk-sec-sub">{esc(subtitle)}</span>' if subtitle else ""
    html_str = (
        '<div class="nk-sec-head">'
        f'<span class="nk-sec-title">{esc(icon)} {esc(title)}</span>'
        f"{sub_html}"
        '</div>'
    )
    st.markdown(html_str, unsafe_allow_html=True)


def render_kpi_card(label: str, value: str, subtext: str, bg_hex: str, icon: str = "✦") -> None:
    html_str = (
        f'<div class="nk-kpi" style="background-color:{bg_hex};">'
        '<div class="nk-kpi-top">'
        f'<span class="nk-kpi-label">{esc(label)}</span>'
        f'<span style="font-size:1rem;">{esc(icon)}</span>'
        '</div>'
        f'<div class="nk-kpi-val">{esc(value)}</div>'
        f'<div class="nk-kpi-sub">{esc(subtext)}</div>'
        '</div>'
    )
    st.markdown(html_str, unsafe_allow_html=True)


def status_badge_html(raw_status: str) -> str:
    key = raw_status.strip().lower().replace(" ", "_")
    bg, fg, label = STATUS_BADGE_MAP.get(key, ("#E9E1FF", "#40334F", raw_status))
    return f'<span class="nk-badge" style="background:{bg}; color:{fg};">{esc(label)}</span>'


def escalation_meter_html(score: float, threshold: float = 0.65) -> str:
    pct = max(0, min(100, int(round(score * 100))))
    if score >= threshold:
        fill_color, label, pill_bg = "#E06D53", "Priority Escalation", "#FFDCCB"
    elif score >= 0.45:
        fill_color, label, pill_bg = "#D4A017", "Watchlist / Pending", "#FFF0A8"
    else:
        fill_color, label, pill_bg = "#3B8C5A", "Normal SLA", "#D8F0DF"

    return (
        f'<div style="display:flex; justify-content:space-between; align-items:center; font-size:0.80rem;">'
        f'<span>Escalation Score: <strong>{score:.3f}</strong> (threshold {threshold:.2f})</span>'
        f'<span class="nk-badge" style="background:{pill_bg}; color:#302C38;">{esc(label)}</span>'
        f'</div>'
        f'<div class="nk-meter-track"><div class="nk-meter-fill" style="width:{pct}%; background:{fill_color};"></div></div>'
    )


def similarity_meter_html(similarity: float, threshold: float = 0.38) -> str:
    pct = max(0, min(100, int(round(similarity * 100))))
    passed = similarity >= threshold
    fill_color = "#3B8C5A" if passed else "#C94A6A"
    pill_bg = "#D8F0DF" if passed else "#F6DCE8"
    status_txt = f"Above Threshold ({threshold:.2f})" if passed else f"Below Threshold ({threshold:.2f})"
    return (
        f'<div style="display:flex; justify-content:space-between; align-items:center; font-size:0.79rem; margin-top:6px;">'
        f'<span>Cosine Similarity: <strong>{similarity:.4f}</strong></span>'
        f'<span class="nk-badge" style="background:{pill_bg}; color:#302C38;">{esc(status_txt)}</span>'
        f'</div>'
        f'<div class="nk-meter-track"><div class="nk-meter-fill" style="width:{pct}%; background:{fill_color};"></div></div>'
    )


def render_empty_state(title: str, subtitle: str, icon: str = "🌸") -> None:
    html_str = (
        '<div class="nk-empty">'
        f'<div style="font-size:2rem; margin-bottom:8px;">{esc(icon)}</div>'
        f'<div style="font-weight:700; font-size:1.02rem; color:#40334F; margin-bottom:4px;">{esc(title)}</div>'
        f'<div style="font-size:0.88rem; color:#817989;">{esc(subtitle)}</div>'
        '</div>'
    )
    st.markdown(html_str, unsafe_allow_html=True)


def render_chat_welcome() -> None:
    html_str = (
        '<div class="nk-card" style="background: linear-gradient(135deg, #FFFFFF 0%, #F7F2FF 100%); '
        'display:flex; align-items:center; gap:16px; padding:18px 22px;">'
        f'<div class="nk-float">{mascot_svg(56)}</div>'
        '<div>'
        '<div style="font-weight:700; font-size:1.02rem; color:#40334F; margin-bottom:4px;">'
        'Hello! I&#x27;m your Naukri HR &amp; Recruitment Support Assistant ✨'
        '</div>'
        '<div style="font-size:0.89rem; color:#534C5E; line-height:1.45;">'
        'Ask me about probation, notice period, referral bonuses, background verification, or check any '
        'application status (<code>NKR-1001</code> to <code>NKR-1050</code>). All responses are grounded and PII-protected.'
        '</div>'
        '</div>'
        '</div>'
    )
    st.markdown(html_str, unsafe_allow_html=True)