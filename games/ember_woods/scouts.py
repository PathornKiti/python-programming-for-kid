"""
scouts.py -- the four LOST SCOUTS waiting to be rescued.
=========================================================

🧒 KID ZONE: you are ALLOWED to change this file!

Four scouts got lost in the forest and are stuck in bramble cages,
guarded by hunters. Each one is hidden in a different ring of the map
(see biomes.py), so you can only reach them after the campfire pushes
the mist back far enough.

Break a cage, then lead the scout back into the campfire light. Every
scout you rescue:
  * makes the nights SHORTER (see NIGHT_SHORTER_PER_SCOUT in settings.py)
  * helps out around camp with their own special perk

Each scout is a dictionary:
    "ring"        -- which ring of the map their cage is in
    "scarf"       -- the colour of their scarf (red, green, blue)
    "dawn_gifts"  -- what they bring you every morning
    "fire_burn"   -- 0.75 means the fire burns 25% slower

Try:
  * Rename a scout to your own name.
  * Make Pip bring 20 logs every morning.
  * Give Wren a "fire_burn" too and watch the fire last forever.
"""

SCOUTS = {
    "pip": {
        "name": "Pip",
        "ring": 1,
        "scarf": (230, 90, 60),
        "perk": "Pip gathers 4 logs for you every morning.",
        "dawn_gifts": {"log": 4},
    },
    "juniper": {
        "name": "Juniper",
        "ring": 2,
        "scarf": (90, 180, 90),
        "perk": "Juniper tends the campfire: it burns 25% slower.",
        "fire_burn": 0.75,
    },
    "rook": {
        "name": "Rook",
        "ring": 3,
        "scarf": (80, 120, 230),
        "perk": "Rook cooks 2 meals for you every morning.",
        "dawn_gifts": {"cooked_meat": 2},
    },
    "wren": {
        "name": "Wren",
        "ring": 4,
        "scarf": (210, 120, 220),
        "perk": "Wren whittles 5 arrows for you every morning.",
        "dawn_gifts": {"arrow": 5},
    },
}
