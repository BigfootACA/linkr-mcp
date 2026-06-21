import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen
from linkr_mcp.config import LINKR_API_KEY, LINKR_HOST


class LinkrClientError(RuntimeError):
    """Raised when Linkr API request fails."""


def _api_url(path: str) -> str:
    return urljoin(LINKR_HOST.rstrip("/") + "/", path.lstrip("/"))


def _auth_headers(extra_headers: dict[str, str] | None = None) -> dict[str, str]:
    headers = {"Authorization": f"token {LINKR_API_KEY}"}
    if extra_headers:
        headers.update(extra_headers)
    return headers


def get_snapshot_bytes() -> bytes:
    request = Request(
        _api_url("/api/public/snapshot"),
        headers=_auth_headers(),
        method="GET",
    )
    try:
        with urlopen(request, timeout=30) as response:
            return response.read()
    except HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        raise LinkrClientError(f"Snapshot request failed: HTTP {error.code}: {body}") from error
    except URLError as error:
        raise LinkrClientError(f"Snapshot request failed: {error.reason}") from error


def send_control_events(events: list[list[Any]]) -> dict[str, Any]:
    payload = json.dumps({"events": events}).encode("utf-8")
    request = Request(
        _api_url("/api/public/control"),
        data=payload,
        headers=_auth_headers({"Content-Type": "application/json"}),
        method="POST",
    )
    try:
        with urlopen(request, timeout=30) as response:
            raw = response.read().decode("utf-8", errors="replace")
    except HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        raise LinkrClientError(f"Control request failed: HTTP {error.code}: {body}") from error
    except URLError as error:
        raise LinkrClientError(f"Control request failed: {error.reason}") from error

    try:
        result = json.loads(raw)
    except json.JSONDecodeError as error:
        raise LinkrClientError(f"Control request returned invalid JSON: {raw}") from error

    if result.get("code") != 0:
        raise LinkrClientError(result.get("message", "Control request failed"))
    return result
