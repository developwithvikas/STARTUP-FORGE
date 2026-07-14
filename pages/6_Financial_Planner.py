import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from components.ui_components import init_page, hero_section, section_header, metric_card, error_banner, success_banner, empty_state
from utils.file_handlers import load_history, update_project
from utils.prompts import financials_prompt
from services.ibm_granite import get_client

init_page("Financial Planner", icon="💰")
hero_section("Financial Planner", "Startup costs, monthly burn, revenue projections, and break-even — visualized.", emoji="💰")

client = get_client()
history = load_history()

if not history:
    empty_state("Create a project first in Generate Blueprint before planning finances.")
    st.stop()

options = {f"{p['name']} ({p['id']})": p["id"] for p in history}
selected_label = st.selectbox("Select a project", list(options.keys()))
project_id = options[selected_label]
project = next(p for p in history if p["id"] == project_id)

if st.button("💰 Generate Financial Plan", use_container_width=True):
    with st.spinner("📐 Crunching the numbers..."):
        result = client.generate_json(financials_prompt(project), max_tokens=1600)
    if not result["success"]:
        error_banner(result["error"])
        if result.get("raw"):
            with st.expander("Show raw AI response"):
                st.code(result["raw"])
    else:
        update_project(project_id, {"financials": result["data"]})
        success_banner("Financial plan generated!")
        st.rerun()

project = next((p for p in load_history() if p["id"] == project_id), project)
fin = project.get("financials")


def _num(v, default=0):
    try:
        return float(str(v).replace(",", "").replace("$", "").strip())
    except (ValueError, TypeError):
        return default


if fin:
    currency = fin.get("currency", "USD")
    section_header(f"📌 Key Numbers ({currency})")
    c1, c2, c3, c4 = st.columns(4)
    metric_card("Startup Cost", f"{_num(fin.get('startup_cost')):,.0f}", c1)
    metric_card("Monthly Expenses", f"{_num(fin.get('monthly_expenses')):,.0f}", c2)
    metric_card("Expected Revenue", f"{_num(fin.get('expected_revenue')):,.0f}", c3)
    metric_card("Break-even (months)", f"{_num(fin.get('break_even_months')):,.0f}", c4)

    st.write("")
    col1, col2 = st.columns(2)

    with col1:
        section_header("🥧 Monthly Cost Breakdown")
        breakdown = fin.get("cost_breakdown", {})
        if isinstance(breakdown, dict) and breakdown:
            df = pd.DataFrame({"Category": list(breakdown.keys()), "Amount": [_num(v) for v in breakdown.values()]})
            fig = px.pie(df, names="Category", values="Amount", hole=0.5,
                         color_discrete_sequence=px.colors.sequential.Purp)
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font_color="#E5E7EB", margin=dict(t=10, b=10, l=10, r=10), height=340,
                              legend=dict(orientation="h", y=-0.15))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No detailed cost breakdown returned.")

    with col2:
        section_header("📊 Revenue vs Expenses (Projected)")
        monthly_exp = _num(fin.get("monthly_expenses"))
        monthly_rev_target = _num(fin.get("expected_revenue"))
        months = list(range(1, 13))
        ramp_revenue = [round(monthly_rev_target * (m / 12) ** 1.3) for m in months]
        expenses = [monthly_exp for _ in months]
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=months, y=ramp_revenue, name="Revenue", mode="lines+markers",
                                   line=dict(color="#60A5FA", width=3)))
        fig2.add_trace(go.Scatter(x=months, y=expenses, name="Expenses", mode="lines+markers",
                                   line=dict(color="#F87171", width=3, dash="dash")))
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                           font_color="#E5E7EB", margin=dict(t=10, b=10, l=10, r=10), height=340,
                           xaxis_title="Month", yaxis_title=currency,
                           legend=dict(orientation="h", y=-0.2))
        st.plotly_chart(fig2, use_container_width=True)

    section_header("💡 Funding Suggestions & ROI")
    c1, c2 = st.columns([2, 1])
    with c1:
        suggestions = fin.get("funding_suggestions", [])
        if isinstance(suggestions, list):
            for s in suggestions:
                st.markdown(f"- {s}")
        else:
            st.write(suggestions)
    with c2:
        metric_card("Estimated ROI (Yr 1)", f"{_num(fin.get('roi_percent')):,.1f}%")
else:
    empty_state("No financial plan yet. Click the button above to generate one.")
