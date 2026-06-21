---
name: linkr-kvm-computer-control
description: "Use when: operating a remote computer through Linkr KVM MCP tools, including screen understanding, mouse/keyboard control, screenshots, OCR, visual Q&A, and batch events. Explains how to use snapshot, snapshot_area, ask_vl, ocr_area, keyboard, mouse_abs, mouse_rel, text, delay, and batch_events."
---

# Linkr KVM Computer Control Skill

Use this skill when you need to operate a remote computer through the Linkr KVM MCP server.

The remote computer is controlled through tools that can:

- Capture the current screen.
- Crop and inspect a screen area.
- Ask a vision-language model questions about the screen.
- Run OCR over a screen area.
- Find the exact position of visible text locally.
- Wait for specific text to appear on screen.
- Send mouse movement, clicks, scrolling, keyboard events, text input, and delays.
- Send a validated batch of events in one call.

## Core Operating Loop

When controlling a computer, follow this loop:

1. Observe the screen.
2. Understand what is visible.
3. Decide the next small action.
4. Execute the action.
5. Wait if needed.
6. Observe again.

Do not assume the UI state after an action. Always re-check the screen after clicks, typing, shortcuts, window changes, or navigation.

Recommended loop:

1. Call `snapshot` or `ask_vl` to understand the current screen.
2. If only a small area matters, use `snapshot_area` or `ocr_area`.
3. Prefer `find_text_pos` when you need to locate visible text precisely.
4. Prefer `wait_text_appear` when waiting for a known status, label, button, or message to appear.
5. Use `snapshot_area` to confirm the returned area before clicking or typing.
6. Use `mouse_abs`, `mouse_rel`, `keyboard`, or `text` to perform a small action.
7. Use `delay` after actions that may trigger UI updates.
8. Repeat until the task is complete.

Important operation rule:

- If the next step requires mouse or keyboard operation, call `snapshot` or `snapshot_area` directly to inspect the screen before acting.
- Do not use `ask_vl` as the primary observation tool immediately before mouse or keyboard actions.
- Use `ask_vl` for semantic understanding, explanation, or high-level UI interpretation, then verify actionable screen state with `snapshot` or `snapshot_area` before operating.
- When searching for UI elements by visible text, prefer `find_text_pos` over guessing coordinates.
- When waiting for a known text state, prefer `wait_text_appear` over repeatedly calling OCR manually.
- After `find_text_pos` or `wait_text_appear` returns a match, call `snapshot_area` on the returned `box` or `normalized_box` to visually confirm the area before mouse or keyboard operation.
- For long-running operations such as downloading, installing, updating, building, loading applications, or waiting for a page to finish, use the waiting tool `delay` instead of repeatedly taking immediate screenshots.
- If the required wait is very long, such as hours-long downloads, installations, updates, or builds, do not keep polling indefinitely. Stop and report that the operation is still in progress, then wait for the user to provide further instructions.

## Coordinate System

Many tools support normalized coordinates.

- `x = 0`, `y = 0` means the top-left of the screen.
- `x = 1`, `y = 1` means the bottom-right of the screen.
- `x = 0.5`, `y = 0.5` means screen center.

For area tools using `x/y/w/h`:

- `x`: left position of the area.
- `y`: top position of the area.
- `w`: width of the area.
- `h`: height of the area.

If all values are between `0` and `1`, they are treated as normalized screen ratios.
If values are outside that range, they are treated as pixels.

Examples:

- Full screen: `x=0, y=0, w=1, h=1`
- Top-left quarter: `x=0, y=0, w=0.5, h=0.5`
- Center area: `x=0.25, y=0.25, w=0.5, h=0.5`
- Pixel area: `x=100, y=200, w=800, h=400`

## Tool Reference

### `snapshot`

Gets the current remote screen screenshot.

Use this when:

- You need to inspect the full screen visually.
- You need a fresh observation after an action.
- You need to confirm whether an operation succeeded.

Arguments:

- `output_path`: optional file path to save the JPEG screenshot.
- `include_base64`: whether to include base64 data when returning metadata. Usually leave default.

Example input:

```json
{
  "output_path": null,
  "include_base64": true
}
```

Expected use:

- If the tool returns an image, inspect it directly.
- If it returns only metadata, call again with `include_base64=true` or use `ask_vl` to interpret it.

### `snapshot_area`

Captures a selected screen area.

