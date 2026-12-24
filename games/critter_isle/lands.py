"""
lands.py -- the six LANDS of the island, their guardians and dungeons.
=====================================================================

🧒 KID ZONE: you are ALLOWED to change this file!

The Sunny Meadow is in the middle. Five lands sit around it like slices of
a pie, and a beach goes all the way round the outside.

    "levels"   how strong the wild critters are: (lowest, highest)
    "bold"     how many attack first (0 = nobody, 1 = everybody)
    "weather"  "cold" needs a Warm Coat, "hot" needs Lava Boots
               (or a fire / ice critter at the front of your team!)
    "guardian" the big boss waiting at the shrine
"""

LANDS = {
    "meadow": {
        "name": "Sunny Meadow", "ground": (112, 178, 84), "speckles": [(96, 160, 70), (136, 198, 104)],
        "flowers": True, "trees": ["oak"], "tree_chance": 0.07,
        "things": {"tall_grass": 0.07, "bush": 0.035, "rock": 0.015},
        "levels": (2, 5), "bold": 0.0, "weather": None,
    },
    "forest": {
        "name": "Whisper Forest", "ground": (74, 140, 72), "speckles": [(60, 120, 62), (96, 158, 82)],
        "flowers": True, "trees": ["pine", "pine", "oak"], "tree_chance": 0.20,
        "things": {"tall_grass": 0.06, "bush": 0.03, "rock": 0.03},
        "levels": (6, 11), "bold": 0.15, "weather": None,
        "guardian": {"species": "thornling", "level": 13, "friends": ["bumbun"], "gem": "Leaf Gem"},
    },
    "desert": {
        "name": "Golden Desert", "ground": (228, 200, 132), "speckles": [(212, 182, 112), (240, 216, 156)],
        "flowers": False, "trees": ["cactus"], "tree_chance": 0.05,
        "things": {"rock": 0.03, "coal_block": 0.012, "iron_block": 0.012},
        "levels": (11, 17), "bold": 0.25, "weather": None,
        "guardian": {"species": "scorchclaw", "level": 19, "friends": ["dunesnap", "dunesnap"], "gem": "Sand Gem"},
    },
    "mountain": {
        "name": "Rumble Mountains", "ground": (140, 134, 124), "speckles": [(124, 118, 110), (156, 150, 140)],
        "flowers": False, "trees": ["pine"], "tree_chance": 0.02,
        "things": {"rock": 0.04, "coal_block": 0.02, "iron_block": 0.015},
        "levels": (16, 23), "bold": 0.3, "weather": None,
        "guardian": {"species": "titanox", "level": 25, "friends": ["cragmaw", "voltlynx"], "gem": "Stone Gem"},
    },
    "snow": {
        "name": "Snowy Peaks", "ground": (228, 236, 244), "speckles": [(208, 220, 234), (246, 250, 254)],
        "flowers": False, "trees": ["snow_pine"], "tree_chance": 0.11,
        "things": {"rock": 0.03, "crystal_block": 0.018, "coal_block": 0.01},
        "levels": (22, 29), "bold": 0.35, "weather": "cold",
        "guardian": {"species": "frostag", "level": 31, "friends": ["frostag", "flurrit"], "gem": "Frost Gem"},
    },
    "volcano": {
        "name": "Ember Volcano", "ground": (92, 76, 78), "speckles": [(76, 62, 66), (120, 84, 74)],
        "flowers": False, "trees": ["burnt_tree"], "tree_chance": 0.05,
        "things": {"rock": 0.03, "coal_block": 0.02, "iron_block": 0.015, "star_block": 0.012},
        "levels": (28, 36), "bold": 0.5, "weather": "hot",
        "guardian": {"species": "infernox", "level": 37, "friends": ["blazehound", "scorchclaw"], "gem": "Ember Gem"},
    },
    "beach": {
        "name": "Shell Beach", "ground": (240, 220, 164), "speckles": [(226, 204, 146), (250, 234, 186)],
        "flowers": False, "trees": ["palm"], "tree_chance": 0.05,
        "things": {"tall_grass": 0.03, "rock": 0.02},
        "levels": (5, 10), "bold": 0.05, "weather": None,
    },
    # ---- places you walk into (see scenes.py) ----
    "indoors": {
        "name": "Indoors", "ground": (190, 148, 100), "speckles": [(174, 132, 86), (204, 162, 114)],
        "flowers": False, "levels": (1, 1), "bold": 0, "weather": None,
    },
    "arena": {
        "name": "Battle Arena", "ground": (214, 190, 150), "speckles": [(198, 172, 132), (226, 204, 166)],
        "flowers": False, "levels": (1, 1), "bold": 0, "weather": None,
    },
    "cave": {
        "name": "Dungeon", "ground": (98, 92, 104), "speckles": [(84, 78, 92), (114, 108, 120)],
        "flowers": False, "levels": (1, 1), "bold": 0.5, "weather": None,
    },
}

