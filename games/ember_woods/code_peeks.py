"""
code_peeks.py -- the little "how does this work?" cards.

Press C in the game and a card pops up showing the Python that runs
whatever is closest to you. These are trimmed-down copies of the real
code -- find the full version in the file named on each card!
"""

PEEKS = {
    "campfire": {
        "title": "The campfire burns fuel",
        "file": "game.py  ->  update_fire()",
        "concept": "variables + if",
        "code": [
            "fire_fuel = fire_fuel - FIRE_BURN_PER_SECOND * dt",
            "",
            "if fire_fuel <= 0:",
            "    fire_fuel = 0",
            "    say(\"The fire went out!\")",
        ],
    },
    "workbench": {
        "title": "Crafting checks a dictionary",
        "file": "entities.py  ->  can_afford()",
        "concept": "dictionaries + loops",
        "code": [
            "cost = RECIPES[\"spear\"]   # {\"log\": 3, \"stone\": 1}",
            "",
            "for item, amount in cost.items():",
            "    if inventory[item] < amount:",
            "        return False   # not enough!",
            "return True",
        ],
    },
    "tree": {
        "title": "Chopping a tree",
        "file": "game.py  ->  hit_object()",
        "concept": "subtracting + if",
        "code": [
            "damage = TOOLS[tool][\"chop\"]   # axes chop harder",
            "tree[\"hp\"] = tree[\"hp\"] - damage",
            "",
            "if tree[\"hp\"] <= 0:",
            "    give(\"log\", random.randint(2, 3))",
        ],
    },
    "wolf": {
        "title": "How a wolf makes decisions",
        "file": "entities.py  ->  Wolf.update()",
        "concept": "if / elif / else",
        "code": [
            "if is_day():",
            "    run_away()",
            "elif wolf_is_in_fire_light:",
            "    run_away()        # wolves fear fire!",
            "elif player_is_in_fire_light:",
            "    wander()",
            "else:",
            "    chase(player)",
        ],
    },
    "wisp": {
        "title": "Only light beats a gloom wisp",
        "file": "entities.py  ->  Wisp",
        "concept": "classes + return values",
        "code": [
            "class Wisp(Creature):",
            "    def take_hit(self, damage):",
            "        return False   # weapons pass through!",
            "",
            "    # ...but standing in light makes it fade",
        ],
    },
    "hunger": {
        "title": "Your tummy is a number",
        "file": "entities.py  ->  Player.update()",
        "concept": "variables + comparisons",
        "code": [
            "hunger = hunger - HUNGER_PER_SECOND * dt",
            "",
            "if hunger <= 0:",
            "    health = health - STARVING_DAMAGE * dt",
            "elif hunger > 60:",
            "    health = health + REGEN_PER_SECOND * dt",
        ],
    },
    "save": {
        "title": "Saving = a dictionary in a file",
        "file": "save_system.py  ->  save_game()",
        "concept": "dictionaries + files",
        "code": [
            "data = {\"player\": {...}, \"fire\": {...}, ...}",
            "",
            "with open(\"saves/slot_1.json\", \"w\") as f:",
            "    json.dump(data, f)",
        ],
    },
    "boar": {
        "title": "A boar minds its own business...",
        "file": "entities.py  ->  Creature.defensive()",
        "concept": "if / else + a timer variable",
        "code": [
            "if self.angry > 0:      # you hit me!",
            "    chase(player)",
            "    bite(player)",
            "else:",
            "    wander()",
        ],
    },
    "gear": {
        "title": "Your gear is a dictionary of slots",
        "file": "entities.py  ->  Player.stat()",
        "concept": "dictionaries + adding in a loop",
        "code": [
            "equipment = {\"head\": \"fur_hat\", \"body\": \"warm_coat\"}",
            "",
            "total = 0",
            "for item in equipment.values():",
            "    total = total + GEAR[item].get(\"warmth\", 0)",
            "return total     # 1 + 2 = 3 warmth!",
        ],
    },
    "mist": {
        "title": "The mist is just a comparison",
        "file": "world.py  ->  is_misty()",
        "concept": "comparisons (>)",
        "code": [
            "def is_misty(tx, ty):",
            "    return ring[ty][tx] > unlocked_ring",
            "",
            "# upgrading the campfire does:",
            "unlocked_ring = fire_level - 1",
        ],
    },
    "cold": {
        "title": "How cold are you?",
        "file": "game.py  ->  cold_rate()",
        "concept": "if + math with variables",
        "code": [
            "rate = 0",
            "if is_night and not in_light:",
            "    rate = rate + 1",
            "if biome[\"cold\"] and not near_fire:",
            "    rate = rate + 0.6",
            "return COLD_DAMAGE * rate * (1 - warmth * 0.25)",
        ],
    },
    "scout": {
        "title": "Rescuing a scout",
        "file": "game.py  ->  update_scouts()",
        "concept": "if + changing a dictionary",
        "code": [
            "if distance(scout, player) > 36:",
            "    walk_towards(player)       # follow me!",
            "",
            "if in_firelight(scout):",
            "    scouts[\"pip\"] = \"rescued\"",
            "# fewer scouts lost = shorter nights:",
            "night = NIGHT_LENGTH * (1 - 0.15 * rescued)",
        ],
    },
}