Use this when:

- A full screenshot is too large or unnecessary.
- You need to inspect a button, dialog, menu, input field, notification, or text block.
- You know roughly where the relevant UI is.

Arguments:

- `x`: area left coordinate, normalized ratio or pixel.
- `y`: area top coordinate, normalized ratio or pixel.
- `w`: area width, normalized ratio or pixel.
- `h`: area height, normalized ratio or pixel.
- `output_path`: optional path to save the cropped JPEG.
- `include_base64`: whether to include base64 data when returning metadata.

Example input, full screen:

```json
{
  "x": 0,
  "y": 0,
  "w": 1,
  "h": 1,
  "output_path": null,
  "include_base64": true
}
```

Example input, center area:

```json
{
  "x": 0.25,
  "y": 0.25,
  "w": 0.5,
  "h": 0.5
}
```

Example input, pixel area:

```json
{
  "x": 100,
  "y": 200,
  "w": 800,
  "h": 400
}
```

### `ask_vl`

Captures a screen area and asks a vision-language model a question about it.

Use this when:

- You need semantic understanding of the screen.
- You need to identify visible UI elements.
- You need to ask where to click.
- You need to understand icons, dialogs, application state, or errors.

Arguments:

- `question`: question to ask about the screenshot.
- `x`: optional area left coordinate. Default `0`.
- `y`: optional area top coordinate. Default `0`.
- `w`: optional area width. Default `1`.
- `h`: optional area height. Default `1`.
- `max_tokens`: optional model response limit.

Example input, ask what is visible:

```json
{
  "question": "What is currently visible on the screen? Describe the active application and important controls.",
  "x": 0,
  "y": 0,
  "w": 1,
  "h": 1
}
```

Example input, find a button:

```json
{
  "question": "Is there a Save, OK, Continue, Next, or Submit button visible? If yes, describe its approximate position using normalized coordinates.",
  "x": 0,
  "y": 0,
  "w": 1,
  "h": 1
}
```

Example input, inspect a dialog:

```json
{
  "question": "Read this dialog and explain what action is required. If there are buttons, list them from left to right.",
  "x": 0.2,
  "y": 0.2,
  "w": 0.6,
  "h": 0.6
}
```

Best practice:

- Use `ask_vl` before clicking unknown UI.
- Ask for approximate normalized coordinates if you need to click something.
- Verify with `snapshot` after taking action.

### `ocr_area`

Captures a screen area and runs OCR/text recognition.

Use this when:

- You need exact visible text.
- You need to read error messages, dialogs, forms, filenames, menu items, or terminal output.
- `ask_vl` gives a vague description and you need the actual text.

Arguments:

- `x`: optional area left coordinate. Default `0`.
- `y`: optional area top coordinate. Default `0`.
- `w`: optional area width. Default `1`.
- `h`: optional area height. Default `1`.
- `prompt`: optional OCR instruction.
- `max_tokens`: optional model response limit.

Example input, full-screen OCR:

```json
{
  "x": 0,
  "y": 0,
  "w": 1,
  "h": 1
}
```

Example input, read a dialog:

```json
{
  "x": 0.25,
  "y": 0.25,
  "w": 0.5,
  "h": 0.4,
  "prompt": "Extract all visible text from this dialog exactly, preserving line breaks where possible."
}
```

Example input, read terminal output:

```json
{
  "x": 0.05,
  "y": 0.1,
  "w": 0.9,
  "h": 0.8,
  "prompt": "Read the terminal text. Return the last visible command and any error messages."
}
```

### `find_text_pos`

Finds the precise screen position of visible text using local OCR. This tool does not call a remote model.

Use this when:

- You need to click a button or label identified by visible text.
- You need the accurate location of a menu item, field label, status text, filename, tab, or dialog button.
- You want a more actionable result than `ocr_area`.
- You need coordinates for the next mouse operation.

Prefer this tool when the target can be described by text. It is usually better than asking a vision model for approximate coordinates.

Arguments:

- `text`: text to search for.
- `x`: optional area left coordinate. Default `0`.
- `y`: optional area top coordinate. Default `0`.
- `w`: optional area width. Default `1`.
- `h`: optional area height. Default `1`.
- `lang`: OCR language tag. Default `en-US`.
- `case_sensitive`: whether matching is case-sensitive.
- `fuzzy`: whether fuzzy matching is allowed.
- `limit`: maximum number of matches.

