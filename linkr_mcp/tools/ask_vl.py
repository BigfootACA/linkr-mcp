from typing import Any

from linkr_mcp.lib.screen import capture_screen_area
from linkr_mcp.lib.vision_client import ask_vision_model


def register_ask_vl_tool(mcp: Any) -> None:
    @mcp.tool()
    def ask_vl(
        question: str,
        x: float = 0,
        y: float = 0,
        w: float = 1,
        h: float = 1,
        max_tokens: int = 1024,
    ) -> dict[str, Any]:
        """Capture a screen area and ask the vision-language model; x/y/w/h may be 0-1 ratios or pixels."""
        image, area = capture_screen_area(x, y, w, h)
        result = ask_vision_model("vl", question, image, max_tokens=max_tokens)
        return {
            "question": question,
            "area": area,
            "model": result["model"],
            "provider": result["provider"],
            "answer": result["answer"],
        }
