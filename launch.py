"""One launcher for everything: the lessons and the games share ONE toolbox.

    python launch.py            show a menu
    python launch.py setup      build or update the toolbox (.venv)
    python launch.py lessons    open the lessons in Jupyter Notebook
    python launch.py lab        open the lessons in JupyterLab
    python launch.py game       play Ember Woods
    python launch.py critters   play Critter Isle
    python launch.py maze       play Lesson 11: Maze Runner

The toolbox lives in .venv next to this file. It is built the first time
you run any of these, and updated whenever requirements.txt changes.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
VENV_PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
REQUIREMENTS = ROOT / "requirements.txt"
STAMP = VENV / "installed-requirements.txt"  # written only after a good install

TARGETS = {
    "setup": None,
    "lessons": ["-m", "notebook", "lessons"],
    "lab": ["-m", "jupyterlab", "lessons"],
    "game": ["games/ember_woods/main.py"],
    "critters": ["games/critter_isle/main.py"],
    "maze": ["lessons/11_maze_runner/maze_runner.py"],
}


MENU = [("critters", "Play Critter Isle"), ("game", "Play Ember Woods"),
        ("maze", "Play Maze Runner"), ("lessons", "Open the Python lessons")]


def ask():
    """No argument (someone double-clicked START): ask what to do."""
    print("\n🐢 What would you like to do?\n")
    for number, (_, words) in enumerate(MENU, 1):
        print("  {}. {}".format(number, words))
    choice = ""
    while choice not in [str(n) for n in range(1, len(MENU) + 1)]:
        try:
            choice = input("\nType a number and press Enter: ").strip()
        except (EOFError, KeyboardInterrupt):
            sys.exit(0)
    return MENU[int(choice) - 1][0]


def run(*args):
    return subprocess.call([str(a) for a in args], cwd=str(ROOT))


def venv_works():
    """False if .venv is missing, half-built, or its Python was uninstalled."""
    try:
        return subprocess.call([str(VENV_PYTHON), "-c", "import pip"],
                               stderr=subprocess.DEVNULL) == 0
    except OSError:
        return False


def ensure_toolbox():
    wanted = REQUIREMENTS.read_text(encoding="utf-8")
    works = venv_works()
    if works and STAMP.exists() and STAMP.read_text(encoding="utf-8") == wanted:
        return
    print("Setting up the toolbox. This takes a few minutes, but only once...", flush=True)
    if not works:
        if sys.version_info < (3, 10):
            sys.exit("[!] This Python is too old (%s). Install Python 3.10 or newer from "
                     "https://www.python.org/downloads/" % sys.version.split()[0])
        if run(sys.executable, "-m", "venv", "--clear", VENV):
            sys.exit("[!] Could not build the toolbox folder (.venv).")
    # Older toolboxes have "pygame", which clashes with pygame-ce.
    run(VENV_PYTHON, "-m", "pip", "uninstall", "-y", "-q", "pygame")
    if run(VENV_PYTHON, "-m", "pip", "install", "-r", REQUIREMENTS):
        sys.exit("[!] Setup failed. Check your internet connection and try again.")
    STAMP.write_text(wanted, encoding="utf-8")
    print("Toolbox ready!", flush=True)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")    # old Windows windows can't print emoji
    target = sys.argv[1] if len(sys.argv) == 2 else "" if sys.argv[1:] else ask()
    if target not in TARGETS:
        sys.exit(__doc__)
    ensure_toolbox()
    if TARGETS[target]:
        try:
            sys.exit(run(VENV_PYTHON, *TARGETS[target]))
        except KeyboardInterrupt:  # Ctrl+C is the normal way to stop Jupyter
            pass


if __name__ == "__main__":
    main()