Example input, find a button:

```json
{
  "text": "Continue",
  "x": 0,
  "y": 0,
  "w": 1,
  "h": 1,
  "case_sensitive": false,
  "fuzzy": true,
  "limit": 5
}
```

Example input, search only inside a dialog:

```json
{
  "text": "OK",
  "x": 0.25,
  "y": 0.25,
  "w": 0.5,
  "h": 0.5
}
```

Typical result fields:

- `found`: whether a match was found.
- `matches`: list of matched text regions.
- `box`: pixel coordinates on the full screen.
- `normalized_box`: normalized coordinates on the full screen.
- `center_x`, `center_y`: center position of the match.

Important:

- After this tool returns a match, call `snapshot_area` on the returned area to visually confirm it before clicking.
- For clicking, use the center point from `box` or `normalized_box` after confirmation.

Example confirmation using `normalized_box`:

```json
{
  "x": 0.42,
  "y": 0.71,
  "w": 0.08,
  "h": 0.04
}
```

### `wait_text_appear`

Waits for specific text to appear on screen. It scans once per second using local OCR and does not call a remote model.

Use this when:

- Waiting for a known status message.
- Waiting for a button, label, dialog title, progress result, or completion text.
- Waiting for text such as `Done`, `Finished`, `Install`, `Next`, `Retry`, `Error`, or `Complete`.

Prefer this tool over manual repeated screenshots when you know the exact text you are waiting for.

Arguments:

- `text`: text to wait for.
- `timeout_seconds`: maximum wait time in seconds. Must be between `1` and `60`.
- `x`: optional area left coordinate. Default `0`.
- `y`: optional area top coordinate. Default `0`.
- `w`: optional area width. Default `1`.
- `h`: optional area height. Default `1`.
- `lang`: OCR language tag. Default `en-US`.
- `case_sensitive`: whether matching is case-sensitive.
- `fuzzy`: whether fuzzy matching is allowed.

Example input, wait for completion text:

```json
{
  "text": "Complete",
  "timeout_seconds": 30,
  "x": 0,
  "y": 0,
  "w": 1,
  "h": 1,
  "fuzzy": true
}
```

Example input, wait inside a dialog area:

```json
{
  "text": "Next",
  "timeout_seconds": 15,
  "x": 0.2,
  "y": 0.2,
  "w": 0.6,
  "h": 0.6
}
```

Typical result fields:

- `appeared`: whether the text appeared before timeout.
- `attempts`: number of OCR scans.
- `elapsed_seconds`: total wait time.
- `matches`: matched text regions.
- `box` and `normalized_box`: coordinates for each match.

Important:

- After this tool returns `appeared=true`, call `snapshot_area` on the matched area to visually confirm before clicking or typing.
- If `appeared=false`, take a `snapshot` or use `ocr_area` to understand the current screen before deciding next steps.
- If the expected wait is much longer than 60 seconds, call `delay` in reasonable intervals or stop and ask the user for further instructions.
- If the expected wait is very long, such as several hours, do not keep polling. Report that the operation is still in progress and wait for the user.

### `mouse_abs`

Moves the mouse to an absolute screen position and can click or scroll.

Use this when:

- You know where a UI element is on screen.
- You want to click, release, move, or scroll at an absolute position.

Arguments:

- `button`: mouse button bitmask.
  - `0`: no button pressed / release all buttons.
  - `1`: left button.
  - `2`: right button.
  - `4`: middle button.
- `x`: normalized absolute X coordinate, `0.0` to `1.0`.
- `y`: normalized absolute Y coordinate, `0.0` to `1.0`.
- `wheel_y`: vertical scroll amount, `-20` to `20`.
- `wheel_x`: horizontal scroll amount, `-20` to `20`.

Example input, move to screen center:

```json
{
  "button": 0,
  "x": 0.5,
  "y": 0.5,
  "wheel_y": 0,
  "wheel_x": 0
}
```

Example input, left-click at center:

```json
{
  "button": 1,
  "x": 0.5,
  "y": 0.5,
  "wheel_y": 0,
  "wheel_x": 0
}
```

Then release:

```json
{
  "button": 0,
  "x": 0.5,
  "y": 0.5,
  "wheel_y": 0,
  "wheel_x": 0
}
```

Example input, scroll down at center:

```json
{
  "button": 0,
  "x": 0.5,
  "y": 0.5,
  "wheel_y": 20,
  "wheel_x": 0
}
```

