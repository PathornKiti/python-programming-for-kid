"""
save_system.py -- how the game remembers your adventure.
=========================================================

Saving is simpler than it sounds:

  1. Put everything worth remembering into ONE big dictionary.
  2. Turn that dictionary into text with json.dump() and write it to a file.
  3. Next time, read the file back with json.load() -- and you get the
     same dictionary back!

Save files live in the  saves/  folder, one per slot:

    saves/slot_1.json   saves/slot_2.json   saves/slot_3.json

🧒 Peek inside! Open a save file in any text editor. It's just a
dictionary written as text. (Change "log": 3 to "log": 99, save it, and
load the game... shhh, nobody has to know. 🤫)
"""
import json
import os
from datetime import datetime

SAVE_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saves")
SAVE_VERSION = 3          # bump this when the save format changes
SLOTS = [1, 2, 3]


def slot_path(slot):
    return os.path.join(SAVE_FOLDER, "slot_{}.json".format(slot))


def save_game(slot, data):
    """Write the game's dictionary to a file. Returns True if it worked."""
    os.makedirs(SAVE_FOLDER, exist_ok=True)
    data = dict(data)
    data["version"] = SAVE_VERSION
    data["saved_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    # Write to a temporary file first, then swap it in. If the computer
    # turns off halfway through, your old save is still safe!
    temp = slot_path(slot) + ".tmp"
    try:
        with open(temp, "w") as f:
            json.dump(data, f, indent=1)
        os.replace(temp, slot_path(slot))
        return True
    except OSError:
        return False


def load_game(slot):
    """Read a save file back into a dictionary. Returns None if there
    isn't one (or if it got broken)."""
    try:
        with open(slot_path(slot)) as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    if data.get("version") != SAVE_VERSION:
        return None
    return data


def slot_summary(slot):
    """A short description for the menu, like 'Night 4 - saved 2026-11-24'."""
    data = load_game(slot)
    if data is None:
        if os.path.exists(slot_path(slot)):
            return "Broken or old save file"
        return "Empty"
    clock = data["clock"]
    return "{} {}  -  {} nights survived  -  {}".format(
        "Night" if clock["is_night"] else "Day", clock["day"],
        clock["nights_survived"], data.get("saved_at", "?"))


def slot_exists(slot):
    return os.path.exists(slot_path(slot))


def delete_save(slot):
    if slot_exists(slot):
        os.remove(slot_path(slot))
