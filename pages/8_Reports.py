import os
import streamlit as st

from components.ui_components import init_page, hero_section, section_header, glass_card, success_banner, empty_state, info_banner
from utils.file_handlers import load_history
from utils.pdf_generator import generate_report_pdf

init_page("Reports", icon="📑")
hero_section("Business Report Generator", "Compile everything you've generated into one polished PDF report.", emoji="📑")

history = load_history()

if not history:
    empty_state("Nothing to report on yet. Generate a blueprint first.")
    st.stop()

options = {f"{p['name']} ({p['id']})": p["id"] for p in history}
selected_label = st.selectbox("Select a project", list(options.keys()))
project_id = options[selected_label]
project = next(p for p in history if p["id"] == project_id)

section_header("📦 Included in This Report")
modules = [
    ("Executive Summary & Blueprint", bool(project.get("blueprint"))),
    ("Business Model Canvas", bool(project.get("bmc"))),
    ("SWOT Analysis", bool(project.get("swot"))),
    ("Financial Overview", bool(project.get("financials"))),
]
cols = st.columns(len(modules))
for col, (label, ready) in zip(cols, modules):
    with col:
        glass_card(label, "✅ Ready" if ready else "⏳ Not generated yet — visit that page first", icon="📌")

if not any(ready for _, ready in modules):
    info_banner("Generate at least one module (Blueprint, BMC, SWOT, or Financials) before creating a report.")
else:
    if st.button("📑 Generate Full PDF Report", use_container_width=True):
        output_dir = "/tmp/startupforge_exports"
        os.makedirs(output_dir, exist_ok=True)
        pdf_path = os.path.join(output_dir, f"{project['name'].replace(' ', '_')}_report.pdf")
        generate_report_pdf(project, pdf_path)
        with open(pdf_path, "rb") as f:
            st.session_state["_report_pdf_bytes"] = f.read()
        st.session_state["_report_pdf_name"] = os.path.basename(pdf_path)
        success_banner("Report generated below.")

    if st.session_state.get("_report_pdf_bytes"):
        st.download_button(
            "⬇️ Download Full Business Report (PDF)",
            data=st.session_state["_report_pdf_bytes"],
            file_name=st.session_state.get("_report_pdf_name", "report.pdf"),
            mime="application/pdf",
            use_container_width=True,
        )
