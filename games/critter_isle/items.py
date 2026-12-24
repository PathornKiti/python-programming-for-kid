"""
items.py -- every ITEM, every RECIPE and every THING you can break or build.
============================================================================

🧒 KID ZONE: you are ALLOWED to change this file!

Try:
  * Make berries fill you up more:      "food": 14  -->  "food": 50
  * Make charms cheaper in RECIPES
  * Make trees give 20 wood:            see "oak" in THINGS
"""

# ---------------------------------------------------------------
# ITEMS.  What an item can do:
#   "food"   fills your tummy           "care"  heals a critter by this part (0.5 = half)
#   "charm"  catches critters (bigger number = catches better)
#   "place"  builds this THING          "tier"  how strong a pickaxe is
#   "xp"     gives your first critter this much XP (times its level)
#   "wakes"  wakes up all fainted critters
# ---------------------------------------------------------------
ITEMS = {
    # stuff you gather
    "coin":          {"name": "Coin"},
    "wood":          {"name": "Wood"},
    "stone":         {"name": "Stone"},
    "fiber":         {"name": "Grass Fiber"},
    "coal":          {"name": "Coal"},
    "iron_ore":      {"name": "Iron Ore"},
    "iron":          {"name": "Iron Bar"},
    "crystal":       {"name": "Crystal"},
    "star_ore":      {"name": "Star Ore"},
    "fluff":         {"name": "Fluff"},
    "spirit_dust":   {"name": "Spirit Dust"},
    # things you use
    "charm":         {"name": "Leaf Charm",     "charm": 1.0},
    "iron_charm":    {"name": "Iron Charm",     "charm": 1.7},
    "star_charm":    {"name": "Star Charm",     "charm": 3.0},
    "berry":         {"name": "Berry",          "food": 14},
    "cactus_fruit":  {"name": "Cactus Fruit",   "food": 20},
    "berry_pie":     {"name": "Berry Pie",      "food": 60},
    "potion":        {"name": "Potion",         "care": 0.5},
    "big_potion":    {"name": "Big Potion",     "care": 1.0},
    "wake_tea":      {"name": "Wake-Up Tea",    "wakes": True},
    "treat":         {"name": "Critter Treat",  "xp": 6},
    "evo_crystal":   {"name": "Evo Crystal"},
    # things you build
    "workbench":     {"name": "Workbench",      "place": "workbench"},
    "furnace":       {"name": "Furnace",        "place": "furnace"},
    "nest":          {"name": "Healing Nest",   "place": "nest"},
    "bed":           {"name": "Bed",            "place": "bed"},
    "planter":       {"name": "Berry Planter",  "place": "planter"},
    "torch":         {"name": "Torch",          "place": "torch"},
    "star_lamp":     {"name": "Star Lamp",      "place": "star_lamp"},
    "cabin":         {"name": "Cabin",          "place": "cabin"},
    "wood_wall":     {"name": "Wood Wall",      "place": "wood_wall"},
    "stone_wall":    {"name": "Stone Wall",     "place": "stone_wall"},
    "gate":          {"name": "Gate",           "place": "gate"},
    "wood_floor":    {"name": "Wood Floor",     "place": "wood_floor"},
    # the farm (see farm.py)
    "hoe":           {"name": "Hoe",            "tool": "till"},
    "watering_can":  {"name": "Watering Can",   "tool": "water"},
    "turnip_seed":   {"name": "Turnip Seeds",   "seed": "turnip"},
    "carrot_seed":   {"name": "Carrot Seeds",   "seed": "carrot"},
    "pumpkin_seed":  {"name": "Pumpkin Seeds",  "seed": "pumpkin"},
    "turnip":        {"name": "Turnip",         "food": 18},
    "carrot":        {"name": "Carrot",         "food": 24},
    "pumpkin":       {"name": "Pumpkin",        "food": 45},
    # things that work just by owning them
    "wood_pick":     {"name": "Wood Pickaxe",    "tier": 1},
    "stone_pick":    {"name": "Stone Pickaxe",   "tier": 2},
    "iron_pick":     {"name": "Iron Pickaxe",    "tier": 3},
    "crystal_pick":  {"name": "Crystal Pickaxe", "tier": 4},
    "warm_coat":     {"name": "Warm Coat"},
    "lava_boots":    {"name": "Lava Boots"},
    "iron_armor":    {"name": "Iron Armor"},
}

