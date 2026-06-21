from typing import Any

from linkr_mcp.lib.image_response import build_image_response
from linkr_mcp.lib.screen import capture_screen_area


def register_snapshot_area_tool(mcp: Any) -> None:
    @mcp.tool()
    def snapshot_area(
        x: float = 0,
        y: float = 0,
        w: float = 1,
        h: float = 1,
        output_path: str | None = None,
        include_base64: bool = True,
    ) -> Any:
        """Capture a screen area; x/y/w/h may be 0-1 ratios or pixels, and an MCP-renderable image is returned by default."""
        cropped_bytes, area = capture_screen_area(x, y, w, h)
        return build_image_response(
            cropped_bytes,
            output_path=output_path,
            include_base64=include_base64,
            metadata={"area": area},
        )
