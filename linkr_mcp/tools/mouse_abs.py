from typing import Any

from linkr_mcp.lib.client import send_control_events


def register_mouse_abs_tool(mcp: Any) -> None:
    @mcp.tool()
    def mouse_abs(
        button: int = 0,
        x: float = 0.5,
        y: float = 0.5,
        wheel_y: int = 0,
        wheel_x: int = 0,
    ) -> dict[str, Any]:
        """Send an absolute-position mouse event; x/y range from 0.0 to 1.0."""
        if not 0 <= x <= 1:
            raise ValueError("x must be between 0.0 and 1.0")
        if not 0 <= y <= 1:
            raise ValueError("y must be between 0.0 and 1.0")
        if not -20 <= wheel_y <= 20:
            raise ValueError("wheel_y must be between -20 and 20")
        if not -20 <= wheel_x <= 20:
            raise ValueError("wheel_x must be between -20 and 20")
        return send_control_events([["mouse_abs", button, x, y, wheel_y, wheel_x]])