ABOUT = {
    "hoe": "Press E to dig soil for planting.",
    "watering_can": "Press E to water soil and crops. Water every day!",
    "turnip_seed": "Plant in dug soil. Ripe after 1 watered morning.",
    "carrot_seed": "Plant in dug soil. Ripe after 2 watered mornings.",
    "pumpkin_seed": "Plant in dug soil. Ripe after 3 watered mornings.",
    "turnip": "Eat it, sell it, or give it to a friend.",
    "carrot": "Eat it, sell it, or give it to a friend.",
    "pumpkin": "Very filling, and worth a lot of coins.",
    "charm": "Throw it with Q to catch a critter. Dizzy critters are easiest!",
    "iron_charm": "Catches much better than a Leaf Charm.",
    "star_charm": "The best charm there is.",
    "potion": "Heals your most hurt critter by half.",
    "big_potion": "Heals your most hurt critter all the way.",
    "wake_tea": "Wakes up every fainted critter right away.",
    "treat": "XP for the first critter in your team.",
    "evo_crystal": "Some critters need this for their final evolution.",
    "workbench": "Stand near it to craft better things.",
    "furnace": "Stand near it to melt iron and bake pies.",
    "nest": "Press E on it to heal the whole team.",
    "bed": "Sleep through the night. You also wake up here if you faint.",
    "planter": "Grows berries forever. Press E when they are ripe.",
    "cabin": "Your own house! Walk in and decorate it. Needs a 3 x 2 space.",
    "coin": "Spend them at the Shop. Critters and chests have lots.",
    "torch": "Light! Wild critters stay away from it.",
    "star_lamp": "A big, bright light.",
    "wood_wall": "Build a house! Walls stop wild critters and their shots.",
    "stone_wall": "Stronger and prettier than wood.",
    "gate": "You and your team can walk through. Wild critters can't.",
    "wood_floor": "A floor for your house, or a bridge over water!",
    "wood_pick": "Breaks rocks, stone and coal.",
    "stone_pick": "Strong enough for iron.",
    "iron_pick": "Strong enough for crystals.",
    "crystal_pick": "Strong enough for star ore.",
    "warm_coat": "Keeps you warm in the Snowy Peaks.",
    "lava_boots": "Keeps you safe in the Volcano.",
    "iron_armor": "You only take half damage.",
    "berry_pie": "Fills you right up.",
}

