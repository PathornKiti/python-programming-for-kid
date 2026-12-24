"""
critters.py -- every CRITTER, every MOVE and every TYPE.
========================================================

🧒 KID ZONE: you are ALLOWED to change this file!

Each critter is a dictionary (like the cards in Lesson 14):

    "type"     its element: leaf, fire, water, rock, spark, ice, shadow, wild, star
    "hp", "attack", "defense", "speed"   how strong it is (30 is about normal)
    "catch"    how easy it is to catch (1.0 = easy, 0.2 = very hard)
    "lands"    a LIST of the lands it lives in (see lands.py)
    "when"     "day", "night" or "any"
    "moves"    {level: move it learns at that level}
    "evolves"  what it turns into, at which level, and which item it "needs"

Try:
  * Make Sproutle super strong:   "attack": 30  -->  "attack": 99
  * Let Cindpup live in the meadow:  add "meadow" to its "lands" list
  * Invent your OWN critter family: see families.py!
"""
from families import add_families

# ---------------------------------------------------------------
# Which type is STRONG against which?  (Strong = double damage.
# Attack the other way round and you only do half.)
# ---------------------------------------------------------------
STRONG = {
    "leaf":   ["water", "rock"],
    "fire":   ["leaf", "ice"],
    "water":  ["fire", "rock"],
    "rock":   ["spark", "fire"],
    "spark":  ["water", "shadow"],
    "ice":    ["leaf", "spark"],
    "shadow": ["ice", "star"],
    "star":   ["shadow"],
    "wild":   [],
}

TYPE_COLOURS = {
    "leaf": (96, 178, 74), "fire": (232, 98, 52), "water": (70, 140, 214),
    "rock": (158, 126, 92), "spark": (232, 190, 40), "ice": (120, 200, 230),
    "shadow": (130, 92, 178), "star": (240, 130, 190), "wild": (160, 156, 146),
}

# ---------------------------------------------------------------
# HELPERS: the FIRST critter in your team walks behind you and helps!
# ---------------------------------------------------------------
HELPERS = {
    "leaf":   "Finds double when you gather plants and wood",
    "fire":   "Lights up the night and keeps you warm",
    "water":  "Lets you swim across water",
    "rock":   "Digs and mines twice as fast",
    "spark":  "Makes you run faster",
    "ice":    "Keeps you cool in hot lands",
    "shadow": "Wild critters don't notice you",
    "star":   "Heals you slowly",
    "wild":   "Finds extra fluff after battles",
}

