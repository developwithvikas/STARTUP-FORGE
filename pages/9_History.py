import streamlit as st

from components.ui_components import init_page, hero_section, section_header, glass_card, empty_state, success_banner
from utils.file_handlers import load_history, delete_project, get_project

init_page("History", icon="🗂️")
hero_section("Project History", "Browse, revisit, and manage every project you've generated.", emoji="🗂️")

history = load_history()

if not history:
    empty_state("No projects yet. Head to Generate Blueprint to create your first one.")
    st.stop()

search = st.text_input("🔍 Search by name or industry", "")
filtered = [
    p for p in history
    if search.lower() in p.get("name", "").lower() or search.lower() in p.get("industry", "").lower()
] if search else history

section_header(f"📁 {len(filtered)} Project(s)")

for p in filtered:
    with st.expander(f"🏢 {p.get('name')} — {p.get('industry', '—')} · {p.get('created_at', '')[:10]}"):
        c1, c2 = st.columns([3, 1])
        with c1:
            st.markdown(f"**Idea:** {p.get('idea', '—')}")
            st.markdown(f"**Country:** {p.get('country', '—')} &nbsp;|&nbsp; **Target Customers:** {p.get('target_customers', '—')}")
            st.markdown(f"**Budget:** {p.get('budget', '—')} &nbsp;|&nbsp; **Stage:** {p.get('stage', '—')}")
            modules = []
            if p.get("blueprint"):
                modules.append("Blueprint")
            if p.get("market_research"):
                modules.append("Market Research")
            if p.get("bmc"):
                modules.append("Business Model Canvas")
            if p.get("swot"):
                modules.append("SWOT")
            if p.get("financials"):
                modules.append("Financials")
            if p.get("pitch_deck"):
                modules.append("Pitch Deck")
            st.markdown("**Generated modules:** " + (", ".join(modules) if modules else "None yet"))

            if p.get("blueprint"):
                with st.popover("View Executive Summary"):
                    st.write(p["blueprint"].get("executive_summary", "—"))
        with c2:
            if st.button("🗑️ Delete", key=f"del_{p['id']}", use_container_width=True):
                delete_project(p["id"])
                success_banner(f"Deleted '{p.get('name')}'.")
                st.rerun()