# ---------------------------------------------------------------
# RECIPES.  "at": where you must stand ("hand" = anywhere).
# "makes": how many you get (1 if it isn't there).
# ---------------------------------------------------------------
RECIPES = {
    "workbench":    {"at": "hand",      "cost": {"wood": 6}},
    "charm":        {"at": "hand",      "cost": {"fiber": 2, "berry": 1}, "makes": 2},
    "potion":       {"at": "hand",      "cost": {"berry": 2, "fiber": 1}},
    "torch":        {"at": "hand",      "cost": {"wood": 1, "coal": 1}, "makes": 3},
    "nest":         {"at": "hand",      "cost": {"fiber": 6, "wood": 4}},
    "wood_wall":    {"at": "hand",      "cost": {"wood": 2}, "makes": 2},
    "wood_floor":   {"at": "hand",      "cost": {"wood": 1}, "makes": 2},

    "wood_pick":    {"at": "workbench", "cost": {"wood": 5}},
    "stone_pick":   {"at": "workbench", "cost": {"wood": 3, "stone": 6}},
    "iron_pick":    {"at": "workbench", "cost": {"wood": 3, "iron": 4}},
    "crystal_pick": {"at": "workbench", "cost": {"iron": 3, "crystal": 5}},
    "furnace":      {"at": "workbench", "cost": {"stone": 10}},
    "bed":          {"at": "workbench", "cost": {"wood": 6, "fluff": 4}},
    "planter":      {"at": "workbench", "cost": {"wood": 4, "berry": 3}},
    "cabin":        {"at": "workbench", "cost": {"wood": 20, "stone": 10}},
    "gate":         {"at": "workbench", "cost": {"wood": 4}},
    "stone_wall":   {"at": "workbench", "cost": {"stone": 2}, "makes": 2},
    "star_lamp":    {"at": "workbench", "cost": {"crystal": 1, "coal": 1}},
    "treat":        {"at": "workbench", "cost": {"berry": 5, "fluff": 6}},
    "wake_tea":     {"at": "workbench", "cost": {"berry": 2, "spirit_dust": 1}},
    "warm_coat":    {"at": "workbench", "cost": {"fluff": 12, "fiber": 6}},
    "iron_charm":   {"at": "workbench", "cost": {"charm": 1, "iron": 1}},
    "star_charm":   {"at": "workbench", "cost": {"iron_charm": 1, "star_ore": 1}},
    "iron_armor":   {"at": "workbench", "cost": {"iron": 8, "fluff": 4}},
    "lava_boots":   {"at": "workbench", "cost": {"iron": 4, "crystal": 2, "spirit_dust": 3}},
    "evo_crystal":  {"at": "workbench", "cost": {"crystal": 3, "spirit_dust": 4}},

    "hoe":          {"at": "hand",      "cost": {"wood": 3}},
    "watering_can": {"at": "hand",      "cost": {"wood": 4}},
    "turnip_seed":  {"at": "hand",      "cost": {"fiber": 2}},
    "carrot_seed":  {"at": "hand",      "cost": {"turnip": 1}, "makes": 2},
    "pumpkin_seed": {"at": "hand",      "cost": {"carrot": 1}, "makes": 2},

    "iron":         {"at": "furnace",   "cost": {"iron_ore": 1, "coal": 1}},
    "berry_pie":    {"at": "furnace",   "cost": {"berry": 4}},
    "big_potion":   {"at": "furnace",   "cost": {"potion": 1, "cactus_fruit": 1}},
}

