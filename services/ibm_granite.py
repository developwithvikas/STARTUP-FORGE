"""
services/ibm_granite.py
------------------------
Reusable client for IBM Watsonx.ai's CHAT inference REST API
(`/ml/v1/text/chat`), which is what current Watsonx.ai projects/accounts are
provisioned against (confirmed via this project's own "View code" sample).

Despite the filename (kept for continuity with the original brief), this
client is MODEL-AGNOSTIC: it works with Meta Llama, IBM Granite, Mistral, or
any other chat/instruct foundation model available on your Watsonx.ai
project. Just change IBM_MODEL_ID in your .env file — no code changes
required.

No LangChain / heavy SDKs are used — this is a direct `requests`-based
implementation of the Watsonx.ai IAM auth + chat inference flow.
"""

import os
import json
import time
import requests
from dotenv import load_dotenv

load_dotenv()

IAM_TOKEN_URL = "https://iam.cloud.ibm.com/identity/token"


class WatsonxError(Exception):
    """Raised for authentication-level failures talking to IBM Cloud IAM."""
    pass


class WatsonxClient:
    """Thin wrapper around the Watsonx.ai `/ml/v1/text/chat` endpoint."""

    def __init__(self):
        self.reload_config()

    def reload_config(self):
        """Re-read credentials from the environment (used after Settings save)."""
        load_dotenv(override=True)
        self.api_key = os.getenv("IBM_API_KEY", "").strip()
        self.project_id = os.getenv("IBM_PROJECT_ID", "").strip()
        self.url = os.getenv("IBM_URL", "https://au-syd.ml.cloud.ibm.com").strip()
        self.model_id = os.getenv("IBM_MODEL_ID", "meta-llama/llama-3-3-70b-instruct").strip()
        try:
            self.temperature = float(os.getenv("IBM_TEMPERATURE", "0.7"))
        except ValueError:
            self.temperature = 0.7
        try:
            self.max_tokens = int(os.getenv("IBM_MAX_TOKENS", "2000"))
        except ValueError:
            self.max_tokens = 2000
        self._token = None
        self._token_expiry = 0

    def is_configured(self):
        return bool(self.api_key and self.project_id)

    def _get_token(self):
        """Exchange the IBM Cloud API key for a short-lived IAM bearer token."""
        if self._token and time.time() < self._token_expiry - 60:
            return self._token
        try:
            resp = requests.post(
                IAM_TOKEN_URL,
                data={
                    "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
                    "apikey": self.api_key,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=30,
            )
        except requests.exceptions.RequestException as e:
            raise WatsonxError(f"Could not reach IBM IAM auth service: {e}")

        if resp.status_code != 200:
            raise WatsonxError(
                f"IBM IAM authentication failed (HTTP {resp.status_code}). "
                f"Double-check IBM_API_KEY in Settings. Details: {resp.text[:250]}"
            )

        data = resp.json()
        self._token = data["access_token"]
        self._token_expiry = time.time() + data.get("expires_in", 3600)
        return self._token

    def generate_text(self, prompt, max_tokens=None, temperature=None, system_prompt=None):
        """
        Send a prompt to Watsonx.ai's chat endpoint and return:
            {"success": bool, "error": str|None, "text": str}
        Never raises — all failure modes are captured and returned so the UI
        can render a friendly banner instead of crashing.
        """
        if not self.is_configured():
            return {
                "success": False,
                "error": (
                    "IBM Watsonx.ai is not configured yet. Go to Settings and add "
                    "your API Key and Project ID."
                ),
                "text": "",
            }

        try:
            token = self._get_token()
        except WatsonxError as e:
            return {"success": False, "error": str(e), "text": ""}

        endpoint = f"{self.url.rstrip('/')}/ml/v1/text/chat?version=2023-05-29"

        messages = []
        messages.append({
            "role": "system",
            "content": system_prompt or (
                "You are a precise, expert business and startup strategy assistant. "
                "Follow the user's formatting instructions exactly."
            ),
        })
        messages.append({
            "role": "user",
            "content": [{"type": "text", "text": prompt}],
        })

        payload = {
            "messages": messages,
            "project_id": self.project_id,
            "model_id": self.model_id,
            "frequency_penalty": 0,
            "max_tokens": max_tokens or self.max_tokens,
            "presence_penalty": 0,
            "temperature": temperature if temperature is not None else self.temperature,
            "top_p": 1,
        }
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        try:
            resp = requests.post(endpoint, headers=headers, json=payload, timeout=120)
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": "The request to Watsonx.ai timed out. Please try again.",
                "text": "",
            }
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": f"Network error contacting Watsonx.ai: {e}", "text": ""}

        if resp.status_code == 401:
            return {"success": False, "error": "Authentication rejected. Check your API key / permissions.", "text": ""}
        if resp.status_code == 403:
            return {
                "success": False,
                "error": (
                    f"Access denied (HTTP 403): {resp.text[:300]} — this usually means the API key's "
                    "identity isn't a member of this project, or the project_id/region don't match "
                    "the account that owns the key."
                ),
                "text": "",
            }
        if resp.status_code == 404:
            return {
                "success": False,
                "error": (
                    f"Model '{self.model_id}' or endpoint not found (HTTP 404). "
                    "This usually means the model isn't available on your plan/region, "
                    "or coins/entitlement ran out. Try switching IBM_MODEL_ID in Settings "
                    "to another available model."
                ),
                "text": "",
            }
        if resp.status_code == 429:
            return {"success": False, "error": "Rate limit or quota exceeded on Watsonx.ai. Please wait and retry.", "text": ""}
        if resp.status_code != 200:
            return {
                "success": False,
                "error": f"Watsonx.ai API error (HTTP {resp.status_code}): {resp.text[:300]}",
                "text": "",
            }

        try:
            data = resp.json()
            generated = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, json.JSONDecodeError) as e:
            return {"success": False, "error": f"Unexpected response format from Watsonx.ai: {e}", "text": ""}

        return {"success": True, "error": None, "text": generated.strip()}

    def generate_json(self, prompt, max_tokens=None, temperature=None):
        """
        Same as generate_text but asks for strict JSON and parses it, cleaning
        up common formatting artifacts (markdown fences, stray preambles).
        Returns {"success", "error", "data", "raw"}.
        """
        strict_prompt = (
            prompt.strip()
            + "\n\nRespond with ONLY a single valid JSON object. "
              "No markdown code fences, no explanations, no text before or after the JSON."
        )
        result = self.generate_text(
            strict_prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            system_prompt=(
                "You are a precise business strategy assistant. You respond ONLY with a single "
                "valid JSON object and nothing else — no markdown fences, no commentary."
            ),
        )
        if not result["success"]:
            return {"success": False, "error": result["error"], "data": None, "raw": ""}

        raw = result["text"].strip()
        cleaned = raw
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            if cleaned.lower().startswith("json"):
                cleaned = cleaned[4:]
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            cleaned = cleaned[start : end + 1]

        try:
            parsed = json.loads(cleaned)
            return {"success": True, "error": None, "data": parsed, "raw": raw}
        except json.JSONDecodeError as e:
            return {
                "success": False,
                "error": f"The AI response could not be parsed as JSON ({e}). Try generating again.",
                "data": None,
                "raw": raw,
            }


_client_instance = None


def get_client():
    """Singleton accessor so we don't re-read the env on every call."""
    global _client_instance
    if _client_instance is None:
        _client_instance = WatsonxClient()
    return _client_instance


def refresh_client():
    """Call after Settings page saves new credentials."""
    global _client_instance
    _client_instance = WatsonxClient()
    return _client_instance
