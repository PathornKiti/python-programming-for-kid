"""
biomes.py -- the different LANDS of the forest.
================================================

🧒 KID ZONE: you are ALLOWED to change this file!

The forest is made of rings around your campfire, like the rings of a
tree trunk. Ring 0 is the middle. You start with only ring 0 open --
everything else is hidden in thick MIST. Every time you upgrade the
campfire, the mist pulls back one more ring.

    ring 0: Sunny Meadow
    ring 1: Pine Forest
    ring 2: Misty Swamp  AND  Rocky Highlands (half the ring each)
    ring 3: Frozen North
    ring 4: Ancient Grove

Each biome is a dictionary. Try:
  * Make the meadow full of berry bushes: "bush": 0.035  -->  "bush": 0.3
  * Make the Frozen North warm:  "cold": True  -->  "cold": False
  * Paint the meadow grass purple: change its "ground" colour.
"""

# Where each ring ends, counted in tiles from the campfire.
RING_EDGES = [15, 27, 39, 51, 999]

BIOMES = {
    "meadow": {
        "name": "Sunny Meadow",
        "ring": 0,
        "ground": (98, 166, 76),
        "speckles": [(84, 148, 64), (122, 186, 92)],
        "flowers": True,
        "water": "water",
        "trees": ["oak"],
        "tree_chance": 0.10,
        # every other thing that can grow here, and how often (0.02 = 2 in 100 tiles)
        "things": {"rock": 0.02, "bush": 0.035, "scrap": 0.004},
        "cold": False,
        "mud": False,
    },
    "pine": {
        "name": "Pine Forest",
        "ring": 1,
        "ground": (74, 138, 70),
        "speckles": [(60, 118, 60), (96, 156, 80), (110, 96, 60)],
        "flowers": False,
        "water": "water",
        "trees": ["pine", "pine", "oak"],
        "tree_chance": 0.24,
        "things": {"rock": 0.03, "bush": 0.015, "scrap": 0.008},
        "cold": False,
        "mud": False,
    },
    "swamp": {
        "name": "Misty Swamp",
        "ring": 2,
        "ground": (92, 108, 64),
        "speckles": [(74, 90, 52), (112, 124, 74), (70, 64, 46)],
        "flowers": False,
        "water": "bog",
        "trees": ["willow"],
        "tree_chance": 0.10,
        "things": {"mushroom": 0.05, "bog": 0.07, "scrap": 0.006},
        "cold": False,
        "mud": True,         # slows you down unless you wear boots
    },
    "highlands": {
        "name": "Rocky Highlands",
        "ring": 2,
        "ground": (150, 140, 112),
        "speckles": [(128, 120, 96), (172, 162, 134), (110, 104, 92)],
        "flowers": False,
        "water": "water",
        "trees": ["pine"],
        "tree_chance": 0.05,
        "things": {"rock": 0.08, "ore": 0.045, "scrap": 0.012},
        "cold": False,
        "mud": False,
    },
    "snow": {
        "name": "Frozen North",
        "ring": 3,
        "ground": (226, 234, 240),
        "speckles": [(204, 214, 228), (244, 248, 252)],
        "flowers": False,
        "water": "ice",      # frozen lakes -- you can walk on them!
        "trees": ["snow_pine"],
        "tree_chance": 0.13,
        "things": {"rock": 0.03, "crystal": 0.03},
        "cold": True,        # freezing even in the daytime -- wear warm clothes!
        "mud": False,
    },
    "grove": {
        "name": "Ancient Grove",
        "ring": 4,
        "ground": (56, 110, 96),
        "speckles": [(44, 92, 82), (76, 134, 116), (120, 90, 150)],
        "flowers": True,
        "water": "water",
        "trees": ["elder"],
        "tree_chance": 0.14,
        "things": {"crystal": 0.02, "ore": 0.02, "scrap": 0.02, "mushroom": 0.02, "bush": 0.02},
        "cold": False,
        "mud": False,
    },
}

# What colour each biome is on the map screen (press M).
MAP_COLOURS = {name: biome["ground"] for name, biome in BIOMES.items()}
