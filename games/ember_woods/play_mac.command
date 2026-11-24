#!/usr/bin/env bash
# 🔥 Ember Woods launcher for macOS -- double-click me in Finder!
#
# The first time, this builds the project's toolbox (.venv) and installs
# pygame. After that it just starts the game. It never installs Python
# itself -- a grown-up does that once from python.org.

cd "$(dirname "$0")/../.." || exit 1     # go to the project folder

if [ ! -x ".venv/bin/python" ]; then
  if ! command -v python3 >/dev/null 2>&1; then
    echo "❌ Python 3 was not found."
    echo "   Ask a grown-up to install Python 3.10+ from https://www.python.org/downloads/"
    read -r -p "Press Enter to close..."
    exit 1
  fi
  echo "🔧 First time setup: building the toolbox (this takes a minute)..."
  python3 -m venv .venv || { read -r -p "Setup failed. Press Enter to close..."; exit 1; }
  .venv/bin/python -m pip install --upgrade pip
  .venv/bin/pip install -r requirements.txt || { read -r -p "Setup failed. Press Enter to close..."; exit 1; }
fi

if ! .venv/bin/python -c "import pygame" >/dev/null 2>&1; then
  echo "🔧 Installing pygame..."
  .venv/bin/pip install "pygame>=2.5" || { read -r -p "Couldn't install pygame. Press Enter to close..."; exit 1; }
fi

echo "🔥 Starting Ember Woods..."
.venv/bin/python games/ember_woods/main.py
