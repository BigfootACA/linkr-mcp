#!/usr/bin/env sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHON="$ROOT/.venv/Scripts/python.exe"

if [ ! -x "$PYTHON" ]; then
    PYTHON="$ROOT/.venv/bin/python"
fi

if [ ! -x "$PYTHON" ]; then
    PYTHON="python3"
fi

cd "$ROOT"
exec "$PYTHON" "main.py" "$@"
