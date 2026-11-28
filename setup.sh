#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v uv >/dev/null 2>&1; then
  echo "Installing uv from Astral's official installer into your user account."
  curl -LsSf https://astral.sh/uv/0.13.10/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi
uv sync --locked
if [ ! -d workspace ]; then uv run workshop.py catch-up 0 --yes; fi
uv run workshop.py doctor
chmod +x bin/make
printf '\nClose this terminal, then choose Terminal > New Terminal (Workshop).\nNext: make configure\nThen: make run\n'