Important:

- A click usually requires two events: button down then button up.
- Prefer `batch_events` for click sequences.

### `mouse_rel`

Moves the mouse relative to its current position and can click or scroll.

Use this when:

- You need a small adjustment from the current cursor position.
- You need relative dragging or scrolling.

Arguments:

- `button`: mouse button bitmask.
- `dx`: horizontal pixel movement. Positive moves right, negative moves left.
- `dy`: vertical pixel movement. Positive moves down, negative moves up.
- `wheel_y`: vertical scroll amount, `-20` to `20`.
- `wheel_x`: horizontal scroll amount, `-20` to `20`.

Example input, move 50 pixels right and 20 pixels down:

```json
{
  "button": 0,
  "dx": 50,
  "dy": 20,
  "wheel_y": 0,
  "wheel_x": 0
}
```

Example input, drag 100 pixels right:

```json
{
  "button": 1,
  "dx": 100,
  "dy": 0,
  "wheel_y": 0,
  "wheel_x": 0
}
```

Then release:

```json
{
  "button": 0,
  "dx": 0,
  "dy": 0,
  "wheel_y": 0,
  "wheel_x": 0
}
```

### `keyboard`

Sends one keyboard press or release event.

Use this when:

- You need shortcuts.
- You need to press Enter, Escape, Tab, arrows, or modifier keys.

Arguments:

- `key_code`: Web standard `KeyboardEvent.code` value.
- `is_pressed`: `true` for key down, `false` for key up.

Common key codes:

- `Enter`
- `Escape`
- `Tab`
- `Space`
- `Backspace`
- `Delete`
- `ArrowUp`, `ArrowDown`, `ArrowLeft`, `ArrowRight`
- `ControlLeft`
- `ShiftLeft`
- `AltLeft`
- `MetaLeft`
- `KeyA` to `KeyZ`
- `Digit0` to `Digit9`

Example input, press Enter:

```json
{
  "key_code": "Enter",
  "is_pressed": true
}
```

Then release:

```json
{
  "key_code": "Enter",
  "is_pressed": false
}
```

Example shortcut, Ctrl+A, best done with `batch_events`:

```json
{
  "events": [
    ["keyboard", "ControlLeft", true],
    ["keyboard", "KeyA", true],
    ["keyboard", "KeyA", false],
    ["keyboard", "ControlLeft", false]
  ]
}
```

### `text`

Types text at the current cursor/focus location.

Use this when:

- An input field is already focused.
- You need to type URLs, commands, short messages, or form values.

Arguments:

- `value`: text to type. Supports ASCII printable characters plus Tab and Enter.
- `delay_ms`: optional delay appended after typing.

Example input:

```json
{
  "value": "https://example.com",
  "delay_ms": 1000
}
```

Important:

- Use only supported ASCII characters.
- For long text, add a delay.
- If the target field is not focused, click it first.

### `delay`

Pauses execution on the remote KVM event stream.

Use this when:

- Waiting after text input.
- Waiting after a click that opens a menu or page.
- Waiting for an application to load.
- Waiting for long-running operations such as download, installation, update, extraction, build, reboot prompt, or page load.

Arguments:

- `milliseconds`: delay duration.

Example input:

```json
{
  "milliseconds": 1000
}
```

Example input, wait 30 seconds for installation or download progress:

```json
{
  "milliseconds": 30000
}
```

### `batch_events`

Validates and sends multiple events in one call.

Use this when:

- You need a click sequence.
- You need keyboard shortcuts.
- You need text plus delay.
- You need a reliable ordered series of actions.

Supported event formats:

```json
["keyboard", "KeyA", true]
["mouse_abs", 0, 0.5, 0.5, 0, 0]
["mouse_rel", 0, 10, 20, 0, 0]
["text", "hello"]
["delay", 1000]
```

Example input, click at center:

```json
{
  "events": [
    ["mouse_abs", 1, 0.5, 0.5, 0, 0],
    ["delay", 100],
    ["mouse_abs", 0, 0.5, 0.5, 0, 0]
  ]
}
```

Example input, open Windows Run dialog and type a command:

```json
{
  "events": [
    ["keyboard", "MetaLeft", true],
    ["keyboard", "KeyR", true],
    ["keyboard", "KeyR", false],
    ["keyboard", "MetaLeft", false],
    ["delay", 500],
    ["text", "notepad"],
    ["delay", 300],
    ["keyboard", "Enter", true],
    ["keyboard", "Enter", false]
  ]
}
```

