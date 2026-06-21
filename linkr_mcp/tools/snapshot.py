from typing import Any

from linkr_mcp.lib.client import get_snapshot_bytes
from linkr_mcp.lib.image_response import build_image_response


def register_snapshot_tool(mcp: Any) -> None:
    @mcp.tool()
    def snapshot(output_path: str | None = None, include_base64: bool = True) -> Any:
        """Get the current KVM screenshot; returns an MCP-renderable image by default."""
        image = get_snapshot_bytes()
        return build_image_response(image, output_path=output_path, include_base64=include_base64)
