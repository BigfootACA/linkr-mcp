from typing import Any
from linkr_mcp.lib.ocr import find_text_matches

def register_find_text_pos_tool(mcp: Any) -> None:
    @mcp.tool()
    def find_text_pos(
        text: str,
        x: float = 0,
        y: float = 0,
        w: float = 1,
        h: float = 1,
        lang: str = "en-US",
        case_sensitive: bool = False,
        fuzzy: bool = True,
        limit: int = 5,
    ) -> dict[str, Any]:
        """Find text positions on the screen."""
        return find_text_matches(text, x, y, w, h, lang, case_sensitive, fuzzy, limit)
