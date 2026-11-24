"""
recipes.py -- every ITEM, every piece of GEAR and every RECIPE.
================================================================

🧒 KID ZONE: you are ALLOWED to change this file!

A *dictionary* is a list of  key: value  pairs inside { curly braces }.
Look it up by its key, like a real dictionary:

    ITEMS["berry"]["food"]          -->  12
    GEAR["spear"]["hit"]            -->  16
    RECIPES["spear"]["cost"]        -->  {"log": 3, "stone": 1}

Try it:
  * Make berries fill more hunger  (change "food": 12 to "food": 40).
  * Make the spear super strong    (change "hit": 16 to "hit": 99).
  * Invent a NEW recipe: copy one of the recipes below, give it a new
    name, and change what it costs. It shows up at the workbench!
"""

# ---------------------------------------------------------------
# Every item in the game.
#   "name"  -- the words shown on screen
#   "food"  -- how much hunger it fills (0 = you can't eat it)
#   "heal"  -- how much health it gives back when eaten
#   "fuel"  -- seconds of fire it gives (0 = it doesn't burn)
# ---------------------------------------------------------------
ITEMS = {
    # stuff you gather
    "log":         {"name": "Log",          "food": 0,  "heal": 0,  "fuel": 25},
    "stone":       {"name": "Stone",        "food": 0,  "heal": 0,  "fuel": 0},
    "scrap":       {"name": "Scrap Metal",  "food": 0,  "heal": 0,  "fuel": 0},
    "coal":        {"name": "Coal",         "food": 0,  "heal": 0,  "fuel": 60},
    "iron_ore":    {"name": "Iron Ore",     "food": 0,  "heal": 0,  "fuel": 0},
    "iron":        {"name": "Iron Bar",     "food": 0,  "heal": 0,  "fuel": 0},
    "crystal":     {"name": "Frost Crystal", "food": 0, "heal": 0,  "fuel": 0},
    "fur":         {"name": "Soft Fur",     "food": 0,  "heal": 0,  "fuel": 0},
    "pelt":        {"name": "Thick Pelt",   "food": 0,  "heal": 0,  "fuel": 0},
    "arrow":       {"name": "Arrow",        "food": 0,  "heal": 0,  "fuel": 0},
    # food
    "berry":       {"name": "Berry",        "food": 12, "heal": 2,  "fuel": 0},
    "mushroom":    {"name": "Bog Mushroom", "food": 10, "heal": 6,  "fuel": 0},
    "raw_meat":    {"name": "Raw Meat",     "food": 8,  "heal": -5, "fuel": 0},
    "cooked_meat": {"name": "Cooked Meat",  "food": 35, "heal": 10, "fuel": 0},
    "stew":        {"name": "Forest Stew",  "food": 60, "heal": 30, "fuel": 0},
    "bandage":     {"name": "Bandage",      "food": 0,  "heal": 40, "fuel": 0},
    # gear (see GEAR below for what each one does)
    "stone_axe":   {"name": "Stone Axe",    "food": 0,  "heal": 0,  "fuel": 0},
    "iron_axe":    {"name": "Iron Axe",     "food": 0,  "heal": 0,  "fuel": 0},
    "spear":       {"name": "Spear",        "food": 0,  "heal": 0,  "fuel": 0},
    "bow":         {"name": "Hunting Bow",  "food": 0,  "heal": 0,  "fuel": 0},
    "iron_sword":  {"name": "Iron Sword",   "food": 0,  "heal": 0,  "fuel": 0},
    "crystal_blade": {"name": "Crystal Blade", "food": 0, "heal": 0, "fuel": 0},
    "torch":       {"name": "Torch",        "food": 0,  "heal": 0,  "fuel": 0},
    "lantern":     {"name": "Lantern",      "food": 0,  "heal": 0,  "fuel": 0},
    "crystal_lantern": {"name": "Crystal Lantern", "food": 0, "heal": 0, "fuel": 0},
    "fur_hat":     {"name": "Fur Hat",      "food": 0,  "heal": 0,  "fuel": 0},
    "iron_helmet": {"name": "Iron Helmet",  "food": 0,  "heal": 0,  "fuel": 0},
    "warm_coat":   {"name": "Warm Coat",    "food": 0,  "heal": 0,  "fuel": 0},
    "leather_armor": {"name": "Pelt Armor", "food": 0,  "heal": 0,  "fuel": 0},
    "iron_armor":  {"name": "Iron Armor",   "food": 0,  "heal": 0,  "fuel": 0},
    "swamp_boots": {"name": "Swamp Boots",  "food": 0,  "heal": 0,  "fuel": 0},
    "swift_boots": {"name": "Swift Boots",  "food": 0,  "heal": 0,  "fuel": 0},
    "small_sack":  {"name": "Small Sack",   "food": 0,  "heal": 0,  "fuel": 0},
    "big_pack":    {"name": "Big Pack",     "food": 0,  "heal": 0,  "fuel": 0},
}

# ---------------------------------------------------------------
# GEAR: things you WEAR or HOLD.  Each piece goes in one "slot":
#
#   head, body, feet  -- clothes
#   weapon            -- for hitting creatures
#   tool              -- for chopping trees and smashing rocks
#   light             -- carries light with you in the dark
#   pack              -- gives your bag extra slots
#
# The numbers are bonuses:
#   "hit"    damage to creatures        "chop"   damage to trees & rocks
#   "armor"  blocks damage              "warmth" blocks the cold
#   "speed"  walk faster (or slower!)   "light"  how far you light the dark
#   "slots"  extra bag space            "mud_proof" 1 = mud doesn't slow you
#   "ranged" 1 = shoots arrows
# ---------------------------------------------------------------
GEAR_SLOTS = ["head", "body", "feet", "weapon", "tool", "light", "pack"]

