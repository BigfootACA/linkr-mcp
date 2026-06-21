from typing import Any

from linkr_mcp.lib.client import send_control_events
from linkr_mcp.lib.validators import validate_control_events


def register_batch_events_tool(mcp: Any) -> None:
    @mcp.tool()
    def batch_events(events: list[list[Any]]) -> dict[str, Any]:
        """Validate and send a batch of Linkr KVM events."""
        validate_control_events(events)
        return send_control_events(events)
