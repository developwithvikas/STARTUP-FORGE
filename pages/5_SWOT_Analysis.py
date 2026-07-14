import streamlit as st

from components.ui_components import init_page, hero_section, section_header, swot_card, error_banner, success_banner, empty_state
from utils.file_handlers import load_history, update_project
from utils.prompts import swot_prompt
from services.ibm_granite import get_client

init_page("SWOT Analysis", icon="🎯")
hero_section("SWOT Analysis", "Strengths, Weaknesses, Opportunities, and Threats — mapped out by AI.", emoji="🎯")

client = get_client()
history = load_history()

if not history:
    empty_state("Create a project first in Generate Blueprint before running a SWOT analysis.")
    st.stop()

options = {f"{p['name']} ({p['id']})": p["id"] for p in history}
selected_label = st.selectbox("Select a project", list(options.keys()))
project_id = options[selected_label]
project = next(p for p in history if p["id"] == project_id)

if st.button("🎯 Generate SWOT Analysis", use_container_width=True):
    with st.spinner("🧠 Weighing strengths against threats..."):
        result = client.generate_json(swot_prompt(project), max_tokens=1500)
    if not result["success"]:
        error_banner(result["error"])
        if result.get("raw"):
            with st.expander("Show raw AI response"):
                st.code(result["raw"])
    else:
        update_project(project_id, {"swot": result["data"]})
        success_banner("SWOT analysis generated!")
        st.rerun()

project = next((p for p in load_history() if p["id"] == project_id), project)
swot = project.get("swot")

if swot:
    section_header("🧭 SWOT Matrix")
    row1 = st.columns(2)
    with row1[0]:
        swot_card("Strengths", swot.get("strengths", []), "34,197,94", "💪")
    with row1[1]:
        swot_card("Weaknesses", swot.get("weaknesses", []), "248,113,113", "⚠️")

    row2 = st.columns(2)
    with row2[0]:
        swot_card("Opportunities", swot.get("opportunities", []), "59,130,246", "🌱")
    with row2[1]:
        swot_card("Threats", swot.get("threats", []), "251,191,36", "🔥")
else:
    empty_state("No SWOT analysis yet. Click the button above to generate one.")
