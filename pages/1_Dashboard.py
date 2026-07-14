import streamlit as st
import pandas as pd
import plotly.express as px

from components.ui_components import init_page, hero_section, section_header, metric_card, glass_card, empty_state
from utils.file_handlers import get_stats, load_history

init_page("Dashboard", icon="📊")
hero_section("Dashboard", "A bird's-eye view of everything you've built with StartupForge AI.", emoji="📊")

stats = get_stats()
history = load_history()

c1, c2, c3, c4 = st.columns(4)
metric_card("Total Projects", str(stats["total_projects"]), c1)
metric_card("Blueprints", str(stats["completed_blueprints"]), c2)
metric_card("Financial Plans", str(stats["completed_financials"]), c3)
metric_card("Industries", str(len(stats["industries"])), c4)

st.write("")

col1, col2 = st.columns([1.3, 1])

with col1:
    section_header("📁 All Projects")
    if not history:
        empty_state("Nothing here yet — generate your first blueprint!")
    else:
        for p in history:
            stage_badges = " · ".join(filter(None, [
                "Blueprint ✅" if p.get("blueprint") else None,
                "BMC ✅" if p.get("bmc") else None,
                "SWOT ✅" if p.get("swot") else None,
                "Market ✅" if p.get("market_research") else None,
                "Financials ✅" if p.get("financials") else None,
                "Pitch Deck ✅" if p.get("pitch_deck") else None,
            ])) or "No modules generated yet"
            glass_card(
                f"{p.get('name')}",
                f"Industry: {p.get('industry', '—')} · Country: {p.get('country', '—')}<br>"
                f"Created: {p.get('created_at', '—')}<br>"
                f"<span style='color:#9CA3AF;'>{stage_badges}</span>",
                icon="🏢",
            )

with col2:
    section_header("🏭 Industry Breakdown")
    if stats["industries"]:
        df = pd.DataFrame({"Industry": list(stats["industries"].keys()), "Count": list(stats["industries"].values())})
        fig = px.bar(df, x="Count", y="Industry", orientation="h", color="Count",
                     color_continuous_scale=px.colors.sequential.Purp)
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#E5E7EB", showlegend=False, coloraxis_showscale=False,
            margin=dict(t=10, b=10, l=10, r=10), height=340,
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        empty_state("Industry stats will appear here once you generate projects.")

    section_header("🎯 Popular Startup Categories")
    categories = ["AI Tools", "Marketplaces", "Subscription SaaS", "D2C Brands",
                  "Health & Wellness", "Fintech Apps", "Green Tech", "EdTech Platforms"]
    st.markdown(
        '<div class="glass-card">' + " ".join(f'<span class="badge" style="margin:4px;">{c}</span>' for c in categories) + "</div>",
        unsafe_allow_html=True,
    )
