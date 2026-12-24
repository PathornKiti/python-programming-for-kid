#!/usr/bin/env bash
# 🐢 macOS / Linux: double-click me! Pick a game or the lessons.
#   ./START.command            show the menu
#   ./START.command critters   go straight there (lessons, game, maze, setup...)
cd "$(dirname "$0")" || exit 1

fail() { echo "❌ $1"; read -r -p "Press Enter to close..."; exit 1; }

new_enough() {
  # A Mac without developer tools has a fake python3 that only opens a popup.
  [ "$(command -v python3)" = /usr/bin/python3 ] && [ "$(uname)" = Darwin ] && ! xcode-select -p >/dev/null 2>&1 && return 1
  python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null
}

if new_enough; then
  python3 launch.py "$@" || fail "Something went wrong. Read the message above."
  exit 0
fi

# No Python: keep a private copy inside this folder. Nothing else on the computer changes.
export UV_PYTHON_INSTALL_DIR="$PWD/.tools/python" UV_CACHE_DIR="$PWD/.tools/cache"
if [ ! -x .tools/uv ]; then
  echo "Python 3.10 or newer is not on this computer."
  echo "I can download a private copy into this folder (from astral.sh, needs internet)."
  read -r -p "Grown-up: press Enter to download, or close this window to stop. " || exit 1
  curl -LsSf https://astral.sh/uv/install.sh | env UV_UNMANAGED_INSTALL="$PWD/.tools" sh ||
    fail "Download failed. Check the internet and try again."
fi
.tools/uv run --no-project --python 3.12 launch.py "$@" || fail "Something went wrong. Read the message above."