# ---------------------------------------------------------------
# MOVES.  In a fight YOU click the skills of your critter (the 4 newest ones).
# Wild critters choose by themselves. Everybody can always Tackle.
#   "power"  how hard it hits
#   "style"  "touch" = runs up and bonks,  "shoot" = fires from far away,
#            "burst" = hits every enemy close by
#   "rest"   seconds before the critter can use this move again
#   "does"   special moves that don't hit: "heal", "shield" or "boost"
# ---------------------------------------------------------------
MOVES = {
    "tackle":          {"name": "Tackle",          "type": "wild",   "power": 40, "style": "touch", "rest": 1.2},
    "headbutt":        {"name": "Headbutt",        "type": "wild",   "power": 65, "style": "touch", "rest": 3.0},
    "leaf_slap":       {"name": "Leaf Slap",       "type": "leaf",   "power": 45, "style": "shoot", "rest": 1.4},
    "vine_whirl":      {"name": "Vine Whirl",      "type": "leaf",   "power": 70, "style": "touch", "rest": 3.0},
    "forest_fury":     {"name": "Forest Fury",     "type": "leaf",   "power": 95, "style": "burst", "rest": 7.0},
    "ember_puff":      {"name": "Ember Puff",      "type": "fire",   "power": 45, "style": "shoot", "rest": 1.4},
    "flame_dash":      {"name": "Flame Dash",      "type": "fire",   "power": 70, "style": "touch", "rest": 3.0},
    "volcano_roar":    {"name": "Volcano Roar",    "type": "fire",   "power": 95, "style": "burst", "rest": 7.0},
    "bubble_pop":      {"name": "Bubble Pop",      "type": "water",  "power": 45, "style": "shoot", "rest": 1.4},
    "wave_crash":      {"name": "Wave Crash",      "type": "water",  "power": 70, "style": "touch", "rest": 3.0},
    "tidal_smash":     {"name": "Tidal Smash",     "type": "water",  "power": 95, "style": "burst", "rest": 7.0},
    "pebble_toss":     {"name": "Pebble Toss",     "type": "rock",   "power": 45, "style": "shoot", "rest": 1.4},
    "rock_roll":       {"name": "Rock Roll",       "type": "rock",   "power": 70, "style": "touch", "rest": 3.0},
    "mountain_slam":   {"name": "Mountain Slam",   "type": "rock",   "power": 95, "style": "burst", "rest": 7.0},
    "static_zap":      {"name": "Static Zap",      "type": "spark",  "power": 45, "style": "shoot", "rest": 1.4},
    "thunder_dash":    {"name": "Thunder Dash",    "type": "spark",  "power": 70, "style": "touch", "rest": 3.0},
    "lightning_storm": {"name": "Lightning Storm", "type": "spark",  "power": 95, "style": "burst", "rest": 7.0},
    "snowball":        {"name": "Snowball",        "type": "ice",    "power": 45, "style": "shoot", "rest": 1.4},
    "frost_bite":      {"name": "Frost Bite",      "type": "ice",    "power": 70, "style": "touch", "rest": 3.0},
    "blizzard_spin":   {"name": "Blizzard Spin",   "type": "ice",    "power": 95, "style": "burst", "rest": 7.0},
    "spook":           {"name": "Spook",           "type": "shadow", "power": 45, "style": "shoot", "rest": 1.4},
    "shadow_claw":     {"name": "Shadow Claw",     "type": "shadow", "power": 70, "style": "touch", "rest": 3.0},
    "nightmare":       {"name": "Nightmare",       "type": "shadow", "power": 95, "style": "burst", "rest": 7.0},
    "star_beam":       {"name": "Star Beam",       "type": "star",   "power": 60, "style": "shoot", "rest": 1.4},
    # special moves
    "nap":             {"name": "Quick Nap",       "type": "wild",   "does": "heal",   "rest": 14.0},
    "harden":          {"name": "Harden",          "type": "wild",   "does": "shield", "rest": 11.0},
    "roar":            {"name": "Brave Roar",      "type": "wild",   "does": "boost",  "rest": 13.0},
}
HEAL_PART = 0.3         # Quick Nap gives back 30% of health
SHIELD_BLOCKS = 0.4     # Harden: damage is multiplied by this...
BOOST_POWER = 1.4       # Brave Roar: attacks hit 1.4 times as hard...
EFFECT_SECONDS = 5.0    # ...and both last this long

# Practice makes perfect!  Every time a critter uses a move it gets better
# at it.  After 15 uses the move earns a star, after 50 two stars, and
# after 120 three stars.  Each star adds 15% power.
MASTERY_USES = [15, 50, 120]
MASTERY_BONUS = 0.15

# A family shares its moves, so we only write each list once.
SPROUT_MOVES = {1: "tackle", 3: "leaf_slap", 8: "nap", 14: "vine_whirl", 22: "roar", 28: "forest_fury"}
CINDER_MOVES = {1: "tackle", 3: "ember_puff", 8: "roar", 14: "flame_dash", 21: "headbutt", 28: "volcano_roar"}
DROP_MOVES = {1: "tackle", 3: "bubble_pop", 8: "harden", 14: "wave_crash", 22: "nap", 28: "tidal_smash"}
PEBBLE_MOVES = {1: "tackle", 5: "pebble_toss", 9: "harden", 16: "rock_roll", 23: "headbutt", 30: "mountain_slam"}
SPARK_MOVES = {1: "tackle", 4: "static_zap", 11: "roar", 16: "thunder_dash", 28: "lightning_storm"}
FROST_MOVES = {1: "tackle", 4: "snowball", 12: "nap", 17: "frost_bite", 29: "blizzard_spin"}
GLOOM_MOVES = {1: "tackle", 4: "spook", 10: "nap", 16: "shadow_claw", 28: "nightmare"}
BUN_MOVES = {1: "tackle", 5: "nap", 10: "headbutt", 16: "roar", 20: "thunder_dash"}
DUNE_MOVES = {1: "tackle", 5: "pebble_toss", 10: "roar", 15: "flame_dash", 22: "rock_roll", 30: "volcano_roar"}

