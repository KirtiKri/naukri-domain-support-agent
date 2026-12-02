import streamlit as st

PALETTE = {
    "cream": "#FFF9F0",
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
    "under_review": ("#E9E1FF", "#38285C", "Under Review"),
    "interview_scheduled": ("#E9E1FF", "#38285C", "Interview Scheduled"),
    "applied": ("#FFF0A8", "#5C4908", "Applied / Pending"),
    "pending": ("#FFF0A8", "#5C4908", "Pending"),
    "rejected": ("#F6DCE8", "#61223E", "Rejected"),
}


def inject_pastel_theme() -> None:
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

        /* Sidebar styling */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #F8F0E5 0%, #F3E9F7 100%);
            border-right: 1px solid rgba(64, 51, 79, 0.08);
        }

        /* Lightweight reduced-motion-safe floating animations */
        @keyframes gentleFloat {
            0%, 100% { transform: translateY(0px) rotate(0deg); }
            50% { transform: translateY(-7px) rotate(2.5deg); }
        }
        @keyframes reverseFloat {
            0%, 100% { transform: translateY(0px) rotate(0deg); }
            50% { transform: translateY(6px) rotate(-2.5deg); }
        }
        @keyframes softPulse {
            0%, 100% { opacity: 0.78; transform: scale(1); }
            50% { opacity: 1; transform: scale(1.08); }
        }
        @media (prefers-reduced-motion: reduce) {
            .naukri-float, .naukri-float-alt, .naukri-sparkle {
                animation: none !important;
            }
        }

        /* Illustrated Hero Banner */
        .naukri-hero {
            position: relative;
            background: linear-gradient(135deg, #E9E1FF 0%, #FFDCCB 55%, #FFF0A8 100%);
            border-radius: 24px;
            padding: 26px 32px;
            margin-bottom: 22px;
            box-shadow: 0 12px 30px rgba(64, 51, 79, 0.08);
            border: 1px solid rgba(64, 51, 79, 0.09);
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 24px;
        }
        .naukri-hero-copy {
            position: relative;
            z-index: 2;
            max-width: 64%;
        }
        .naukri-hero-eyebrow {
            display: inline-block;
            background: rgba(255, 255, 255, 0.78);
            color: #40334F;
            font-size: 0.76rem;
            font-weight: 700;
            padding: 4px 12px;
            border-radius: 999px;
            margin-bottom: 10px;
            border: 1px solid rgba(64, 51, 79, 0.10);
        }
        .naukri-hero h1 {
            margin: 0 0 8px 0;
            font-size: 1.72rem;
            font-weight: 700;
            line-height: 1.22;
            color: #40334F;
        }
        .naukri-hero p {
            margin: 0 0 14px 0;
            font-size: 0.96rem;
            line-height: 1.5;
            color: #302C38;
            opacity: 0.9;
        }
        .hero-pill-row {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }
        .hero-feature-pill {
            background: rgba(255, 255, 255, 0.85);
            color: #40334F;
            font-size: 0.78rem;
            font-weight: 600;
            padding: 5px 12px;
            border-radius: 999px;
            border: 1px solid rgba(64, 51, 79, 0.10);
        }

        /* Hero Right Visual Stage (Floating Resumes + AI Bot SVG) */
        .naukri-hero-stage {
            position: relative;
            z-index: 2;
            width: 300px;
            min-width: 260px;
            height: 175px;
            flex-shrink: 0;
        }
        .naukri-float {
            position: absolute;
            pointer-events: none;
            animation: gentleFloat 4.8s ease-in-out infinite;
        }
        .naukri-float-alt {
            position: absolute;
            pointer-events: none;
            animation: reverseFloat 5.4s ease-in-out infinite;
        }
        .naukri-sparkle {
            display: inline-block;
            animation: softPulse 3.2s ease-in-out infinite;
        }

        /* Pastel KPI Cards */
        .kpi-card {
            border-radius: 18px;
            padding: 18px 20px;
            box-shadow: 0 6px 18px rgba(64, 51, 79, 0.05);
            border: 1px solid rgba(64, 51, 79, 0.07);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
            height: 100%;
        }
        .kpi-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 12px 24px rgba(64, 51, 79, 0.10);
        }
        .kpi-label {
            font-size: 0.80rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #40334F;
            opacity: 0.8;
            margin-bottom: 6px;
        }
        .kpi-value {
            font-size: 1.85rem;
            font-weight: 700;
            color: #302C38;
            line-height: 1.15;
            margin-bottom: 6px;
        }
        .kpi-sub {
            font-size: 0.82rem;
            color: #544D5E;
        }

        /* Application / Candidate Profile Card */
        .app-card {
            background: #FFFFFF;
            border-radius: 18px;
            padding: 16px 20px;
            margin-bottom: 12px;
            border: 1px solid rgba(64, 51, 79, 0.09);
            box-shadow: 0 4px 14px rgba(64, 51, 79, 0.04);
            transition: transform 0.18s ease, box-shadow 0.18s ease;
        }
        .app-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 22px rgba(64, 51, 79, 0.09);
        }

        /* Status & Tag Pills */
        .pill-badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.01em;
        }
        .tag-chip {
            display: inline-block;
            background: #FFF9F0;
            border: 1px solid rgba(64, 51, 79, 0.14);
            color: #40334F;
            padding: 3px 10px;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 500;
            margin-right: 6px;
        }

        /* Friendly Onboarding Callout */
        .guide-banner {
            background: #FFFFFF;
            border-left: 5px solid #40334F;
            border-radius: 14px;
            padding: 12px 16px;
            margin-bottom: 16px;
            box-shadow: 0 4px 12px rgba(64, 51, 79, 0.04);
            font-size: 0.90rem;
            color: #302C38;
        }

        /* Buttons */
        .stButton > button {
            border-radius: 12px !important;
            border: 1px solid rgba(64, 51, 79, 0.16) !important;
            font-weight: 600 !important;
            transition: transform 0.15s ease, box-shadow 0.15s ease !important;
        }
        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 6px 14px rgba(64, 51, 79, 0.10);
        }

        @media (max-width: 900px) {
            .naukri-hero {
                flex-direction: column;
                align-items: flex-start;
            }
            .naukri-hero-copy {
                max-width: 100%;
            }
            .naukri-hero-stage {
                width: 100%;
                height: 150px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _hero_illustration_svg() -> str:
    """Self-contained HTML/SVG stage without 4-space indentation so Streamlit never treats it as a code block."""
    parts = [
        '<div class="naukri-hero-stage" aria-hidden="true">',
        '<svg viewBox="0 0 300 175" width="300" height="175" fill="none" xmlns="http://www.w3.org/2000/svg">',
        '<ellipse cx="165" cy="92" rx="115" ry="68" fill="#FFFFFF" fill-opacity="0.45"/>',
        '<circle cx="52" cy="34" r="16" fill="#D8F0DF" fill-opacity="0.85"/>',
        '<circle cx="268" cy="142" r="20" fill="#F6DCE8" fill-opacity="0.85"/>',
        '</svg>',
        '<div class="naukri-float-alt" style="top:10px; left:10px; width:122px; background:#FFFFFF; border-radius:14px; padding:10px 12px; box-shadow:0 8px 18px rgba(64,51,79,0.10); border:1px solid rgba(64,51,79,0.10);">',
        '<div style="display:flex; align-items:center; gap:7px; margin-bottom:6px;">',
        '<div style="width:22px; height:22px; border-radius:50%; background:#E9E1FF; color:#40334F; font-size:0.68rem; font-weight:700; display:flex; align-items:center; justify-content:center;">AK</div>',
        '<div><div style="font-size:0.70rem; font-weight:700; color:#40334F; line-height:1.1;">NKR-1005</div><div style="font-size:0.60rem; color:#817989;">Backend Eng</div></div>',
        '</div>',
        '<div style="height:5px; width:88%; background:#F1ECF8; border-radius:4px; margin-bottom:4px;"></div>',
        '<div style="height:5px; width:64%; background:#F1ECF8; border-radius:4px; margin-bottom:6px;"></div>',
        '<span style="display:inline-block; background:#D8F0DF; color:#1F4E32; font-size:0.60rem; font-weight:700; padding:2px 7px; border-radius:999px;">✓ 94% Match</span>',
        '</div>',
        '<div class="naukri-float" style="top:44px; right:12px; width:134px; background:#FFFFFF; border-radius:15px; padding:11px 13px; box-shadow:0 10px 22px rgba(64,51,79,0.12); border:1px solid rgba(64,51,79,0.10); animation-delay:0.7s;">',
        '<div style="display:flex; align-items:center; gap:7px; margin-bottom:7px;">',
        '<div style="width:24px; height:24px; border-radius:50%; background:#FFDCCB; color:#40334F; font-size:0.70rem; font-weight:700; display:flex; align-items:center; justify-content:center;">RS</div>',
        '<div><div style="font-size:0.72rem; font-weight:700; color:#40334F; line-height:1.1;">Resume CV</div><div style="font-size:0.62rem; color:#817989;">Data Science</div></div>',
        '</div>',
        '<div style="height:5px; width:92%; background:#FFF3E8; border-radius:4px; margin-bottom:4px;"></div>',
        '<div style="height:5px; width:72%; background:#FFF3E8; border-radius:4px; margin-bottom:7px;"></div>',
        '<span style="display:inline-block; background:#FFF0A8; color:#5C4908; font-size:0.60rem; font-weight:700; padding:2px 7px; border-radius:999px;">⚡ Priority Flag</span>',
        '</div>',
        '<div class="naukri-float" style="bottom:8px; left:36px; background:#40334F; color:#FFF9F0; border-radius:999px; padding:6px 13px; font-size:0.72rem; font-weight:600; box-shadow:0 8px 18px rgba(64,51,79,0.18); animation-delay:1.4s;">🤖 Policy + RAG Ready</div>',
        '<div class="naukri-float-alt" style="top:6px; right:48px; font-size:1.15rem; animation-delay:0.4s;">✈️</div>',
        '<div class="naukri-sparkle" style="bottom:18px; right:152px; font-size:1.1rem; color:#40334F;">✦</div>',
        '</div>',
    ]
    return "".join(parts)


def render_hero_banner(title: str, subtitle: str) -> None:
    html = (
        '<div class="naukri-hero">'
        '<div class="naukri-hero-copy">'
        '<div class="naukri-hero-eyebrow">✨ NAUKRI.COM INTELLIGENT HIRING WORKSPACE</div>'
        f"<h1>{title}</h1>"
        f"<p>{subtitle}</p>"
        '<div class="hero-pill-row">'
        '<span class="hero-feature-pill">📄 12 Grounded HR Policies</span>'
        '<span class="hero-feature-pill">🛡️ PII &amp; Injection Guardrails</span>'
        '<span class="hero-feature-pill">⚡ Real-Time Escalation Scoring</span>'
        "</div>"
        "</div>"
        f"{_hero_illustration_svg()}"
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def render_kpi_card(label: str, value: str, subtext: str, bg_hex: str) -> None:
    st.markdown(
        f"""
        <div class="kpi-card" style="background-color: {bg_hex};">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{subtext}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_badge_html(raw_status: str) -> str:
    key = raw_status.strip().lower().replace(" ", "_")
    bg, fg, label = STATUS_BADGE_MAP.get(key, ("#E9E1FF", "#40334F", raw_status))
    return f'<span class="pill-badge" style="background:{bg}; color:{fg};">{label}</span>'


def render_guide_tip(message: str) -> None:
    st.markdown(f'<div class="guide-banner">{message}</div>', unsafe_allow_html=True)