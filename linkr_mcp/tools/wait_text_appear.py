import time
from typing import Any
from linkr_mcp.lib.ocr import find_text_matches


def register_wait_text_appear_tool(mcp: Any) -> None:
    @mcp.tool()
    def wait_text_appear(
        text: str,
        timeout_seconds: int = 10,
        x: float = 0,
        y: float = 0,
        w: float = 1,
        h: float = 1,
        lang: str = "en-US",
        case_sensitive: bool = False,
        fuzzy: bool = True,
    ) -> dict[str, Any]:
        """Scan once per second with local OCR until the specified text appears; timeout is capped at 60 seconds."""
        if timeout_seconds < 1:
            raise ValueError("timeout_seconds must be >= 1")
        if timeout_seconds > 60:
            raise ValueError("timeout_seconds must be <= 60")

        started_at = time.monotonic()
        attempts = 0
        last_result: dict[str, Any] | None = None

        while True:
            attempts += 1
            result = find_text_matches(
                text=text,
                x=x,
                y=y,
                w=w,
                h=h,
                lang=lang,
                case_sensitive=case_sensitive,
                fuzzy=fuzzy,
                limit=5,
            )
            last_result = result
            elapsed = time.monotonic() - started_at
            if result["found"]:
                result["appeared"] = True
                result["attempts"] = attempts
                result["elapsed_seconds"] = round(elapsed, 3)
                return result
            if elapsed >= timeout_seconds:
                break
            time.sleep(min(1, timeout_seconds - elapsed))

        assert last_result is not None
        last_result["appeared"] = False
        last_result["attempts"] = attempts
        last_result["elapsed_seconds"] = round(time.monotonic() - started_at, 3)
        return last_result
