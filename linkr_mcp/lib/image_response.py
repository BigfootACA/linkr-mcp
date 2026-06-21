import base64
from pathlib import Path
from typing import Any
from mcp.types import ImageContent


def build_image_response(
    image: bytes,
    *,
    output_path: str | None = None,
    include_base64: bool = True,
    metadata: dict[str, Any] | None = None,
) -> ImageContent | dict[str, Any]:
    encoded = base64.b64encode(image).decode("ascii")
    result: dict[str, Any] = {
        "content_type": "image/jpeg",
        "mime_type": "image/jpeg",
        "size": len(image),
    }

    if metadata:
        result.update(metadata)

    if output_path:
        path = Path(output_path).expanduser().resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(image)
        result["output_path"] = str(path)

    if include_base64:
        result["base64"] = encoded

    if output_path:
        return result

    return ImageContent(type="image", data=encoded, mimeType="image/jpeg")