BARE_HANDS = {"hit": 4, "chop": 1}

GEAR = {
    # tools
    "stone_axe":   {"slot": "tool",   "chop": 3},
    "iron_axe":    {"slot": "tool",   "chop": 6},
    # weapons
    "spear":       {"slot": "weapon", "hit": 16},
    "bow":         {"slot": "weapon", "hit": 6, "ranged": 1},
    "iron_sword":  {"slot": "weapon", "hit": 26},
    "crystal_blade": {"slot": "weapon", "hit": 40, "light": 70},
    # lights
    "torch":       {"slot": "light",  "light": 110},
    "lantern":     {"slot": "light",  "light": 170},
    "crystal_lantern": {"slot": "light", "light": 240, "warmth": 1},
    # clothes
    "fur_hat":     {"slot": "head",   "warmth": 1},
    "iron_helmet": {"slot": "head",   "armor": 2},
    "warm_coat":   {"slot": "body",   "warmth": 2},
    "leather_armor": {"slot": "body", "armor": 3, "warmth": 1},
    "iron_armor":  {"slot": "body",   "armor": 5, "speed": -15},
    "swamp_boots": {"slot": "feet",   "mud_proof": 1},
    "swift_boots": {"slot": "feet",   "speed": 40, "mud_proof": 1},
    # packs
    "small_sack":  {"slot": "pack",   "slots": 4},
    "big_pack":    {"slot": "pack",   "slots": 8},
}

ARROW_DAMAGE = 14           # how hard one arrow hits

# ---------------------------------------------------------------
# Workbench recipes.
#   "cost"  -- what you pay
#   "tab"   -- which page of the workbench it's on
#   "makes" -- how many you get (leave it out for 1)
# ---------------------------------------------------------------
CRAFT_TABS = ["Tools", "Weapons", "Clothes", "Gear", "Supplies"]

RECIPES = {
    "stone_axe":   {"tab": "Tools",    "cost": {"log": 2, "stone": 2}},
    "iron_axe":    {"tab": "Tools",    "cost": {"log": 2, "iron": 3}},
    "torch":       {"tab": "Tools",    "cost": {"log": 2, "coal": 1}},
    "lantern":     {"tab": "Tools",    "cost": {"scrap": 3, "coal": 2}},
    "crystal_lantern": {"tab": "Tools", "cost": {"crystal": 3, "iron": 2}},

    "spear":       {"tab": "Weapons",  "cost": {"log": 3, "stone": 1}},
    "bow":         {"tab": "Weapons",  "cost": {"log": 4, "fur": 2}},
    "arrow":       {"tab": "Weapons",  "cost": {"log": 1, "stone": 1}, "makes": 5},
    "iron_sword":  {"tab": "Weapons",  "cost": {"log": 1, "iron": 4}},
    "crystal_blade": {"tab": "Weapons", "cost": {"crystal": 4, "iron": 3}},

    "fur_hat":     {"tab": "Clothes",  "cost": {"fur": 3}},
    "warm_coat":   {"tab": "Clothes",  "cost": {"fur": 4, "pelt": 1}},
    "leather_armor": {"tab": "Clothes", "cost": {"pelt": 4, "log": 2}},
    "iron_helmet": {"tab": "Clothes",  "cost": {"iron": 3}},
    "iron_armor":  {"tab": "Clothes",  "cost": {"iron": 6, "pelt": 2}},
    "swamp_boots": {"tab": "Clothes",  "cost": {"pelt": 2, "log": 2}},
    "swift_boots": {"tab": "Clothes",  "cost": {"pelt": 2, "crystal": 1}},

    "small_sack":  {"tab": "Gear",     "cost": {"fur": 2, "pelt": 1}},
    "big_pack":    {"tab": "Gear",     "cost": {"pelt": 4, "iron": 2}},

    "bandage":     {"tab": "Supplies", "cost": {"fur": 1, "berry": 2}},
    "stew":        {"tab": "Supplies", "cost": {"cooked_meat": 1, "mushroom": 2}},
}

# What the cooking spot on the campfire turns things into.
COOKING = {
    "raw_meat": "cooked_meat",
    "iron_ore": "iron",         # smelt ore into iron bars
    "log": "coal",              # burn a log slowly and you get coal!
}

# ---------------------------------------------------------------
# Campfire upgrades.  FIRE_UPGRADES[0] is the cost to go from level 1
# to level 2, FIRE_UPGRADES[1] is level 2 -> 3, and so on.
# (Lists start counting at 0 -- remember Lesson 10?)
#
# Every upgrade pushes the mist back and opens a NEW part of the map.
# Notice each one needs something from the land the last one opened!
# ---------------------------------------------------------------
FIRE_UPGRADES = [
    {"log": 8, "stone": 5},                     # opens the Pine Forest
    {"log": 12, "stone": 6, "pelt": 2},         # opens the Swamp & Highlands
    {"log": 16, "iron": 4, "mushroom": 4},      # opens the Frozen North
    {"log": 20, "crystal": 5, "iron": 6},       # opens the Ancient Grove
]
