"""On-demand text generation for Sources and Automations."""

import json
from urllib.parse import quote, urlsplit

import httpx

from backend.plugins.base import DeviceDefinition, DevicePlugin, FieldType, action, option, output
from backend.plugins.data_sources.http_json.request import request_sample

PROVIDERS = {
    "openai": "OpenAI",
    "anthropic": "Anthropic",
    "google": "Google Gemini",
    "openrouter": "OpenRouter",
    "local": "Local (OpenAI-compatible)",
}
ENDPOINTS = {
    "openai": "https://api.openai.com/v1/chat/completions",
    "anthropic": "https://api.anthropic.com/v1/messages",
    "google": "https://generativelanguage.googleapis.com/v1beta/models/",
    "openrouter": "https://openrouter.ai/api/v1/chat/completions",
}
RESULT = (
    output("text", "Generated text", FieldType.TEXT),
    output("json", "Parsed JSON", FieldType.JSON),
    output("model", "Model", FieldType.TEXT),
)


class AiSource:
    def __init__(self, options):
        self.options = {**{field["name"]: field["default"] for field in PLUGIN.devices[0].options_schema}, **options}
        self.provider = self.options["provider"]
        self.model = self.options["model"].strip()
        if self.provider not in PROVIDERS:
            raise ValueError("Select an AI provider")
        if not self.model or len(self.model) > 200:
            raise ValueError("Enter a model ID of up to 200 characters")
        if not 1 <= self.options["max_tokens"] <= 32768:
            raise ValueError("Maximum output tokens must be between 1 and 32768")
        if not 1 <= self.options["timeout_seconds"] <= 60:
            raise ValueError("Timeout must be between 1 and 60 seconds")
        self.url = ENDPOINTS.get(self.provider)
        if self.provider == "local":
            base_url = self.options["base_url"].strip().rstrip("/")
            parsed = urlsplit(base_url)
            if (parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username is not None
                    or parsed.query or parsed.fragment):
                raise ValueError("Enter a local API base URL with HTTP or HTTPS and no embedded credentials")
            self.url = base_url + "/chat/completions"
        elif self.provider == "google":
            self.url += quote(self.model.removeprefix("models/"), safe="") + ":generateContent"

    def pinpilot_action(self, name, parameters):
        prompt = parameters.get("prompt", "").strip() or self.options["prompt"].strip()
        if not prompt:
            raise ValueError("Enter a prompt in the source or supply one in the workflow step")
        if parameters.get("context") is not None:
            context = json.dumps(parameters["context"], ensure_ascii=False, allow_nan=False)
            prompt = f"{prompt}\n\nContext (JSON):\n{context}"
        system = self.options["system_prompt"].strip()
        if len(prompt) + len(system) > 64_000:
            raise ValueError("Prompt, instructions, and context must fit within 64,000 characters")
        credential_id = self.options["credential_id"]
        if not credential_id and self.provider != "local":
            raise ValueError("Select a saved API key for this AI provider")
        limit = self.options["max_tokens"]
        messages = [{"role": "user", "content": prompt}]
        request = {
            "url": self.url, "method": "POST", "timeout_seconds": self.options["timeout_seconds"],
            "credential_id": credential_id, "auth_type": "bearer" if credential_id else "none",
        }
        if self.provider == "anthropic":
            request.update(auth_type="api_key", api_key_name="x-api-key",
                           headers_json={"anthropic-version": "2023-06-01"})
            body = {"model": self.model, "messages": messages, "max_tokens": limit}
            if system:
                body["system"] = system
        elif self.provider == "google":
            request.update(auth_type="api_key", api_key_name="x-goog-api-key")
            body = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"maxOutputTokens": limit}}
            if system:
                body["systemInstruction"] = {"parts": [{"text": system}]}
        else:
            if system:
                messages.insert(0, {"role": "system", "content": system})
            limit_key = "max_completion_tokens" if self.provider == "openai" else "max_tokens"
            body = {"model": self.model, "messages": messages, limit_key: limit}
        try:
            sample = request_sample({**request, "body_json": body})
        except httpx.HTTPError as exc:
            raise ValueError(f"{PROVIDERS[self.provider]} request failed ({type(exc).__name__})") from None
        except (OSError, ValueError) as exc:
            raise ValueError(f"{PROVIDERS[self.provider]}: {exc}") from None
        if not sample["ok"]:
            raise ValueError(f"{PROVIDERS[self.provider]} returned HTTP {sample['status_code']}")
        return self.result(sample["data"])

    def result(self, data):
        try:
            if self.provider == "anthropic":
                text = "".join(part["text"] for part in data["content"] if part["type"] == "text")
            elif self.provider == "google":
                text = "".join(part["text"] for part in data["candidates"][0]["content"]["parts"]
                               if "text" in part and not part.get("thought"))
            else:
                text = data["choices"][0]["message"]["content"]
            if not isinstance(text, str) or not text.strip():
                raise ValueError
        except (KeyError, IndexError, TypeError, ValueError):
            raise ValueError(f"{PROVIDERS[self.provider]} returned no generated text") from None
        try:
            parsed = json.loads(text)
            json.dumps(parsed, allow_nan=False)
        except (ValueError, RecursionError):
            parsed = None
        return {"text": text, "json": parsed, "model": data.get("model") or data.get("modelVersion") or self.model}


def create_ai(*, pins, options, on_event):
    return AiSource(options)


def preview(kind, options):
    return AiSource(options).pinpilot_action("generate", {})


PLUGIN = DevicePlugin(
    plugin_id="pinpilot-ai",
    name="AI generation source",
    version="1.0.0",
    devices=(DeviceDefinition(
        kind="ai_source",
        name="AI generation",
        direction="source",
        interface="virtual",
        pins=0,
        description="Generate text on demand with a cloud or local model. Use the result in later workflow steps.",
        icon="✦",
        preview=True,
        poll_interval_ms=0,
        options_schema=(
            option("provider", "Provider", FieldType.SELECT, "openai",
                   options=[{"value": key, "label": label} for key, label in PROVIDERS.items()]),
            option("model", "Model ID", FieldType.TEXT, "", required=True),
            option("base_url", "API base URL", FieldType.TEXT, "http://127.0.0.1:11434/v1",
                   show_if={"field": "provider", "equals": "local"}),
            option("credential_id", "Saved API key", FieldType.TEXT, "", saved_credential=True),
            option("system_prompt", "System instructions", FieldType.TEXT, "", multiline=True),
            option("prompt", "Default prompt", FieldType.TEXT, "", multiline=True,
                   help="Used for previews and when a workflow step leaves its prompt empty."),
            option("max_tokens", "Maximum output tokens", FieldType.INTEGER, 1024, min=1, max=32768),
            option("timeout_seconds", "Timeout (seconds)", FieldType.INTEGER, 30, min=1, max=60),
        ),
        actions=({**action("generate", "Generate with AI", (
            {"name": "prompt", "label": "Prompt", "type": FieldType.TEXT, "required": False, "multiline": True},
            {"name": "context", "label": "Context for the prompt", "type": FieldType.JSON,
             "required": False, "nullable": True, "raw_text": True, "bind_entries": True},
        )), "result": list(RESULT), "publish_result": True, "edit_source": True},),
        outputs=RESULT,
        factory=create_ai,
    ),),
)
