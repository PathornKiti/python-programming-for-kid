"""
🐾 CRITTER ISLE ⛏️  -- catch critters, mine, build and explore, in Python.

Run it from the project folder:

    make critters        or        python3 launch.py critters

Then read README.md in this folder for "Code Quests" -- ways to change
the game by editing its Python files.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Critter Isle borrows three files from its sister game Ember Woods:
# sprites.py (trees, rocks, the trainer), lighting.py and save_system.py.
# Our own folder comes first, so files with the same name here win.
sys.path.append(os.path.join(HERE, "..", "ember_woods"))

import save_system  # noqa: E402

save_system.SAVE_FOLDER = os.path.join(HERE, "saves")       # our OWN saves, please!
save_system.SAVE_VERSION = 1

from game import Game  # noqa: E402

if __name__ == "__main__":
    Game().run()
