from io import BytesIO
from PIL import Image
from linkr_mcp.lib.client import get_snapshot_bytes


def normalize_area(x: float, y: float, w: float, h: float, width: int, height: int) -> tuple[int, int, int, int]:
    values = (x, y, w, h)
    if all(0 <= value <= 1 for value in values):
        left = round(x * width)
        top = round(y * height)
        right = round((x + w) * width)
        bottom = round((y + h) * height)
    else:
        left = round(x)
        top = round(y)
        right = round(x + w)
        bottom = round(y + h)

    if left < 0 or top < 0 or right > width or bottom > height:
        raise ValueError("snapshot area is outside image bounds")
    if right <= left or bottom <= top:
        raise ValueError("snapshot area must have positive width and height")
    return left, top, right, bottom


def capture_screen_area(x: float = 0, y: float = 0, w: float = 1, h: float = 1) -> tuple[bytes, dict[str, int]]:
    image_bytes = get_snapshot_bytes()
    with Image.open(BytesIO(image_bytes)) as image:
        box = normalize_area(x, y, w, h, image.width, image.height)
        cropped = image.crop(box)
        buffer = BytesIO()
        cropped.save(buffer, format="JPEG")

    left, top, right, bottom = box
    return buffer.getvalue(), {
        "left": left,
        "top": top,
        "right": right,
        "bottom": bottom,
        "width": right - left,
        "height": bottom - top,
        "screen_width": image.width,
        "screen_height": image.height,
    }
