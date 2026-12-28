#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

case "$(uname -s)" in
  Linux*)
    PY="${ROOT_DIR}/venv/bin/python"
    [ -x "$PY" ] || PY="python3"
    "$PY" -m PyInstaller --noconfirm --onefile --windowed \
      --name kuvix-macropad \
      --add-data "assets/icon.png:." \
      --distpath "dist/linux" \
      --workpath "build/linux" \
      src/main_linux.py
    ;;
  MINGW*|MSYS*|CYGWIN*|Windows_NT)
    python -m PyInstaller --noconfirm --onefile --windowed \
      --name KuvixMacroPadStudio \
      --add-data "assets/icon.png;." \
      --distpath "dist/windows" \
      --workpath "build/windows" \
      src/main_win.py
    ;;
  *)
    echo "Desteklenmeyen OS" >&2
    exit 1
    ;;
esac