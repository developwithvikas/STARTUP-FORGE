"""
app.py
-------
StartupForge AI — landing page / home dashboard.
Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from components.ui_components import (
    init_page, hero_section, section_header, metric_card, glass_card, empty_state,
)
from utils.file_handlers import get_stats, ensure_data_dir
from services.ibm_granite import get_client

ensure_data_dir()
init_page("Home", icon="🚀")

client = get_client()

hero_section(
    "StartupForge AI",
    "Turn any startup idea into a complete, investor-ready business blueprint in minutes — "
    "powered by IBM Watsonx.ai foundation models. Business model canvas, SWOT, market research, "
    "financial projections, and a pitch deck, all generated for you.",
    emoji="🚀",
)

if not client.is_configured():
    st.warning(
        "⚙️ Watsonx.ai isn't configured yet. Head to **Settings** in the sidebar to add your "
        "IBM Cloud API key and Project ID before generating a blueprint."
    )
else:
    st.success(f"✅ Connected to Watsonx.ai · Model: `{client.model_id}`")

stats = get_stats()

section_header("📊 Quick Statistics")
c1, c2, c3, c4 = st.columns(4)
metric_card("Total Projects", str(stats["total_projects"]), c1)
metric_card("Blueprints Generated", str(stats["completed_blueprints"]), c2)
metric_card("Financial Plans", str(stats["completed_financials"]), c3)
metric_card("Industries Explored", str(len(stats["industries"])), c4)

st.write("")
col_left, col_right = st.columns([1, 1])

with col_left:
    section_header("⚡ Quick Start")
    glass_card(
        "Start a New Blueprint",
        "Describe your idea and let AI build your full business blueprint — "
        "executive summary, target market, revenue model, roadmap, and more.",
        icon="🧠",
    )
    if st.button("🚀 Generate New Blueprint", use_container_width=True):
        st.switch_page("pages/2_Generate_Blueprint.py")

    st.write("")
    section_header("🔥 Trending Industries")
    trending = ["AI & SaaS", "FinTech", "HealthTech", "EdTech", "Climate Tech",
                "E-commerce", "Cybersecurity", "Creator Economy"]
    tag_html = " ".join(
        f'<span class="badge" style="margin:4px;">{t}</span>' for t in trending
    )
    st.markdown(f'<div class="glass-card">{tag_html}</div>', unsafe_allow_html=True)

with col_right:
    section_header("🕓 Recent Blueprints")
    if stats["recent"]:
        for p in stats["recent"]:
            glass_card(
                p.get("name", "Untitled"),
                f"Industry: {p.get('industry', '—')} · Stage: {p.get('stage', '—')}<br>"
                f"Created: {p.get('created_at', '—')[:10]}",
                icon="📁",
            )
    else:
        empty_state("No projects yet. Generate your first blueprint to see it here!", emoji="🗂️")

    if stats["industries"]:
        section_header("🏭 Popular Categories")
        df = pd.DataFrame(
            {"Industry": list(stats["industries"].keys()), "Projects": list(stats["industries"].values())}
        )
        fig = px.pie(
            df, names="Industry", values="Projects", hole=0.55,
            color_discrete_sequence=px.colors.sequential.Purp,
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#E5E7EB", legend=dict(orientation="h", y=-0.1),
            margin=dict(t=10, b=10, l=10, r=10), height=320,
        )
        st.plotly_chart(fig, use_container_width=True)

st.write("")
st.markdown(
    """
    <div style="text-align:center; color:#6B7280; font-size:0.8rem; padding-top:1rem;">
        StartupForge AI · Built with Streamlit + IBM Watsonx.ai · No data leaves your machine except AI calls
    </div>
    """,
    unsafe_allow_html=True,
)