# ---------------------------------------------------------------
# THINGS that stand on the ground.
#   "hp"      how many hits it takes      "tier"   which pickaxe you need (0 = hands)
#   "drops"   what you get                "solid"  True = you can't walk through
#   "regrow"  True = it grows back        "light"  how far it shines (pixels)
# ---------------------------------------------------------------
THINGS = {
    # nature
    "oak":          {"hp": 5,  "tier": 0, "drops": {"wood": 3}, "solid": True, "regrow": True},
    "pine":         {"hp": 6,  "tier": 0, "drops": {"wood": 4}, "solid": True, "regrow": True},
    "palm":         {"hp": 5,  "tier": 0, "drops": {"wood": 3}, "solid": True, "regrow": True},
    "snow_pine":    {"hp": 6,  "tier": 0, "drops": {"wood": 4}, "solid": True, "regrow": True},
    "burnt_tree":   {"hp": 4,  "tier": 0, "drops": {"wood": 2, "coal": 1}, "solid": True, "regrow": True},
    "bush":         {"hp": 1,  "tier": 0, "drops": {"berry": 3}, "solid": False, "regrow": True},
    "tall_grass":   {"hp": 1,  "tier": 0, "drops": {"fiber": 2}, "solid": False, "regrow": True},
    "cactus":       {"hp": 4,  "tier": 0, "drops": {"cactus_fruit": 2, "fiber": 1}, "solid": True, "regrow": True},
    "rock":         {"hp": 6,  "tier": 1, "drops": {"stone": 4}, "solid": True, "regrow": True},
    "stone_block":  {"hp": 5,  "tier": 1, "drops": {"stone": 1}, "solid": True},
    "coal_block":   {"hp": 7,  "tier": 1, "drops": {"coal": 2}, "solid": True},
    "iron_block":   {"hp": 10, "tier": 2, "drops": {"iron_ore": 2}, "solid": True},
    "crystal_block": {"hp": 14, "tier": 3, "drops": {"crystal": 2}, "solid": True},
    "star_block":   {"hp": 20, "tier": 4, "drops": {"star_ore": 1}, "solid": True},
    # the farm
    "soil":         {"solid": False},
    "turnip_crop":  {"tier": 0, "drops": {"turnip": 1}, "solid": False},
    "carrot_crop":  {"tier": 0, "drops": {"carrot": 1}, "solid": False},
    "pumpkin_crop": {"tier": 0, "drops": {"pumpkin": 1}, "solid": False},
    # things you build (you get the item back when you break it)
    "workbench":    {"hp": 4, "tier": 0, "drops": {"workbench": 1}, "solid": True},
    "furnace":      {"hp": 4, "tier": 0, "drops": {"furnace": 1}, "solid": True, "light": 80},
    "nest":         {"hp": 3, "tier": 0, "drops": {"nest": 1}, "solid": False},
    "bed":          {"hp": 4, "tier": 0, "drops": {"bed": 1}, "solid": True},
    "planter":      {"hp": 3, "tier": 0, "drops": {"planter": 1}, "solid": True},
    "torch":        {"hp": 1, "tier": 0, "drops": {"torch": 1}, "solid": False, "light": 150},
    "star_lamp":    {"hp": 2, "tier": 0, "drops": {"star_lamp": 1}, "solid": True, "light": 230},
    "wood_wall":    {"hp": 4, "tier": 0, "drops": {"wood_wall": 1}, "solid": True},
    "stone_wall":   {"hp": 6, "tier": 0, "drops": {"stone_wall": 1}, "solid": True},
    "gate":         {"hp": 4, "tier": 0, "drops": {"gate": 1}, "solid": False},
    "wood_floor":   {"hp": 2, "tier": 0, "drops": {"wood_floor": 1}, "solid": False},
    # special places (nobody can break these)
    "shrine":       {"solid": True, "light": 110},
    "star_gate":    {"solid": True, "light": 140},
    "shop_door":    {"solid": True, "light": 120},
    "clinic_door":  {"solid": True, "light": 120},
    "elder_door":   {"solid": True, "light": 120},
    "arena_door":   {"solid": True, "light": 120},
    "cabin":        {"solid": True, "light": 120},
    "cave":         {"solid": True, "light": 70},
    "wall_part":    {"solid": True},          # the invisible rest of a building
    "house_wall":   {"solid": True},
    "door_mat":     {"solid": False},
    "counter":      {"solid": True},
    "person":       {"solid": True},
    "shelf":        {"solid": True},
    "cave_wall":    {"solid": True},
    "stairs_up":    {"solid": False, "light": 90},
    "stairs_down":  {"solid": False, "light": 90},
    "portal":       {"solid": False, "light": 120},
    "totem":        {"solid": True, "light": 120},
    "glow_crystal": {"solid": True, "light": 130},
    "chest":        {"solid": True},
    "chest_open":   {"solid": True},
}

# ---------------------------------------------------------------
# The village SHOP: what things cost. You can sell things for half.
# ---------------------------------------------------------------
PRICES = {
    "charm": 8, "iron_charm": 30, "star_charm": 160, "potion": 10, "big_potion": 35, "wake_tea": 25,
    "treat": 80, "evo_crystal": 250, "berry": 3, "berry_pie": 14, "torch": 3,
    "wood": 2, "stone": 2, "fiber": 2, "coal": 5, "iron": 16, "crystal": 50, "fluff": 6, "spirit_dust": 24,
    "star_ore": 90, "cactus_fruit": 6,
    "turnip_seed": 4, "carrot_seed": 10, "pumpkin_seed": 20, "hoe": 10, "watering_can": 12,
    "turnip": 24, "carrot": 56, "pumpkin": 130,
}

MINING_POWER = [1, 2, 3, 5, 8]          # hands, wood, stone, iron, crystal
TRAINER_HIT = [4, 7, 12, 20, 32]        # how hard YOU bonk a critter with each
