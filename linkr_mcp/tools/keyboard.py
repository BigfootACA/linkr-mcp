from typing import Any

from linkr_mcp.lib.client import send_control_events


def register_keyboard_tool(mcp: Any) -> None:
    @mcp.tool()
    def keyboard(key_code: str, is_pressed: bool) -> dict[str, Any]:
        """Send a keyboard press or release event; key_code uses KeyboardEvent.code."""
        return send_control_events([["keyboard", key_code, is_pressed]])
