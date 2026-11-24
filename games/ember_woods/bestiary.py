"""
bestiary.py -- every ANIMAL and MONSTER, described with dictionaries.
======================================================================

🧒 KID ZONE: you are ALLOWED to change this file!

The game reads this dictionary to decide what lives where. Each
creature says:

    "when"      -- "day" (animals) or "night" (hunters and wisps)
    "biomes"    -- a LIST of the biomes it lives in (see biomes.py)
    "behaviour" -- how its brain works (the code is in entities.py):
                     "skittish"  runs away from you
                     "defensive" minds its own business... until you hit it
                     "hunter"    chases you at night, but fears the campfire
                     "gloom"     a ghost: weapons pass through, light hurts it
    "weight"    -- how common it is compared to others (bigger = more)
    "drops"     -- what it leaves behind: {item: how many}

Try:
  * Make rabbits as tough as wolves:  "hp": 6  -->  "hp": 30
  * Let wolves live in the meadow in the DAY: change "when"!
  * Make boars drop 5 meat.
"""

BESTIARY = {
    # ------------------------------------------------ daytime animals
    "rabbit": {
        "name": "Rabbit", "when": "day", "behaviour": "skittish",
        "biomes": ["meadow", "pine", "grove"], "weight": 5,
        "hp": 6, "speed": 120, "damage": 0,
        "drops": {"raw_meat": 1, "fur": 1},
    },
    "boar": {
        "name": "Wild Boar", "when": "day", "behaviour": "defensive",
        "biomes": ["meadow", "pine", "highlands", "grove"], "weight": 2,
        "hp": 34, "speed": 110, "damage": 10,
        "drops": {"raw_meat": 2, "pelt": 1},
    },
    "frog": {
        "name": "Bog Frog", "when": "day", "behaviour": "skittish",
        "biomes": ["swamp"], "weight": 5,
        "hp": 4, "speed": 90, "damage": 0,
        "drops": {"raw_meat": 1},
    },
    "snow_hare": {
        "name": "Snow Hare", "when": "day", "behaviour": "skittish",
        "biomes": ["snow"], "weight": 5,
        "hp": 8, "speed": 140, "damage": 0,
        "drops": {"raw_meat": 1, "fur": 2},
    },
    "goat": {
        "name": "Mountain Goat", "when": "day", "behaviour": "defensive",
        "biomes": ["highlands", "snow"], "weight": 3,
        "hp": 28, "speed": 100, "damage": 8,
        "drops": {"raw_meat": 2, "fur": 2},
    },

    # ------------------------------------------------ night hunters
    "wolf": {
        "name": "Wolf", "when": "night", "behaviour": "hunter",
        "biomes": ["meadow", "pine", "highlands"], "weight": 5,
        "hp": 30, "speed": 95, "damage": 8,
        "drops": {"pelt": 1, "raw_meat": 1},
    },
    "bog_lurker": {
        "name": "Bog Lurker", "when": "night", "behaviour": "hunter",
        "biomes": ["swamp"], "weight": 5,
        "hp": 55, "speed": 60, "damage": 14,
        "drops": {"mushroom": 3, "pelt": 1},
    },
    "frost_wolf": {
        "name": "Frost Wolf", "when": "night", "behaviour": "hunter",
        "biomes": ["snow"], "weight": 5,
        "hp": 50, "speed": 115, "damage": 12,
        "drops": {"pelt": 2, "crystal": 1},
    },
    "thornback": {
        "name": "Thornback", "when": "night", "behaviour": "hunter",
        "biomes": ["grove"], "weight": 5,
        "hp": 120, "speed": 80, "damage": 20,
        "drops": {"pelt": 3, "crystal": 2, "iron": 2},
    },
    "wisp": {
        "name": "Gloom Wisp", "when": "night", "behaviour": "gloom",
        "biomes": [], "weight": 0,      # wisps are spawned separately, anywhere
        "hp": 1, "speed": 60, "damage": 12,
        "drops": {"coal": 1},
    },
}
