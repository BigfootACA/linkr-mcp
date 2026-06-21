from typing import Any


def validate_text_value(value: str) -> None:
    if len(value) > 1024:
        raise ValueError("text length must be <= 1024")
    for char in value:
        code = ord(char)
        if code not in (9, 10) and not 32 <= code <= 126:
            raise ValueError("text only supports ASCII printable characters plus Tab and Enter")


def _validate_number(value: Any, name: str) -> None:
    if not isinstance(value, int | float):
        raise ValueError(f"{name} must be a number")


def _validate_button(value: Any, index: int) -> None:
    if not isinstance(value, int) or not 0 <= value <= 7:
        raise ValueError(f"events[{index}][1] mouse button must be an integer between 0 and 7")


def _validate_wheel(value: Any, name: str) -> None:
    if not isinstance(value, int | float) or not -20 <= value <= 20:
        raise ValueError(f"{name} must be between -20 and 20")


def validate_control_event(event: list[Any], index: int = 0) -> None:
    if not isinstance(event, list) or not event:
        raise ValueError(f"events[{index}] must be a non-empty array")

    event_type = event[0]
    if event_type == "keyboard":
        if len(event) != 3:
            raise ValueError(f"events[{index}] keyboard event must be [keyboard, keyCode, isPressed]")
        if not isinstance(event[1], str) or not event[1]:
            raise ValueError(f"events[{index}][1] keyCode must be a non-empty string")
        if not isinstance(event[2], bool):
            raise ValueError(f"events[{index}][2] isPressed must be boolean")
        return

    if event_type == "mouse_abs":
        if len(event) != 6:
            raise ValueError(f"events[{index}] mouse_abs event must be [mouse_abs, button, x, y, wheelY, wheelX]")
        _validate_button(event[1], index)
        _validate_number(event[2], f"events[{index}][2] x")
        _validate_number(event[3], f"events[{index}][3] y")
        if not 0 <= event[2] <= 1:
            raise ValueError(f"events[{index}][2] x must be between 0.0 and 1.0")
        if not 0 <= event[3] <= 1:
            raise ValueError(f"events[{index}][3] y must be between 0.0 and 1.0")
        _validate_wheel(event[4], f"events[{index}][4] wheelY")
        _validate_wheel(event[5], f"events[{index}][5] wheelX")
        return

    if event_type == "mouse_rel":
        if len(event) != 6:
            raise ValueError(f"events[{index}] mouse_rel event must be [mouse_rel, button, dx, dy, wheelY, wheelX]")
        _validate_button(event[1], index)
        _validate_number(event[2], f"events[{index}][2] dx")
        _validate_number(event[3], f"events[{index}][3] dy")
        _validate_wheel(event[4], f"events[{index}][4] wheelY")
        _validate_wheel(event[5], f"events[{index}][5] wheelX")
        return

    if event_type == "text":
        if len(event) != 2:
            raise ValueError(f"events[{index}] text event must be [text, value]")
        if not isinstance(event[1], str):
            raise ValueError(f"events[{index}][1] text value must be a string")
        validate_text_value(event[1])
        return

    if event_type == "delay":
        if len(event) != 2:
            raise ValueError(f"events[{index}] delay event must be [delay, milliseconds]")
        if not isinstance(event[1], int | float) or event[1] < 0:
            raise ValueError(f"events[{index}][1] milliseconds must be >= 0")
        return

    raise ValueError(f"events[{index}][0] unsupported event type: {event_type}")


def validate_control_events(events: list[list[Any]]) -> None:
    if not isinstance(events, list) or not events:
        raise ValueError("events must be a non-empty array")
    for index, event in enumerate(events):
        validate_control_event(event, index)
