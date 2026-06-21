from typing import Any

from linkr_mcp.lib.screen import capture_screen_area
from linkr_mcp.lib.vision_client import ask_vision_model


def register_ocr_area_tool(mcp: Any) -> None:
    @mcp.tool()
    def ocr_area(
        x: float = 0,
        y: float = 0,
        w: float = 1,
        h: float = 1,
        prompt: str = "Recognize all text in the image and output it in the original order.",
        max_tokens: int = 2048,
    ) -> dict[str, Any]:
        """Capture a screen area and recognize text with the OCR/vision model; x/y/w/h may be 0-1 ratios or pixels."""
        image, area = capture_screen_area(x, y, w, h)
        result = ask_vision_model("ocr", prompt, image, max_tokens=max_tokens)
        return {
            "area": area,
            "model": result["model"],
            "provider": result["provider"],
            "text": result["answer"],
        }
