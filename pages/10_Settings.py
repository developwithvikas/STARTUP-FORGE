import streamlit as st

from components.ui_components import init_page, hero_section, section_header, glass_card, success_banner, error_banner, info_banner
from utils.file_handlers import load_env_settings, save_env_settings
from services.ibm_granite import refresh_client, get_client

init_page("Settings", icon="⚙️")
hero_section("Settings", "Configure your IBM Watsonx.ai connection. Values are saved to your local .env file.", emoji="⚙️")

current = load_env_settings()

info_banner(
    "Don't have credentials yet? Create a free IBM Cloud account, open a Watsonx.ai project, "
    "generate an API key under IAM > API keys, and copy your Project ID from the project's Manage tab."
)

with st.form("settings_form"):
    section_header("🔑 Credentials")
    api_key = st.text_input("IBM API Key", value=current.get("IBM_API_KEY", ""), type="password")
    project_id = st.text_input("Watsonx Project ID", value=current.get("IBM_PROJECT_ID", ""))
    region_options = [
        "https://au-syd.ml.cloud.ibm.com", "https://us-south.ml.cloud.ibm.com",
        "https://eu-de.ml.cloud.ibm.com", "https://eu-gb.ml.cloud.ibm.com",
        "https://jp-tok.ml.cloud.ibm.com",
    ]
    default_region = current.get("IBM_URL", region_options[0])
    region_index = region_options.index(default_region) if default_region in region_options else 0
    url = st.selectbox("Watsonx Region URL", region_options, index=region_index)

    section_header("🤖 Model")
    st.caption(
        "Not just Granite — any model available on your Watsonx.ai project works here. "
        "If Granite access or coins run out, switch to a Llama or Mistral model your project supports."
    )
    model_options = [
        "meta-llama/llama-3-3-70b-instruct",
        "meta-llama/llama-3-1-8b-instruct",
        "ibm/granite-13b-instruct-v2",
        "ibm/granite-3-8b-instruct",
        "ibm/granite-3-2-8b-instruct",
        "mistralai/mixtral-8x7b-instruct-v01",
        "Custom (type below)",
    ]
    current_model = current.get("IBM_MODEL_ID", model_options[0])
    model_index = model_options.index(current_model) if current_model in model_options else len(model_options) - 1
    model_id = st.selectbox("Model ID", model_options, index=model_index)
    custom_model = ""
    if model_id == "Custom (type below)":
        custom_model = st.text_input("Custom Model ID", value=current.get("IBM_MODEL_ID", ""))

    section_header("🎛️ Generation Parameters")
    c1, c2 = st.columns(2)
    with c1:
        temperature = st.slider("Temperature", 0.0, 1.0, float(current.get("IBM_TEMPERATURE", 0.7)), 0.05)
    with c2:
        max_tokens = st.number_input("Max New Tokens", min_value=256, max_value=4096,
                                      value=int(current.get("IBM_MAX_TOKENS", 2000)), step=128)

    saved = st.form_submit_button("💾 Save Settings", use_container_width=True)

if saved:
    final_model = custom_model.strip() if model_id == "Custom (type below)" and custom_model.strip() else (
        current.get("IBM_MODEL_ID", "meta-llama/llama-3-3-70b-instruct") if model_id == "Custom (type below)" else model_id
    )
    if not api_key or not project_id:
        error_banner("API Key and Project ID are required.")
    else:
        save_env_settings({
            "IBM_API_KEY": api_key,
            "IBM_PROJECT_ID": project_id,
            "IBM_URL": url,
            "IBM_MODEL_ID": final_model,
            "IBM_TEMPERATURE": temperature,
            "IBM_MAX_TOKENS": max_tokens,
        })
        refresh_client()
        success_banner("Settings saved! Your .env has been updated.")

section_header("🔌 Connection Status")
client = get_client()
if client.is_configured():
    glass_card("Watsonx.ai", f"Configured · Model: <code>{client.model_id}</code> · Region: {client.url}", icon="✅")
    if st.button("Test Connection"):
        with st.spinner("Pinging Watsonx.ai..."):
            result = client.generate_text("Reply with just the word: OK", max_tokens=10, temperature=0)
        if result["success"]:
            success_banner(f"Connected! Model responded: {result['text'][:100]}")
        else:
            error_banner(result["error"])
else:
    glass_card("Watsonx.ai", "Not configured yet. Fill in the form above and save.", icon="⚠️")