Example input, Ctrl+L then type URL and Enter:

```json
{
  "events": [
    ["keyboard", "ControlLeft", true],
    ["keyboard", "KeyL", true],
    ["keyboard", "KeyL", false],
    ["keyboard", "ControlLeft", false],
    ["delay", 200],
    ["text", "https://example.com"],
    ["delay", 1000],
    ["keyboard", "Enter", true],
    ["keyboard", "Enter", false]
  ]
}
```

## Common Workflows

### Read and summarize the current screen

1. Call `ask_vl` with full screen.
2. If more exact text is needed, call `ocr_area` on the relevant region.

Example:

```json
{
  "question": "Summarize the current screen. Identify the active app, visible dialog, and likely next action.",
  "x": 0,
  "y": 0,
  "w": 1,
  "h": 1
}
```

### Find and click visible text safely

1. Call `find_text_pos` with the target text.
2. If found, call `snapshot_area` on the returned `box` or `normalized_box`.
3. Confirm the area contains the intended UI element.
4. Click the center of the confirmed box with `batch_events`.
5. Verify with `snapshot`.

Example search:

```json
{
  "text": "Next",
  "x": 0,
  "y": 0,
  "w": 1,
  "h": 1,
  "fuzzy": true
}
```

### Wait for text before continuing

1. Call `wait_text_appear` for the expected text.
2. If `appeared=true`, call `snapshot_area` on the match area to confirm.
3. Continue with the next action.
4. If timeout occurs, inspect the screen and decide whether to wait longer or ask the user.

Example:

```json
{
  "text": "Installation complete",
  "timeout_seconds": 30,
  "x": 0,
  "y": 0,
  "w": 1,
  "h": 1
}
```

### Click a button safely

1. Call `ask_vl` and ask where the button is.
2. Use normalized coordinates from the answer.
3. Click with `batch_events`.
4. Call `snapshot` or `ask_vl` to verify.

Example click:

```json
{
  "events": [
    ["mouse_abs", 1, 0.75, 0.82, 0, 0],
    ["delay", 100],
    ["mouse_abs", 0, 0.75, 0.82, 0, 0],
    ["delay", 500]
  ]
}
```

### Type into a field

1. Locate the field using `ask_vl` or `snapshot`.
2. Click the field.
3. Type text.
4. Verify.

Example:

```json
{
  "events": [
    ["mouse_abs", 1, 0.45, 0.55, 0, 0],
    ["delay", 100],
    ["mouse_abs", 0, 0.45, 0.55, 0, 0],
    ["delay", 200],
    ["text", "hello world"],
    ["delay", 1000]
  ]
}
```

### Handle an unknown dialog

1. Call `snapshot_area` or `ask_vl` over the dialog area.
2. Call `ocr_area` to read exact text.
3. Decide whether to click OK, Cancel, Close, or another button.
4. Click carefully and verify.

Example:

```json
{
  "question": "What does this dialog say? Which button should be clicked to continue safely? Give approximate normalized coordinates.",
  "x": 0.2,
  "y": 0.2,
  "w": 0.6,
  "h": 0.6
}
```

## Safety and Reliability Rules

- Prefer observation before action.
- Before mouse or keyboard operation, inspect the screen directly with `snapshot` or `snapshot_area`, not `ask_vl`.
- Prefer `find_text_pos` for locating text-based UI elements, and prefer `wait_text_appear` for waiting on known text.
- Always use `snapshot_area` to visually confirm a match returned by `find_text_pos` or `wait_text_appear` before acting on it.
- Prefer one small action at a time.
- Verify after actions that change UI state.
- For long-running operations such as downloads or installs, use `delay` to wait before checking the screen again.
- For very long operations such as several-hour downloads, installs, updates, or builds, stop and report progress instead of polling indefinitely; wait for user instructions.
- Use `batch_events` for multi-step keyboard shortcuts and clicks.
- Use `delay` after clicks, navigation, app launches, and text input.
- Do not click destructive buttons unless the user explicitly asked for that action.
- If unsure what the screen shows, use `ask_vl` or `ocr_area` before acting.
- When giving click coordinates, use normalized coordinates whenever possible.
- Do not rely on stale screenshots after UI changes.