CRITTERS = {
    # ------------------------------------------------ 🌱 the leaf family
    "sproutle": {
        "name": "Sproutle", "type": "leaf", "hp": 31, "attack": 29, "defense": 31, "speed": 25,
        "catch": 0.8, "lands": ["meadow", "forest"], "when": "day", "moves": SPROUT_MOVES,
        "evolves": {"into": "thornling", "level": 14},
        "about": "Naps in the sun until its leaf tickles.",
    },
    "thornling": {
        "name": "Thornling", "type": "leaf", "hp": 38, "attack": 36, "defense": 38, "speed": 30,
        "catch": 0.45, "lands": ["forest"], "when": "day", "moves": SPROUT_MOVES,
        "evolves": {"into": "briarbeast", "level": 28, "needs": "evo_crystal"},
        "about": "Grows a new flower for every friend it makes.",
    },
    "briarbeast": {
        "name": "Briarbeast", "type": "leaf", "hp": 48, "attack": 45, "defense": 47, "speed": 34,
        "catch": 0.15, "lands": [], "when": "day", "moves": SPROUT_MOVES,
        "about": "Whole gardens grow on its back. Birds love it.",
    },
    # ------------------------------------------------ 🔥 the fire family
    "cindpup": {
        "name": "Cindpup", "type": "fire", "hp": 28, "attack": 33, "defense": 26, "speed": 31,
        "catch": 0.7, "lands": ["desert", "volcano"], "when": "any", "moves": CINDER_MOVES,
        "evolves": {"into": "blazehound", "level": 14},
        "about": "Its tail is as warm as toast.",
    },
    "blazehound": {
        "name": "Blazehound", "type": "fire", "hp": 35, "attack": 42, "defense": 32, "speed": 38,
        "catch": 0.4, "lands": ["volcano"], "when": "any", "moves": CINDER_MOVES,
        "evolves": {"into": "infernox", "level": 28, "needs": "evo_crystal"},
        "about": "Runs so fast it leaves smoky paw prints.",
    },
    "infernox": {
        "name": "Infernox", "type": "fire", "hp": 44, "attack": 53, "defense": 39, "speed": 43,
        "catch": 0.15, "lands": [], "when": "any", "moves": CINDER_MOVES,
        "about": "Its mane never goes out, even in the rain.",
    },
    # ------------------------------------------------ 💧 the water family
    "drizzlet": {
        "name": "Drizzlet", "type": "water", "hp": 32, "attack": 28, "defense": 30, "speed": 27,
        "catch": 0.75, "lands": ["beach", "forest"], "when": "any", "moves": DROP_MOVES,
        "evolves": {"into": "tidefin", "level": 14},
        "about": "Giggles when it rains. It is mostly made of rain.",
    },
    "tidefin": {
        "name": "Tidefin", "type": "water", "hp": 40, "attack": 36, "defense": 37, "speed": 33,
        "catch": 0.45, "lands": ["beach"], "when": "any", "moves": DROP_MOVES,
        "evolves": {"into": "torrentusk", "level": 28, "needs": "evo_crystal"},
        "about": "Surfs home on the last wave of the day.",
    },
    "torrentusk": {
        "name": "Torrentusk", "type": "water", "hp": 52, "attack": 44, "defense": 46, "speed": 36,
        "catch": 0.15, "lands": [], "when": "any", "moves": DROP_MOVES,
        "about": "Can drink a pond and put it back again.",
    },
    # ------------------------------------------------ 🪨 the rock family
    "pebblet": {
        "name": "Pebblet", "type": "rock", "hp": 28, "attack": 29, "defense": 38, "speed": 16,
        "catch": 0.8, "lands": ["mountain", "desert"], "when": "any", "moves": PEBBLE_MOVES,
        "evolves": {"into": "cragmaw", "level": 18},
        "about": "Pretends to be a rock. It is very good at it.",
    },
    "cragmaw": {
        "name": "Cragmaw", "type": "rock", "hp": 38, "attack": 38, "defense": 48, "speed": 19,
        "catch": 0.4, "lands": ["mountain"], "when": "any", "moves": PEBBLE_MOVES,
        "evolves": {"into": "titanox", "level": 32, "needs": "evo_crystal"},
        "about": "Eats gravel for breakfast. Crunch, crunch.",
    },
    "titanox": {
        "name": "Titanox", "type": "rock", "hp": 50, "attack": 48, "defense": 58, "speed": 22,
        "catch": 0.12, "lands": [], "when": "any", "moves": PEBBLE_MOVES,
        "about": "Old maps say it is a hill. Old maps are wrong.",
    },
    # ------------------------------------------------ 🐰 the bun family
    "bumbun": {
        "name": "Bumbun", "type": "wild", "hp": 30, "attack": 26, "defense": 25, "speed": 34,
        "catch": 1.0, "lands": ["meadow", "forest", "beach"], "when": "day", "moves": BUN_MOVES,
        "evolves": {"into": "hoppalop", "level": 16},
        "about": "Bumps into things, says sorry, bumps again.",
    },
    "hoppalop": {
        "name": "Hoppalop", "type": "wild", "hp": 44, "attack": 40, "defense": 37, "speed": 47,
        "catch": 0.4, "lands": ["forest"], "when": "day", "moves": BUN_MOVES,
        "about": "One hop takes it over a house.",
    },
    # ------------------------------------------------ ⚡ the spark family
    "zapkit": {
        "name": "Zapkit", "type": "spark", "hp": 26, "attack": 33, "defense": 24, "speed": 40,
        "catch": 0.55, "lands": ["meadow", "desert"], "when": "any", "moves": SPARK_MOVES,
        "evolves": {"into": "voltlynx", "level": 20},
        "about": "Rub its fur and your hair stands up.",
    },
    "voltlynx": {
        "name": "Voltlynx", "type": "spark", "hp": 38, "attack": 48, "defense": 35, "speed": 56,
        "catch": 0.25, "lands": ["mountain"], "when": "any", "moves": SPARK_MOVES,
        "about": "You see it first and hear it a second later.",
    },
    # ------------------------------------------------ ❄️ the frost family
    "flurrit": {
        "name": "Flurrit", "type": "ice", "hp": 29, "attack": 31, "defense": 29, "speed": 34,
        "catch": 0.6, "lands": ["snow"], "when": "any", "moves": FROST_MOVES,
        "evolves": {"into": "frostag", "level": 25},
        "about": "Collects snowflakes. No two are the same!",
    },
    "frostag": {
        "name": "Frostag", "type": "ice", "hp": 44, "attack": 45, "defense": 41, "speed": 42,
        "catch": 0.25, "lands": ["snow"], "when": "any", "moves": FROST_MOVES,
        "about": "Its antlers ring like bells in the wind.",
    },
    # ------------------------------------------------ 🌙 the gloom family
    "gloomoth": {
        "name": "Gloomoth", "type": "shadow", "hp": 27, "attack": 31, "defense": 26, "speed": 36,
        "catch": 0.6, "lands": ["meadow", "forest", "desert", "beach"], "when": "night", "moves": GLOOM_MOVES,
        "evolves": {"into": "duskwing", "level": 22},
        "about": "Afraid of the dark, so it brings its own glow.",
    },
    "duskwing": {
        "name": "Duskwing", "type": "shadow", "hp": 40, "attack": 47, "defense": 38, "speed": 50,
        "catch": 0.25, "lands": ["mountain", "snow", "volcano"], "when": "night", "moves": GLOOM_MOVES,
        "about": "Paints the sky purple every evening.",
    },
    # ------------------------------------------------ 🦂 the dune family
    "dunesnap": {
        "name": "Dunesnap", "type": "rock", "hp": 28, "attack": 34, "defense": 33, "speed": 27,
        "catch": 0.65, "lands": ["desert"], "when": "any", "moves": DUNE_MOVES,
        "evolves": {"into": "scorchclaw", "level": 24},
        "about": "Claps its claws when it is happy.",
    },
    "scorchclaw": {
        "name": "Scorchclaw", "type": "fire", "hp": 42, "attack": 49, "defense": 46, "speed": 33,
        "catch": 0.25, "lands": ["volcano"], "when": "any", "moves": DUNE_MOVES,
        "about": "Takes baths in lava. Says it is a bit chilly.",
    },
    # ------------------------------------------------ 🌟 the legend
    "aurorix": {
        "name": "Aurorix", "type": "star", "hp": 58, "attack": 52, "defense": 50, "speed": 52,
        "catch": 0.0, "lands": [], "when": "any",
        "moves": {1: "star_beam", 10: "nap", 20: "frost_bite", 30: "flame_dash"},
        "about": "The Star Dragon. It dreamed the whole island.",
    },
}

STARTERS = ["sproutle", "cindpup", "drizzlet"]

# 80 more families are built in families.py. Look there to invent your own!
add_families(CRITTERS)
