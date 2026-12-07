#!/usr/bin/env sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
SYNC_PY="$SCRIPT_DIR/sync.py"

if command -v uv >/dev/null 2>&1; then
  exec uv run python "$SYNC_PY" "$@"
elif command -v python3 >/dev/null 2>&1; then
  exec python3 "$SYNC_PY" "$@"
else
  echo "Error: neither 'uv' nor 'python3' was found in PATH." >&2
  exit 1
fi
