import base64
import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen
from linkr_mcp.config import MODEL_PROVIDERS, MODELS


class VisionModelError(RuntimeError):
    """Raised when a vision model request fails."""


def _model_config(model_key: str) -> tuple[dict[str, str], str]:
    if model_key not in MODELS:
        raise VisionModelError(f"Unknown model key: {model_key}")
    model = MODELS[model_key]
    provider_key = model["provider"]
    if provider_key not in MODEL_PROVIDERS:
        raise VisionModelError(f"Unknown provider key: {provider_key}")
    return MODEL_PROVIDERS[provider_key], model["model"]


def ask_vision_model(model_key: str, prompt: str, image: bytes, max_tokens: int = 1024) -> dict[str, Any]:
    provider, model_name = _model_config(model_key)
    image_base64 = base64.b64encode(image).decode("ascii")
    payload = {
        "model": model_name,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"},
                    },
                ],
            }
        ],
        "max_tokens": max_tokens,
    }
    request = Request(
        urljoin(provider["api"].rstrip("/") + "/", "chat/completions"),
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {provider['key']}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=120) as response:
            raw = response.read().decode("utf-8", errors="replace")
    except HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        raise VisionModelError(f"Vision model request failed: HTTP {error.code}: {body}") from error
    except URLError as error:
        raise VisionModelError(f"Vision model request failed: {error.reason}") from error

    try:
        result = json.loads(raw)
    except json.JSONDecodeError as error:
        raise VisionModelError(f"Vision model returned invalid JSON: {raw}") from error

    try:
        answer = result["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as error:
        raise VisionModelError(f"Vision model returned unexpected response: {result}") from error

    return {
        "provider": provider.get("name"),
        "model": model_name,
        "answer": answer,
        "raw": result,
    }
