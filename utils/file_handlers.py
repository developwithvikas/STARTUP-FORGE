"""
utils/file_handlers.py
------------------------
All local persistence for StartupForge AI. No SQL — everything lives in
flat JSON files under /data. Simple, dependency-free, portable.
"""

import json
import os
import uuid
from datetime import datetime

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT_DIR, "data")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")


def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "w") as f:
            json.dump([], f)


def load_history():
    ensure_data_dir()
    try:
        with open(HISTORY_FILE, "r") as f:
            content = f.read().strip()
            if not content:
                return []
            return json.loads(content)
    except (json.JSONDecodeError, FileNotFoundError):
        return []


def save_history(history):
    ensure_data_dir()
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2, default=str)


def create_project(base_info: dict):
    """Create a brand new project record and persist it at the top of history."""
    history = load_history()
    now = datetime.now().isoformat(timespec="seconds")
    project = {
        "id": uuid.uuid4().hex[:10],
        "created_at": now,
        "updated_at": now,
        "name": base_info.get("name", "Untitled Startup"),
        "idea": base_info.get("idea", ""),
        "industry": base_info.get("industry", "Other"),
        "country": base_info.get("country", ""),
        "target_customers": base_info.get("target_customers", ""),
        "budget": base_info.get("budget", ""),
        "stage": base_info.get("stage", ""),
        "blueprint": base_info.get("blueprint", None),
        "market_research": base_info.get("market_research", None),
        "bmc": base_info.get("bmc", None),
        "swot": base_info.get("swot", None),
        "financials": base_info.get("financials", None),
        "pitch_deck": base_info.get("pitch_deck", None),
    }
    history.insert(0, project)
    save_history(history)
    return project


def update_project(project_id: str, updates: dict):
    history = load_history()
    for p in history:
        if p["id"] == project_id:
            p.update(updates)
            p["updated_at"] = datetime.now().isoformat(timespec="seconds")
            save_history(history)
            return p
    return None


def get_project(project_id: str):
    for p in load_history():
        if p["id"] == project_id:
            return p
    return None


def delete_project(project_id: str):
    history = load_history()
    history = [p for p in history if p["id"] != project_id]
    save_history(history)


def get_stats():
    history = load_history()
    industries = {}
    for p in history:
        ind = p.get("industry") or "Other"
        industries[ind] = industries.get(ind, 0) + 1

    completed_blueprints = sum(1 for p in history if p.get("blueprint"))
    completed_financials = sum(1 for p in history if p.get("financials"))

    return {
        "total_projects": len(history),
        "industries": industries,
        "recent": history[:5],
        "completed_blueprints": completed_blueprints,
        "completed_financials": completed_financials,
    }


def load_env_settings():
    """Read current .env values (for pre-filling the Settings form)."""
    from dotenv import dotenv_values

    env_path = os.path.join(ROOT_DIR, ".env")
    if not os.path.exists(env_path):
        return {}
    return dotenv_values(env_path)


def save_env_settings(values: dict):
    """Write/update key-value pairs into the .env file, creating it if needed."""
    from dotenv import set_key

    env_path = os.path.join(ROOT_DIR, ".env")
    if not os.path.exists(env_path):
        open(env_path, "a").close()
    for key, value in values.items():
        set_key(env_path, key, str(value))
