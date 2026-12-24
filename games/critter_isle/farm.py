"""
farm.py -- the VILLAGE LIFE: growing crops, making friends, critter helpers.
============================================================================

🧒 KID ZONE: change CROPS to grow faster or earn more, and FRIENDS to change
who likes what!

Farming: hoe the grass, plant a seed, water it, sleep. A watered crop grows one
step each morning. Then press E to pick it.
"""
from items import ITEMS, PRICES
from settings import TILE
from world import distance

# "days": how many watered mornings until it is ripe
CROPS = {"turnip": {"days": 1}, "carrot": {"days": 2}, "pumpkin": {"days": 3}}

# who: (name, favourite present, {hearts: presents they give you back})
FRIENDS = {
    "shop": ("Shopkeeper", "pumpkin", {3: {"coin": 60}, 6: {"iron_charm": 3}, 10: {"star_charm": 1}}),
    "clinic": ("Farmer", "carrot", {3: {"carrot_seed": 6}, 6: {"pumpkin_seed": 6}, 10: {"star_lamp": 2}}),
    "elder": ("Elder", "berry_pie", {3: {"treat": 2}, 6: {"big_potion": 3}, 10: {"evo_crystal": 1}}),
    "arena": ("Coach", "turnip", {3: {"potion": 4}, 6: {"treat": 3}, 10: {"evo_crystal": 1}}),
}
PRESENTS = ["turnip", "carrot", "pumpkin", "berry", "cactus_fruit", "berry_pie"]
SEED_SHOP = ["turnip_seed", "carrot_seed", "pumpkin_seed", "hoe", "watering_can"]


def is_crop(kind):
    return bool(kind) and kind.endswith("_crop")


class FarmLife:
    """Part of the Game: everything about farming, friends and helpers."""

    def till(self, pos):
        world = self.world
        if (pos is None or world.kind != "island" or not world.in_bounds(*pos)
                or world.ground[pos[1]][pos[0]] != "land" or world.objects.get(pos)):
            self.say("You can only dig empty grass or dirt outside.")
            return
        world.put(pos, {"kind": "soil", "wet": False})
        self.player.act("till", 0.3, pos)
        self.sound.play("dig")

    def water(self, pos):
        thing = self.world.thing_at(pos) if pos else None
        if not thing or not (thing["kind"] == "soil" or is_crop(thing["kind"])):
            self.say("Water the soil or a crop.")
            return
        thing["wet"] = True
        self.sound.play("pour")
        self.poof(*self.world.tile_center(*pos), (110, 180, 240), 8)

    def plant(self, item, pos):
        thing = self.world.thing_at(pos) if pos else None
        if not thing or thing["kind"] != "soil":
            self.say("Plant seeds in dug soil (use the Hoe first).")
            return
        self.player.act("reach", 0.35, pos)
        self.sound.play("plant")
        self.world.put(pos, {"kind": ITEMS[item]["seed"] + "_crop", "age": 0, "wet": thing["wet"]})
        self.take(item)

    def ripe(self, thing):
        return thing["age"] >= CROPS[thing["kind"][:-5]]["days"]

    def use_crop(self, pos, thing):
        """E on a crop: pick it, or water it."""
        crop = thing["kind"][:-5]
        if self.ripe(thing):
            amount = 2 if self.helper() == "leaf" else 1
            self.give(crop, amount)
            self.track("dug", crop, amount)
            self.world.put(pos, {"kind": "soil", "wet": False})
        elif self.holding() == "watering_can":
            self.player.act("water", 0.5, pos)
            self.water(pos)
        else:
            self.say("{} more watered morning(s).".format(CROPS[crop]["days"] - thing["age"]))

    def grow_crops(self):
        """Every morning: watered crops grow one step, and the soil dries."""
        island = self.scenes["island"]
        for pos in island.changed:
            obj = island.objects.get(pos)
            if obj and is_crop(obj["kind"]) and obj["wet"]:
                obj["age"] += 1
            if obj and "wet" in obj:
                obj["wet"] = False

    def farm_help(self):
        """Critters in your squad do chores. Water critters water, rock critters clear rocks."""
        if self.world.kind != "island" or self.in_fight():
            return
        for c in self.squad():
            if not c.awake or c.type not in ("water", "rock"):
                continue
            tx, ty = int(c.x // TILE), int(c.y // TILE)
            near = sorted(((x, y) for x in range(tx - 3, tx + 4) for y in range(ty - 3, ty + 4)),
                          key=lambda p: distance(*p, tx, ty))
            for pos in near:
                thing = self.world.thing_at(pos)
                if not thing:
                    continue
                if c.type == "water" and (thing["kind"] == "soil" or is_crop(thing["kind"])) and not thing["wet"]:
                    self.water(pos)
                    break
                if c.type == "rock" and thing["kind"] == "rock":
                    self.world.break_thing(pos)
                    self.give("stone", 4)
                    break

    # ------------------------------------------------------------ friends
    def hearts(self, who):
        return self.friends.get(who, 0)

    def give_present(self, who, item):
        name, favourite, rewards = FRIENDS[who]
        if self.gave.get(who) == self.day or not self.count(item):
            return
        before = self.hearts(who)
        self.take(item)
        self.gave[who] = self.day
        self.friends[who] = before + (2 if item == favourite else 1)
        self.say("{}: {}".format(name, "My favourite! Thank you!" if item == favourite else "How kind! Thank you."), "good")
        for need, presents in rewards.items():
            if before < need <= self.hearts(who):
                for gift, amount in presents.items():
                    self.give(gift, amount, quiet=True)
                self.say("{} gives you: {}".format(name, ", ".join(
                    "{} {}".format(n, ITEMS[i]["name"]) for i, n in presents.items())), "gold")

    def present_choices(self, who):
        name, favourite, _ = FRIENDS[who]
        done = self.gave.get(who) == self.day
        lines = ["Hearts with {}: {}".format(name, self.hearts(who)), "They love: " + ITEMS[favourite]["name"],
                 "One present a day.", "Come back tomorrow!" if done else ""]

        def give(item):
            self.give_present(who, item)
            self.close_menus()
        choices = [{"label": ITEMS[i]["name"], "icon": i, "note": str(self.count(i)), "on": not done, "lines": lines,
                    "do": lambda i=i: give(i)} for i in PRESENTS if self.count(i)]
        return choices or [{"label": "Nothing to give yet", "lines": lines, "do": self.back}]

    def seed_choices(self):
        def buy(item):
            self.take("coin", PRICES[item])
            self.give(item, quiet=True)
            self.painter.notice = "You bought {}!".format(ITEMS[item]["name"])
        return [{"label": ITEMS[i]["name"], "icon": i, "note": "{} coins".format(PRICES[i]),
                 "on": self.count("coin") >= PRICES[i],
                 "lines": ["You have {} coins.".format(self.count("coin")), "You have {} of these.".format(self.count(i))],
                 "do": lambda i=i: buy(i)} for i in SEED_SHOP]

    def visit(self, who, label, action):
        """The menu when you talk to somebody."""
        name = FRIENDS[who][0]
        self.open_menu("{}  ({} hearts)".format(name, self.hearts(who)), lambda: [
            {"label": label, "do": action},
            {"label": "Give a present", "do": lambda: self.open_menu("Give what?", lambda: self.present_choices(who))},
            {"label": "Goodbye!", "do": self.close_menus}], side=False)
