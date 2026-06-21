from typing import Any
from linkr_mcp.lib.client import send_control_events
from linkr_mcp.lib.validators import validate_text_value


def register_text_tool(mcp: Any) -> None:
    @mcp.tool()
    def text(value: str, delay_ms: int = 0) -> dict[str, Any]:
        """Enter text; only printable ASCII characters, Tab, and Enter are supported."""
        validate_text_value(value)
        events: list[list[Any]] = [["text", value]]
        if delay_ms > 0:
            events.append(["delay", delay_ms])
        return send_control_events(events)
