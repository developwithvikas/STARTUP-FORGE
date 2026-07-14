import streamlit as st
import pandas as pd
import plotly.express as px

from components.ui_components import init_page, hero_section, section_header, glass_card, error_banner, success_banner, empty_state
from utils.file_handlers import load_history, update_project
from utils.prompts import market_research_prompt
from services.ibm_granite import get_client

init_page("Market Research", icon="📈")
hero_section("Market Research", "AI-generated market sizing, trends, competitors, and opportunity analysis.", emoji="📈")

client = get_client()
history = load_history()

if not history:
    empty_state("Create a project first in Generate Blueprint before running market research.")
    st.stop()

options = {f"{p['name']} ({p['id']})": p["id"] for p in history}
selected_label = st.selectbox("Select a project", list(options.keys()))
project_id = options[selected_label]
project = next(p for p in history if p["id"] == project_id)

if st.button("🔍 Run Market Research", use_container_width=True):
    with st.spinner("📡 Analyzing market size, trends, and competitors..."):
        result = client.generate_json(market_research_prompt(project), max_tokens=2000)
    if not result["success"]:
        error_banner(result["error"])
        if result.get("raw"):
            with st.expander("Show raw AI response"):
                st.code(result["raw"])
    else:
        update_project(project_id, {"market_research": result["data"]})
        success_banner("Market research generated!")
        st.rerun()

project = next((p for p in load_history() if p["id"] == project_id), project)
research = project.get("market_research")

if research:
    section_header("🌍 Market Overview")
    c1, c2 = st.columns(2)
    with c1:
        glass_card("Market Size", str(research.get("market_size", "—")), icon="🌐")
    with c2:
        glass_card("Growth Rate", str(research.get("growth_rate", "—")), icon="📈")

    section_header("🚀 Key Trends")
    trends = research.get("key_trends", [])
    if trends:
        df = pd.DataFrame({"Trend": trends, "Relevance": [len(trends) - i for i in range(len(trends))]})
        fig = px.bar(df, x="Relevance", y="Trend", orientation="h", color="Relevance",
                     color_continuous_scale=px.colors.sequential.Blues)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#E5E7EB", showlegend=False, coloraxis_showscale=False,
                          margin=dict(t=10, b=10, l=10, r=10), height=320,
                          xaxis_title=None)
        st.plotly_chart(fig, use_container_width=True)

    section_header("🏁 Competitors")
    competitors = research.get("competitors", [])
    if competitors:
        cols = st.columns(min(3, len(competitors)) or 1)
        for i, comp in enumerate(competitors):
            with cols[i % len(cols)]:
                glass_card(comp.get("name", "Competitor"), comp.get("notes", ""), icon="🏢")

    col_a, col_b = st.columns(2)
    with col_a:
        section_header("😖 Customer Pain Points")
        for item in research.get("pain_points", []):
            glass_card("", item, icon="🔻")
    with col_b:
        section_header("🌱 Opportunities & Risks")
        for item in research.get("opportunities", []):
            glass_card("Opportunity", item, icon="✅")
        for item in research.get("risks", []):
            glass_card("Risk", item, icon="⚠️")
else:
    empty_state("No market research yet for this project. Click 'Run Market Research' above.")
