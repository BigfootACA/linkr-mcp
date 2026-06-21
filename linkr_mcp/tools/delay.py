import time
from typing import Any


def register_delay_tool(mcp: Any) -> None:
    @mcp.tool()
    def delay(milliseconds: int) -> dict[str, Any]:
        """Wait for the specified number of milliseconds."""
        if milliseconds < 0:
            raise ValueError("milliseconds must be >= 0")
        time.sleep(milliseconds / 1000)
        return {"slept_ms": milliseconds}