# ---------------------------------------------------------------
# DUNGEONS: one in every outer land.
#   "loot"      what chests can have: (item, fewest, most)
#   "boss"      waits on the last floor      "treasure"  the prize for winning
# ---------------------------------------------------------------
DUNGEONS = {
    "forest": {
        "name": "Mossy Burrow", "floors": 3, "levels": (8, 11),
        "critters": ["gloomoth", "sproutle", "pebblet"], "ores": ["coal_block", "coal_block", "iron_block"],
        "loot": [("charm", 3, 6), ("potion", 1, 3), ("treat", 1, 2), ("coal", 3, 6)],
        "boss": {"species": "cragmaw", "level": 14, "friends": ["gloomoth"]},
        "treasure": {"coin": 80, "iron_charm": 3, "spirit_dust": 3},
    },
    "desert": {
        "name": "Buried Temple", "floors": 3, "levels": (13, 17),
        "critters": ["dunesnap", "pebblet", "gloomoth", "zapkit"], "ores": ["iron_block", "coal_block"],
        "loot": [("iron_charm", 1, 3), ("potion", 2, 4), ("iron", 2, 4), ("treat", 1, 3)],
        "boss": {"species": "scorchclaw", "level": 21, "friends": ["dunesnap", "zapkit"]},
        "treasure": {"coin": 150, "evo_crystal": 1, "iron": 6},
    },
    "mountain": {
        "name": "Echo Mines", "floors": 3, "levels": (18, 23),
        "critters": ["cragmaw", "pebblet", "duskwing"], "ores": ["iron_block", "crystal_block", "coal_block"],
        "loot": [("iron_charm", 2, 4), ("big_potion", 1, 2), ("crystal", 1, 3), ("wake_tea", 1, 2)],
        "boss": {"species": "titanox", "level": 27, "friends": ["cragmaw", "voltlynx"]},
        "treasure": {"coin": 250, "evo_crystal": 2, "crystal": 5},
    },
    "snow": {
        "name": "Frozen Halls", "floors": 3, "levels": (24, 29),
        "critters": ["flurrit", "frostag", "duskwing"], "ores": ["crystal_block", "iron_block"],
        "loot": [("big_potion", 1, 3), ("treat", 2, 5), ("crystal", 2, 4), ("spirit_dust", 2, 4)],
        "boss": {"species": "duskwing", "level": 33, "friends": ["frostag", "flurrit"]},
        "treasure": {"coin": 400, "evo_crystal": 2, "star_charm": 1},
    },
    "volcano": {
        "name": "Dragon's Oven", "floors": 3, "levels": (30, 36),
        "critters": ["scorchclaw", "blazehound", "cragmaw"], "ores": ["star_block", "crystal_block", "iron_block"],
        "loot": [("star_charm", 1, 1), ("big_potion", 2, 4), ("star_ore", 1, 3), ("evo_crystal", 1, 1)],
        "boss": {"species": "infernox", "level": 39, "friends": ["scorchclaw", "duskwing"]},
        "treasure": {"coin": 700, "star_charm": 5, "evo_crystal": 3},
    },
}

# The pie slices, in the order they go around the island.
AROUND = ["forest", "desert", "mountain", "snow", "volcano"]

# The Star Gate in the meadow opens when you have all five gems.
FINAL_GUARDIAN = {"species": "aurorix", "level": 42, "friends": ["frostag", "voltlynx", "duskwing"]}
