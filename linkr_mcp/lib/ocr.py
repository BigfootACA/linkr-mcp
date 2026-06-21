import asyncio
from difflib import SequenceMatcher
from io import BytesIO
import threading
from typing import Any
from PIL import Image
from linkr_mcp.lib.screen import capture_screen_area


def _similarity(left: str, right: str, case_sensitive: bool) -> float:
    if not case_sensitive:
        left = left.casefold()
        right = right.casefold()
    return SequenceMatcher(None, left, right).ratio()


def _contains(left: str, right: str, case_sensitive: bool) -> bool:
    if not case_sensitive:
        left = left.casefold()
        right = right.casefold()
    return right in left


def _box_from_words(words: list[dict[str, Any]]) -> dict[str, int]:
    left = min(word["box"]["left"] for word in words)
    top = min(word["box"]["top"] for word in words)
    right = max(word["box"]["right"] for word in words)
    bottom = max(word["box"]["bottom"] for word in words)
    return {
        "left": left,
        "top": top,
        "right": right,
        "bottom": bottom,
        "width": right - left,
        "height": bottom - top,
        "center_x": round((left + right) / 2),
        "center_y": round((top + bottom) / 2),
    }


def _normalize_box(box: dict[str, int], full_width: int, full_height: int) -> dict[str, float]:
    return {
        "left": box["left"] / full_width,
        "top": box["top"] / full_height,
        "right": box["right"] / full_width,
        "bottom": box["bottom"] / full_height,
        "width": box["width"] / full_width,
        "height": box["height"] / full_height,
        "center_x": box["center_x"] / full_width,
        "center_y": box["center_y"] / full_height,
    }


def _run_async(coro: Any) -> Any:
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)

    result: dict[str, Any] = {}

    def runner() -> None:
        try:
            result["value"] = asyncio.run(coro)
        except BaseException as error:
            result["error"] = error

    thread = threading.Thread(target=runner, daemon=True)
    thread.start()
    thread.join()
    if "error" in result:
        raise result["error"]
    return result.get("value")


async def _image_to_software_bitmap(image: Image.Image) -> Any:
    from winsdk.windows.graphics.imaging import BitmapAlphaMode, BitmapDecoder, BitmapPixelFormat, SoftwareBitmap
    from winsdk.windows.storage.streams import DataWriter, InMemoryRandomAccessStream

    buffer = BytesIO()
    image.convert("RGBA").save(buffer, format="PNG")
    png_bytes = buffer.getvalue()

    stream = InMemoryRandomAccessStream()
    writer = DataWriter(stream)
    writer.write_bytes(png_bytes)
    await writer.store_async()
    await writer.flush_async()
    writer.detach_stream()
    stream.seek(0)

    decoder = await BitmapDecoder.create_async(stream)
    software_bitmap = await decoder.get_software_bitmap_async()
    return SoftwareBitmap.convert(software_bitmap, BitmapPixelFormat.BGRA8, BitmapAlphaMode.PREMULTIPLIED)


def _rect_to_box(rect: Any) -> dict[str, int]:
    left = round(rect.x)
    top = round(rect.y)
    right = round(rect.x + rect.width)
    bottom = round(rect.y + rect.height)
    return {
        "left": left,
        "top": top,
        "right": right,
        "bottom": bottom,
        "width": right - left,
        "height": bottom - top,
        "center_x": round((left + right) / 2),
        "center_y": round((top + bottom) / 2),
    }


async def _ocr_words_async(image: Image.Image, lang: str) -> list[dict[str, Any]]:
    from winsdk.windows.globalization import Language
    from winsdk.windows.media.ocr import OcrEngine

    language = Language(lang) if lang else None
    engine = OcrEngine.try_create_from_language(language) if language else OcrEngine.try_create_from_user_profile_languages()
    if engine is None:
        available = ", ".join(lang.language_tag for lang in OcrEngine.available_recognizer_languages)
        raise RuntimeError(f"Windows OCR language is not available: {lang}. Available: {available}")

    software_bitmap = await _image_to_software_bitmap(image)
    result = await engine.recognize_async(software_bitmap)
    words: list[dict[str, Any]] = []
    for line_index, line in enumerate(result.lines):
        for word_index, word in enumerate(line.words):
            text = word.text.strip()
            if not text:
                continue
            words.append(
                {
                    "text": text,
                    "box": _rect_to_box(word.bounding_rect),
                    "confidence": 1.0,
                    "line_num": line_index,
                    "word_num": word_index,
                }
            )
    return words


def _ocr_words(image: Image.Image, lang: str) -> list[dict[str, Any]]:
    try:
        import winsdk  # noqa: F401
    except ImportError as error:
        raise RuntimeError(
            "Windows OCR backend requires the 'winsdk' package."
        ) from error
    return _run_async(_ocr_words_async(image, lang))


def _candidate_windows(words: list[dict[str, Any]], query: str, case_sensitive: bool, fuzzy: bool) -> list[tuple[list[dict[str, Any]], float]]:
    candidates: list[tuple[list[dict[str, Any]], float]] = []
    query_word_count = max(1, len(query.split()))
    max_window = min(len(words), max(query_word_count + 3, query_word_count * 2))

    for start in range(len(words)):
        for size in range(1, max_window + 1):
            window = words[start : start + size]
            if len(window) != size:
                break
            text = " ".join(word["text"] for word in window)
            if _contains(text, query, case_sensitive):
                candidates.append((window, 1.0))
                continue
            if fuzzy:
                score = _similarity(text, query, case_sensitive)
                if score >= 0.75:
                    candidates.append((window, score))
    return candidates


def find_text_matches(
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
    if not text.strip():
        raise ValueError("text must not be empty")
    if limit <= 0:
        raise ValueError("limit must be > 0")

    image_bytes, capture_area = capture_screen_area(x, y, w, h)
    with Image.open(BytesIO(image_bytes)) as image:
        words = _ocr_words(image, lang)

    candidates = _candidate_windows(words, text.strip(), case_sensitive, fuzzy)
    matches: list[dict[str, Any]] = []
    seen: set[tuple[int, int, int, int]] = set()
    for window, score in sorted(candidates, key=lambda item: item[1], reverse=True):
        local_box = _box_from_words(window)
        key = (local_box["left"], local_box["top"], local_box["right"], local_box["bottom"])
        if key in seen:
            continue
        seen.add(key)

        screen_box = {
            "left": capture_area["left"] + local_box["left"],
            "top": capture_area["top"] + local_box["top"],
            "right": capture_area["left"] + local_box["right"],
            "bottom": capture_area["top"] + local_box["bottom"],
            "width": local_box["width"],
            "height": local_box["height"],
            "center_x": capture_area["left"] + local_box["center_x"],
            "center_y": capture_area["top"] + local_box["center_y"],
        }
        matches.append(
            {
                "text": " ".join(word["text"] for word in window),
                "score": score,
                "confidence": min(word["confidence"] for word in window),
                "box": screen_box,
                "normalized_box": _normalize_box(screen_box, capture_area["screen_width"], capture_area["screen_height"]),
            }
        )
        if len(matches) >= limit:
            break

    ret = {
        "query": text,
        "capture_area": capture_area,
        "ocr_lang": lang,
        "matches": matches,
        "found": bool(matches),
    }
    print(f"find_text_matches: {ret}")
    return ret
