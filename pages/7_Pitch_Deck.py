import os
import streamlit as st

from components.ui_components import init_page, hero_section, section_header, glass_card, error_banner, success_banner, empty_state
from utils.file_handlers import load_history, update_project
from utils.prompts import pitch_deck_prompt
from utils.pdf_generator import generate_pitch_deck_pdf
from services.ibm_granite import get_client

init_page("Pitch Deck", icon="🎤")
hero_section("Pitch Deck Generator", "Slide-by-slide investor pitch content, ready to present or export as PDF.", emoji="🎤")

client = get_client()
history = load_history()

if not history:
    empty_state("Create a project first in Generate Blueprint before building a pitch deck.")
    st.stop()

options = {f"{p['name']} ({p['id']})": p["id"] for p in history}
selected_label = st.selectbox("Select a project", list(options.keys()))
project_id = options[selected_label]
project = next(p for p in history if p["id"] == project_id)

if st.button("🎤 Generate Pitch Deck", use_container_width=True):
    with st.spinner("🎬 Scripting your investor pitch..."):
        result = client.generate_json(pitch_deck_prompt(project), max_tokens=1800)
    if not result["success"]:
        error_banner(result["error"])
        if result.get("raw"):
            with st.expander("Show raw AI response"):
                st.code(result["raw"])
    else:
        update_project(project_id, {"pitch_deck": result["data"]})
        success_banner("Pitch deck generated!")
        st.rerun()

project = next((p for p in load_history() if p["id"] == project_id), project)
deck = project.get("pitch_deck")

if deck:
    slides = [
        ("vision", "1 · Vision", "🔭"),
        ("problem", "2 · Problem", "🚩"),
        ("solution", "3 · Solution", "💡"),
        ("market", "4 · Market Opportunity", "🌍"),
        ("business_model", "5 · Business Model", "💰"),
        ("competition", "6 · Competitive Landscape", "🏁"),
        ("go_to_market", "7 · Go-To-Market Strategy", "📣"),
        ("financials", "8 · Financial Projections", "📊"),
    ]
    section_header("🖼️ Slide Outline")
    for key, label, icon in slides:
        glass_card(label, str(deck.get(key, "—")), icon=icon)

    section_header("⬇️ Export")
    if st.button("📄 Prepare PDF Download"):
        output_dir = "/tmp/startupforge_exports"
        os.makedirs(output_dir, exist_ok=True)
        pdf_path = os.path.join(output_dir, f"{project['name'].replace(' ', '_')}_pitch_deck.pdf")
        generate_pitch_deck_pdf(project, pdf_path)
        with open(pdf_path, "rb") as f:
            st.session_state["_pitch_pdf_bytes"] = f.read()
        st.session_state["_pitch_pdf_name"] = os.path.basename(pdf_path)
        success_banner("PDF ready below.")

    if st.session_state.get("_pitch_pdf_bytes"):
        st.download_button(
            "⬇️ Download Pitch Deck PDF",
            data=st.session_state["_pitch_pdf_bytes"],
            file_name=st.session_state.get("_pitch_pdf_name", "pitch_deck.pdf"),
            mime="application/pdf",
            use_container_width=True,
        )
else:
    empty_state("No pitch deck yet. Click the button above to generate one.")
