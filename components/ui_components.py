"""
components/ui_components.py
------------------------------
Shared dark-mode glassmorphism styling and reusable UI building blocks used
across every page of StartupForge AI.
"""

import streamlit as st

PRIMARY = "#7C3AED"       # neon purple
SECONDARY = "#3B82F6"     # neon blue
ACCENT_GREEN = "#22D3AA"
ACCENT_RED = "#F87171"
ACCENT_YELLOW = "#FBBF24"


def apply_custom_css():
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700;800&family=Inter:wght@400;500;600&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', sans-serif;
        }}

        .stApp {{
            background: radial-gradient(circle at 15% 10%, #1b1035 0%, #0b0f1e 45%, #05060d 100%);
            color: #E5E7EB;
        }}

        h1, h2, h3, h4 {{
            font-family: 'Sora', sans-serif !important;
            font-weight: 800 !important;
        }}

        /* Sidebar */
        section[data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #0f0a24 0%, #0a0e1c 100%);
            border-right: 1px solid rgba(124, 58, 237, 0.25);
        }}

        /* Glass card */
        .glass-card {{
            background: rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid rgba(255, 255, 255, 0.10);
            border-radius: 18px;
            padding: 1.4rem 1.6rem;
            margin-bottom: 1rem;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
            transition: transform 0.25s ease, box-shadow 0.25s ease;
        }}
        .glass-card:hover {{
            transform: translateY(-3px);
            box-shadow: 0 12px 40px rgba(124, 58, 237, 0.25);
        }}

        .metric-card {{
            background: linear-gradient(135deg, rgba(124,58,237,0.18), rgba(59,130,246,0.14));
            border: 1px solid rgba(124, 58, 237, 0.35);
            border-radius: 16px;
            padding: 1.1rem 1.3rem;
            text-align: center;
        }}
        .metric-value {{
            font-family: 'Sora', sans-serif;
            font-size: 2rem;
            font-weight: 800;
            background: linear-gradient(90deg, {SECONDARY}, {PRIMARY});
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .metric-label {{
            color: #9CA3AF;
            font-size: 0.85rem;
            margin-top: 0.25rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}

        .hero-wrap {{
            padding: 2.5rem 2rem;
            border-radius: 24px;
            background: linear-gradient(135deg, rgba(124,58,237,0.22), rgba(59,130,246,0.12));
            border: 1px solid rgba(124,58,237,0.30);
            margin-bottom: 1.6rem;
        }}
        .hero-title {{
            font-family: 'Sora', sans-serif;
            font-size: 2.6rem;
            font-weight: 800;
            background: linear-gradient(90deg, #A78BFA, #60A5FA, #22D3AA);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.4rem;
        }}
        .hero-subtitle {{
            color: #C7CBD8;
            font-size: 1.05rem;
            max-width: 720px;
        }}

        .section-header {{
            font-family: 'Sora', sans-serif;
            font-weight: 700;
            font-size: 1.4rem;
            margin: 1.2rem 0 0.6rem 0;
            color: #E5E7EB;
            border-left: 4px solid {PRIMARY};
            padding-left: 0.7rem;
        }}

        .swot-card {{
            border-radius: 18px;
            padding: 1.2rem 1.4rem;
            backdrop-filter: blur(12px);
            border: 1px solid rgba(255,255,255,0.12);
            min-height: 180px;
        }}

        /* Buttons */
        .stButton > button {{
            background: linear-gradient(90deg, {PRIMARY}, {SECONDARY});
            color: white;
            border: none;
            border-radius: 12px;
            padding: 0.6rem 1.4rem;
            font-weight: 600;
            transition: all 0.2s ease;
            box-shadow: 0 4px 18px rgba(124, 58, 237, 0.35);
        }}
        .stButton > button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 26px rgba(124, 58, 237, 0.55);
        }}

        .badge {{
            display: inline-block;
            padding: 0.2rem 0.7rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            background: rgba(124, 58, 237, 0.20);
            border: 1px solid rgba(124, 58, 237, 0.45);
            color: #C4B5FD;
        }}

        div[data-testid="stExpander"] {{
            background: rgba(255,255,255,0.04);
            border-radius: 14px;
            border: 1px solid rgba(255,255,255,0.08);
        }}

        hr {{
            border-color: rgba(255,255,255,0.08) !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def sidebar_brand():
    with st.sidebar:
        st.markdown(
            """
            <div style="text-align:center; padding: 0.6rem 0 1.2rem 0;">
                <div style="font-size:2.2rem;">🚀</div>
                <div style="font-family:'Sora',sans-serif; font-weight:800; font-size:1.3rem;
                            background: linear-gradient(90deg,#A78BFA,#60A5FA);
                            -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                    StartupForge AI
                </div>
                <div style="color:#8B90A0; font-size:0.75rem;">Idea &rarr; Blueprint, instantly</div>
            </div>
            <hr>
            """,
            unsafe_allow_html=True,
        )


def init_page(page_title: str, icon: str = "🚀", layout: str = "wide"):
    """Call at the top of every page: sets config, applies CSS, renders sidebar brand."""
    st.set_page_config(page_title=f"{page_title} · StartupForge AI", page_icon=icon, layout=layout)
    apply_custom_css()
    sidebar_brand()


def hero_section(title: str, subtitle: str, emoji: str = "🚀"):
    st.markdown(
        f"""
        <div class="hero-wrap">
            <div class="hero-title">{emoji} {title}</div>
            <div class="hero-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(text: str):
    st.markdown(f'<div class="section-header">{text}</div>', unsafe_allow_html=True)


def metric_card(label: str, value: str, col=None):
    target = col if col is not None else st
    target.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">{value}</div>
            <div class="metric-label">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def glass_card(title: str, content_html: str, icon: str = "📌"):
    st.markdown(
        f"""
        <div class="glass-card">
            <div style="font-weight:700; font-size:1.05rem; margin-bottom:0.5rem;">{icon} {title}</div>
            <div style="color:#D1D5DB; font-size:0.92rem; line-height:1.55;">{content_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def swot_card(title: str, items, color: str, icon: str):
    items_html = "".join(f"<li style='margin-bottom:6px;'>{i}</li>" for i in items) if items else "<li>No data yet.</li>"
    st.markdown(
        f"""
        <div class="swot-card" style="background: rgba({color}, 0.14); border-color: rgba({color}, 0.45);">
            <div style="font-weight:800; font-size:1.05rem; margin-bottom:0.5rem;">{icon} {title}</div>
            <ul style="padding-left:1.1rem; color:#E5E7EB; font-size:0.9rem;">{items_html}</ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


def empty_state(message: str, emoji: str = "🗂️"):
    st.markdown(
        f"""
        <div class="glass-card" style="text-align:center; padding:3rem 1rem;">
            <div style="font-size:2.4rem;">{emoji}</div>
            <div style="color:#9CA3AF; margin-top:0.6rem;">{message}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def badge(text: str):
    return f'<span class="badge">{text}</span>'


def error_banner(message: str):
    st.error(f"⚠️ {message}")


def info_banner(message: str):
    st.info(f"ℹ️ {message}")


def success_banner(message: str):
    st.success(f"✅ {message}")
