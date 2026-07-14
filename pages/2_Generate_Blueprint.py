import streamlit as st

from components.ui_components import (
    init_page, hero_section, section_header, glass_card, error_banner, success_banner,
)
from utils.file_handlers import create_project, update_project
from utils.prompts import blueprint_prompt
from services.ibm_granite import get_client

init_page("Generate Blueprint", icon="🧠")
hero_section(
    "Generate Your Blueprint",
    "Describe your idea in a few fields and let Watsonx.ai draft a complete business blueprint.",
    emoji="🧠",
)

client = get_client()
if not client.is_configured():
    error_banner("Watsonx.ai isn't configured. Go to Settings first to add your API Key and Project ID.")

with st.form("blueprint_form"):
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Startup Name *", placeholder="e.g. Nimbus Health")
        idea = st.text_area("Startup Idea *", placeholder="Describe what your startup does in a few sentences...", height=120)
        industry = st.selectbox(
            "Industry *",
            ["AI & SaaS", "FinTech", "HealthTech", "EdTech", "E-commerce", "Climate Tech",
             "Cybersecurity", "Creator Economy", "Logistics", "Real Estate", "Food & Beverage", "Other"],
        )
        country = st.text_input("Country / Target Market *", placeholder="e.g. India")
    with col2:
        target_customers = st.text_input("Target Customers *", placeholder="e.g. Urban working professionals aged 25-40")
        budget = st.selectbox("Budget", ["Under $5K", "$5K - $25K", "$25K - $100K", "$100K - $500K", "$500K+"])
        stage = st.selectbox("Business Stage", ["Idea Stage", "Pre-Launch / MVP", "Early Traction", "Growth Stage"])

    submitted = st.form_submit_button("✨ Generate Blueprint", use_container_width=True)

if submitted:
    if not name or not idea or not country or not target_customers:
        error_banner("Please fill in all required fields marked with *.")
    else:
        base_project = {
            "name": name, "idea": idea, "industry": industry, "country": country,
            "target_customers": target_customers, "budget": budget, "stage": stage,
        }
        with st.spinner("🔮 Consulting Watsonx.ai and drafting your blueprint... this can take up to a minute."):
            result = client.generate_json(blueprint_prompt(base_project), max_tokens=2200)

        if not result["success"]:
            error_banner(result["error"])
            if result.get("raw"):
                with st.expander("Show raw AI response"):
                    st.code(result["raw"])
        else:
            project = create_project({**base_project, "blueprint": result["data"]})
            st.session_state["current_project_id"] = project["id"]
            success_banner(f"Blueprint generated for **{name}**! Saved to History.")
            st.session_state["_last_blueprint"] = project

if st.session_state.get("_last_blueprint"):
    project = st.session_state["_last_blueprint"]
    blueprint = project.get("blueprint", {})

    section_header("📄 Your Blueprint")
    labels = [
        ("executive_summary", "Executive Summary", "📋"),
        ("problem", "Problem", "🚩"),
        ("solution", "Solution", "💡"),
        ("unique_value_proposition", "Unique Value Proposition", "⭐"),
        ("target_market", "Target Market", "🎯"),
        ("customer_persona", "Customer Persona", "🧑‍💼"),
        ("revenue_model", "Revenue Model", "💰"),
        ("marketing_sales_strategy", "Marketing & Sales Strategy", "📣"),
        ("tech_stack", "Tech Stack", "🛠️"),
        ("roadmap", "Roadmap", "🗺️"),
        ("growth_strategy", "Growth Strategy", "📈"),
        ("risks", "Risks", "⚠️"),
        ("opportunities", "Opportunities", "🌱"),
        ("success_metrics", "Success Metrics", "📊"),
    ]
    cols = st.columns(2)
    for i, (key, label, icon) in enumerate(labels):
        value = blueprint.get(key, "—")
        if isinstance(value, list):
            value = "<br>".join(f"• {v}" for v in value)
        with cols[i % 2]:
            glass_card(label, str(value), icon=icon)

    st.info("👉 Head to **Market Research**, **Business Model Canvas**, **SWOT**, **Financial Planner**, "
            "and **Pitch Deck** in the sidebar to continue building this project.")
