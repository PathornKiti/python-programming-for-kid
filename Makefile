VENV := .venv
PYTHON ?= python3
PYTHON_WINDOWS ?= py -3

ifeq ($(OS),Windows_NT)
	LAUNCH := $(PYTHON_WINDOWS) launch.py
	RM_VENV := if exist $(VENV) rmdir /s /q $(VENV)
	PYTHON_CHECK := $(PYTHON_WINDOWS) --version >NUL 2>NUL
	ACTIVATE_HINT := $(VENV)\Scripts\activate
else
	LAUNCH := $(PYTHON) launch.py
	RM_VENV := rm -rf $(VENV)
	PYTHON_CHECK := command -v $(PYTHON) >/dev/null 2>&1
	ACTIVATE_HINT := source $(VENV)/bin/activate
endif

.PHONY: help setup check-python notebook lab start activate lesson clean journey maze game critters

help:
	@echo "🐢 Py's Python Adventure"
	@echo ""
	@echo "Grown-up first step:"
	@echo "  make setup      Build the toolbox in .venv (shared by lessons and games)"
	@echo ""
	@echo "Kid-friendly buttons:"
	@echo "  make start      Open the lessons in Jupyter Notebook"
	@echo "  make lesson     Same as make start"
	@echo "  make maze       Play Lesson 11: Maze Runner (pygame window)"
	@echo "  make game       Play Ember Woods: forest survival (pygame window)"
	@echo "  make critters   Play Critter Isle: catch, craft, explore (pygame window)"
	@echo "  make journey    Show the happy learning path"
	@echo ""
	@echo "Other helpers:"
	@echo "  make lab        Open JupyterLab"
	@echo "  make clean      Remove the local .venv toolbox"

check-python:
ifeq ($(OS),Windows_NT)
	@$(PYTHON_CHECK) || (echo ❌ Python was not found. & echo Please install Python 3.10+ from https://www.python.org/downloads/ & echo IMPORTANT: tick "Add python.exe to PATH" during install. & echo Then open a new terminal and run: make setup & exit /b 1)
else
	@$(PYTHON_CHECK) || { \
		echo "❌ Python 3 was not found."; \
		echo "Please install Python 3.10+ from https://www.python.org/downloads/"; \
		echo "Then open a new terminal and run: make setup"; \
		exit 1; \
	}
endif

setup: check-python
	$(LAUNCH) setup
	@echo ""
	@echo "✅ Setup done!"
	@echo "   Kid start command: make start"
	@echo "   Jupyter opens the lessons folder so the student can choose any lesson"

start: notebook

lesson: notebook

notebook: check-python
	$(LAUNCH) lessons

lab: check-python
	$(LAUNCH) lab

maze: check-python
	$(LAUNCH) maze

game: check-python
	$(LAUNCH) game

critters: check-python
	$(LAUNCH) critters

journey:
	@echo "🐢 Student journey"
	@echo "  1. A grown-up runs: make setup"
	@echo "  2. The student runs: make start"
	@echo "  3. Jupyter opens the lessons folder"
	@echo "  4. Click a cell, press Shift + Enter, and follow Py!"
	@echo "  5. Start with 00_welcome, then choose the next lesson folder."

activate:
	@echo "Run this in your terminal if a grown-up wants the toolbox shell:"
	@echo "    $(ACTIVATE_HINT)"

clean:
	$(RM_VENV)
ifeq ($(OS),Windows_NT)
	@for /d /r %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"
	@for /d /r %%d in (.ipynb_checkpoints) do @if exist "%%d" rmdir /s /q "%%d"
else
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".ipynb_checkpoints" -exec rm -rf {} +
endif
