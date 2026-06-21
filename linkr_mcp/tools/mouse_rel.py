from typing import Any

from linkr_mcp.lib.client import send_control_events


def register_mouse_rel_tool(mcp: Any) -> None:
    @mcp.tool()
    def mouse_rel(
        button: int = 0,
        dx: int = 0,
        dy: int = 0,
        wheel_y: int = 0,
        wheel_x: int = 0,
    ) -> dict[str, Any]:
        """Send a relative-position mouse event; dx/dy are in pixels."""
        if not -20 <= wheel_y <= 20:
            raise ValueError("wheel_y must be between -20 and 20")
        if not -20 <= wheel_x <= 20:
            raise ValueError("wheel_x must be between -20 and 20")
        return send_control_events([["mouse_rel", button, dx, dy, wheel_y, wheel_x]])
