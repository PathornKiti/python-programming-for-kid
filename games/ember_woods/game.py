"""
game.py -- the heart of Ember Woods: the game loop, screens and drawing.
=========================================================================

Every game is ONE big loop that runs about 60 times a second:

    while running:
        handle_events()   # what keys did the player press?
        update(dt)        # move everything a tiny bit
        draw()            # paint the new picture

`dt` is how many seconds passed since the last loop (about 0.016).
Multiplying speeds by dt keeps the game the same speed on any computer.

The game is always in one STATE ("title", "play", "pause", ...).  The
state is just a string variable, and if / elif picks what to do with it.
"""
import math
import random
import sys

import pygame

import save_system
import settings
from bestiary import BESTIARY
from biomes import BIOMES, MAP_COLOURS
from code_peeks import PEEKS
from entities import Creature, Player, distance
from lighting import Lighting
from scouts import SCOUTS
from recipes import ARROW_DAMAGE, COOKING, CRAFT_TABS, FIRE_UPGRADES, GEAR, GEAR_SLOTS, ITEMS, RECIPES
from settings import SCREEN_HEIGHT, SCREEN_WIDTH, TILE
from sprites import SpriteBank
from world import NEEDS_CHOP, World

WHITE = (245, 240, 230)
CREAM = (255, 236, 196)
DIM = (170, 160, 150)
GOOD = (140, 230, 130)
BAD = (240, 110, 100)
GOLD = (255, 210, 90)
PURPLE = (190, 160, 255)
PANEL = (52, 36, 30)
PANEL_EDGE = (124, 84, 52)
PANEL_LIGHT = (86, 60, 44)

HOTBAR_KEYS = [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6,
               pygame.K_7, pygame.K_8, pygame.K_9, pygame.K_0, pygame.K_MINUS, pygame.K_EQUALS]
HOTBAR_LABELS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "="]
STAT_WORDS = {"hit": "damage", "chop": "chop", "armor": "armor", "warmth": "warmth",
              "speed": "speed", "light": "light", "slots": "bag slots"}
TOOL_FOR_CHOP = {3: "a Stone Axe", 6: "an Iron Axe"}


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Ember Woods")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 19)
        self.big_font = pygame.font.Font(None, 44)
        self.title_font = pygame.font.Font(None, 96)
        self.code_font = pygame.font.SysFont("menlo,consolas,couriernew,monospace", 16)
        self.sprites = SpriteBank(BIOMES, SCOUTS)
        self.lighting = Lighting((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.shadow = pygame.Surface((22, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(self.shadow, (0, 0, 0, 70), self.shadow.get_rect())
        self.big_shadow = pygame.transform.scale(self.shadow, (50, 14))
        self.tint = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)

        self.time = 0.0                 # seconds since the program started (for animations)
        self.state = "title"
        self.choices = []               # the list menu currently on screen
        self.choice_index = 0
        self.choice_rects = []
        self.tab_rects = []
        self.craft_tab = 0
        self.slot_mode = "new"
        self.pending_slot = None
        self.notice = ""
        self.slot = None
        self.world = None
        self.map_image = None
        self.go_to_title()

    # ================================================================ starting / saving
    def new_game(self, slot):
        self.slot = slot
        self.world = World(random.randrange(1, 10 ** 9))
        fx, fy = self.world.fire_pos
        self.player = Player(fx, fy + 48)
        self.fire_fuel = settings.FIRE_START_FUEL
        self.fire_level = 1
        self.day = 1
        self.is_night = False
        self.phase_time = 0.0
        self.nights_survived = 0
        self.won = False
        self.scouts = {name: "caged" for name in SCOUTS}     # "caged", "following" or "rescued"
        self._reset_session()
        self.say("Welcome to Ember Woods, {}!".format(settings.PLAYER_NAME), GOLD)
        self.say("Chop trees with SPACE. Feed the campfire with E.", CREAM)
        self.say("Upgrade the fire to push back the mist and explore further.", CREAM)
        self.say("Four lost scouts are trapped out there. Rescue them!", GOLD)
        self.say("Press C near anything to peek at its Python code!", CREAM)
        self.save()
        self.state = "play"

    def _reset_session(self):
        """Things that are NOT saved -- they're rebuilt every time you play."""
        self.world.unlocked_ring = self.fire_level - 1
        self.creatures = []
        self.ground_items = []
        self.arrows = []
        self.particles = []
        self.ambient = []
        self.snow = []
        self.floaters = []
        self.messages = []
        self.shakes = {}
        self.low_fuel_warned = False
        self.menu_builder = None
        self.spawn_timer = 0.0
        self.regrow_timer = 0.0
        self.banner = ("", 0.0)
        self.current_biome = None
        self.howling = self.is_night and self.day % settings.HOWLING_MOON_EVERY == 0
        self.guard_spawned = {}         # cage -> when its guards last appeared
        # Scouts who are following you walk behind you: name -> [x, y]
        self.followers = {name: [self.player.x + 20, self.player.y]
                          for name, state in self.scouts.items() if state == "following"}

    def save_data(self):
        """Everything worth remembering, packed into one dictionary."""
        return {
            "seed": self.world.seed,
            "world": self.world.to_dict(),
            "player": self.player.to_dict(),
            "fire": {"fuel": self.fire_fuel, "level": self.fire_level},
            "clock": {"day": self.day, "is_night": self.is_night, "phase_time": self.phase_time,
                      "nights_survived": self.nights_survived, "won": self.won},
            "ground_items": self.ground_items,
            "scouts": self.scouts,
        }

    def save(self):
        if save_system.save_game(self.slot, self.save_data()):
            self.say("Game saved to slot {}.".format(self.slot), GOOD)
        else:
            self.say("Couldn't save the game!", BAD)

    def load(self, slot):
        data = save_system.load_game(slot)
        if data is None:
            return False
        self.slot = slot
        self.world = World(data["seed"])            # same seed = same forest...
        self.world.load_dict(data["world"])         # ...then put back what changed
        self.player = Player(0, 0)
        self.player.load_dict(data["player"])
        self.fire_fuel = data["fire"]["fuel"]
        self.fire_level = data["fire"]["level"]
        clock = data["clock"]
        self.day = clock["day"]
        self.is_night = clock["is_night"]
        self.phase_time = clock["phase_time"]
        self.nights_survived = clock["nights_survived"]
        self.won = clock.get("won", False)
        self.scouts = data.get("scouts", {name: "caged" for name in SCOUTS})
        self._reset_session()
        self.ground_items = data.get("ground_items", [])
        if self.is_night:
            self.start_night_wave()
        self.say("Welcome back! Loaded slot {}.".format(slot), GOOD)
        self.state = "play"
        return True

    # ================================================================ little helpers
    def say(self, text, colour=WHITE):
        self.messages.append([text, colour, 5.0])
        self.messages = self.messages[-5:]

    def show_banner(self, text):
        self.banner = (text, 3.0)

    def float_text(self, text, x, y, colour=WHITE):
        stacked = sum(1 for f in self.floaters if f[3] > 0.8)   # don't pile on top of each other
        self.floaters.append([text, x, y - stacked * 18, 1.2, colour])

    def burst(self, x, y, colour, count=6):
        for _ in range(count):
            self.particles.append([x, y, random.uniform(-60, 60), random.uniform(-90, -20),
                                   random.uniform(0.3, 0.6), colour])

    def give(self, item, amount=1):
        if self.player.add(item, amount):
            self.float_text("+{} {}".format(amount, ITEMS[item]["name"]),
                            self.player.x, self.player.y - 40, CREAM)
        else:
            for _ in range(amount):
                self.drop_item(item, self.player.x, self.player.y)
            self.say("Your bag is full! Items dropped on the ground.", BAD)

    def drop_item(self, item, x, y):
        self.ground_items.append({"item": item, "x": x + random.uniform(-12, 12),
                                  "y": y + random.uniform(-12, 12)})

    def is_day(self):
        return not self.is_night

    def rescued(self):
        return [name for name, state in self.scouts.items() if state == "rescued"]

    def phase_length(self):
        if not self.is_night:
            return settings.DAY_LENGTH
        # Every rescued scout makes the night shorter!
        shorter = 1 - settings.NIGHT_SHORTER_PER_SCOUT * len(self.rescued())
        return settings.NIGHT_LENGTH * max(0.3, shorter)

    def fire_burn_rate(self):
        rate = settings.FIRE_BURN_PER_SECOND
        for name in self.rescued():
            rate *= SCOUTS[name].get("fire_burn", 1)
        return rate

    def darkness(self):
        """0 = bright day, 1 = darkest night. Dusk and dawn fade smoothly."""
        left = self.phase_length() - self.phase_time
        if not self.is_night:
            return 0.55 * max(0.0, 1 - left / 20) if left < 20 else 0.0
        if self.phase_time < 15:
            return 0.55 + 0.45 * self.phase_time / 15
        if left < 15:
            return left / 15
        return 1.0

    def sunset_glow(self):
        """0..1: how orange the sky is at sunrise and sunset."""
        if self.is_night:
            return 0.0
        left = self.phase_length() - self.phase_time
        if left < 40:
            return 1 - left / 40
        if self.phase_time < 12:
            return 0.7 * (1 - self.phase_time / 12)
        return 0.0

    def fire_radius(self):
        if self.fire_fuel <= 0:
            return 34                                   # just glowing embers
        radius = settings.FIRE_LIGHT_BASE + settings.FIRE_LIGHT_PER_LEVEL * (self.fire_level - 1)
        if self.fire_fuel < 30:                         # dying fire = smaller light
            radius *= 0.5 + 0.5 * self.fire_fuel / 30
        return radius

    def in_firelight(self, x, y):
        fx, fy = self.world.fire_pos
        return self.fire_fuel > 0 and distance(x, y, fx, fy) < self.fire_radius()

    def light_at(self, x, y):
        if self.in_firelight(x, y):
            return True
        light = self.player.stat("light")
        return light > 0 and distance(x, y, self.player.x, self.player.y) < light

    def player_biome(self):
        return self.world.biome_at_pixel(self.player.x, self.player.y)

    def cold_rate(self):
        """How fast the cold is hurting you right now (0 = you're cosy)."""
        p = self.player
        rate = 0.0
        if self.is_night and not self.light_at(p.x, p.y):
            rate += 1.0
        if BIOMES[self.player_biome()]["cold"] and not self.in_firelight(p.x, p.y):
            rate += 0.6
        protection = max(0.0, 1 - p.stat("warmth") * settings.WARMTH_PER_POINT)
        return settings.COLD_DAMAGE * rate * protection

    def near(self, kind, reach=60):
        for pos, obj in self.world.objects.items():
            if obj["kind"] == kind:
                cx, cy = self.world.tile_center(*pos)
                if distance(cx, cy, self.player.x, self.player.y) < reach:
                    return True
        return False

    def facing_object(self):
        fx, fy = self.player.facing_point()
        pos = (int(fx // TILE), int(fy // TILE))
        obj = self.world.objects.get(pos)
        if obj and self.world.in_bounds(*pos) and not self.world.is_misty(*pos):
            return pos, obj
        return None, None

    def near_mist(self):
        tx, ty = self.player.tile
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if self.world.in_bounds(tx + dx, ty + dy) and self.world.is_misty(tx + dx, ty + dy):
                    return True
        return False

    def gear_text(self, item):
        parts = []
        for stat, value in GEAR[item].items():
            if stat in STAT_WORDS:
                parts.append("{}{} {}".format("+" if value > 0 else "", value, STAT_WORDS[stat]))
        if GEAR[item].get("ranged"):
            parts.append("shoots arrows")
        if GEAR[item].get("mud_proof"):
            parts.append("mud-proof")
        return "{} slot: ".format(GEAR[item]["slot"]) + ", ".join(parts)

    # ================================================================ creatures coming and going
    def hunter_target(self):
        target = settings.NIGHT_HUNTERS_FIRST + (self.day - 1) * settings.NIGHT_HUNTERS_PER_NIGHT
        if self.howling:
            target *= 2
        return int(min(target, settings.NIGHT_HUNTERS_MAX * (2 if self.howling else 1)))

    def wisp_target(self):
        if self.day < settings.WISP_FIRST_NIGHT:
            return 0
        return min(5, 1 + (self.day - settings.WISP_FIRST_NIGHT) // 2)

    def count(self, test):
        return sum(1 for c in self.creatures if test(c))

    def spawn_one(self, when, rng):
        """Pick a spot near the player, look up its biome, and choose a
        creature from the BESTIARY that lives there at this time of day."""
        tile = self.world.random_open_tile(rng, self.player.tile, 12, 22)
        if tile is None:
            return
        x, y = self.world.tile_center(*tile)
        if when == "night" and self.in_firelight(x, y):
            return
        biome = self.world.biome[tile[1]][tile[0]]
        options = [kind for kind, info in BESTIARY.items()
                   if info["when"] == when and biome in info["biomes"] and info["weight"] > 0]
        if options:
            kind = rng.choices(options, weights=[BESTIARY[k]["weight"] for k in options])[0]
            self.creatures.append(Creature(kind, x, y))

    def spawn_wisp(self, rng):
        angle = rng.uniform(0, math.tau)
        self.creatures.append(Creature("wisp", self.player.x + math.cos(angle) * 420,
                                       self.player.y + math.sin(angle) * 420))

    def start_night_wave(self):
        rng = random.Random()
        for _ in range(self.hunter_target() // 2 + 1):
            self.spawn_one("night", rng)
        for _ in range(self.wisp_target()):
            self.spawn_wisp(rng)

    def update_spawns(self, dt):
        self.spawn_timer -= dt
        if self.spawn_timer > 0:
            return
        self.spawn_timer = 1.5
        p = self.player
        for c in self.creatures:
            far = distance(c.x, c.y, p.x, p.y) / TILE
            if c.guard_pos:
                if far > 30:
                    c.gone = True                              # guards wait at home
                continue
            if far > 40:
                c.gone = True                                  # wandered off
            elif c.info["when"] == "day" and self.is_night and far > 12:
                c.gone = True                                  # gone to sleep
            elif c.info["when"] == "night" and self.is_day() and far > 16:
                c.gone = True                                  # back to its den
        rng = random.Random()
        self.spawn_guards(rng)
        if self.is_day():
            if self.count(lambda c: c.info["when"] == "day") < settings.DAY_ANIMALS:
                self.spawn_one("day", rng)
        else:
            if self.count(lambda c: c.behaviour == "hunter") < self.hunter_target():
                self.spawn_one("night", rng)
            if self.count(lambda c: c.behaviour == "gloom") < self.wisp_target():
                self.spawn_wisp(rng)

    def spawn_guards(self, rng):
        """When you get near a scout's cage, hunters from that land guard it."""
        for name, (tx, ty) in self.world.cages.items():
            if self.scouts[name] != "caged" or self.world.is_misty(tx, ty):
                continue
            cx, cy = self.world.tile_center(tx, ty)
            if distance(cx, cy, self.player.x, self.player.y) > 14 * TILE:
                continue
            if any(c.guard_pos == (cx, cy) for c in self.creatures):
                continue
            if self.time - self.guard_spawned.get(name, -999) < 90:
                continue                                       # you beat them -- they need a while to come back
            self.guard_spawned[name] = self.time
            biome = self.world.biome[ty][tx]
            kinds = [k for k, info in BESTIARY.items() if info["behaviour"] == "hunter" and biome in info["biomes"]]
            for _ in range(1 + SCOUTS[name]["ring"]):
                spot = self.world.random_open_tile(rng, (tx, ty), 2, 4)
                if spot and kinds:
                    guard = Creature(rng.choice(kinds), *self.world.tile_center(*spot))
                    guard.guard_pos = (cx, cy)
                    self.creatures.append(guard)
            self.say("Guards! Defeat them to free {}.".format(SCOUTS[name]["name"]), BAD)

    def update_scouts(self, dt):
        p = self.player
        for name, pos in list(self.followers.items()):
            gap = distance(pos[0], pos[1], p.x, p.y)
            if gap > 36:                                       # keep up with the player
                step = min(gap - 30, p.speed() * 1.15 * dt)
                pos[0] += (p.x - pos[0]) / gap * step
                pos[1] += (p.y - pos[1]) / gap * step
            if self.in_firelight(*pos):
                del self.followers[name]
                self.scouts[name] = "rescued"
                scout = SCOUTS[name]
                self.show_banner("{} is safe!".format(scout["name"]))
                self.say("{} is safe at camp! Nights are now shorter.".format(scout["name"]), GOLD)
                self.say(scout["perk"], CREAM)
                self.burst(pos[0], pos[1] - 10, (255, 220, 120), 20)
                if len(self.rescued()) == len(SCOUTS):
                    self.say("All the scouts are home! You're a true hero.", GOLD)

    def free_scout(self, pos, obj):
        name = obj["scout"]
        del self.world.objects[pos]
        self.scouts[name] = "following"
        cx, cy = self.world.tile_center(*pos)
        self.followers[name] = [cx, cy]
        self.burst(cx, cy - 10, (150, 100, 60), 16)
        self.show_banner("You found {}!".format(SCOUTS[name]["name"]))
        self.say("Lead {} back to the campfire light!".format(SCOUTS[name]["name"]), GOLD)

    def camp_spot(self, i):
        fx, fy = self.world.fire_pos
        angle = math.pi * 0.15 + i * math.pi * 0.42
        return fx + math.cos(angle) * 58, fy + math.sin(angle) * 40 + 10

    # ================================================================ the clock
    def update_clock(self, dt):
        self.phase_time += dt
        left = self.phase_length() - self.phase_time
        if not self.is_night and 39.9 < left <= 40:
            self.say("The sun is setting... get back to the campfire!", GOLD)
        if self.phase_time < self.phase_length():
            return
        self.phase_time = 0.0
        if not self.is_night:                       # dusk -> night
            self.is_night = True
            self.howling = self.day % settings.HOWLING_MOON_EVERY == 0
            if self.howling:
                self.show_banner("HOWLING MOON")
                self.say("A red moon rises... twice as many hunters tonight!", BAD)
            else:
                self.show_banner("Night {}".format(self.day))
                self.say("Night {} has begun. Stay in the light!".format(self.day), PURPLE)
            self.start_night_wave()
        else:                                       # night -> morning
            self.is_night = False
            self.howling = False
            self.nights_survived += 1
            self.day += 1
            self.show_banner("Day {}".format(self.day))
            self.say("You survived night {}! Good morning.".format(self.nights_survived), GOLD)
            for name in self.rescued():
                for item, amount in SCOUTS[name].get("dawn_gifts", {}).items():
                    self.give(item, amount)
                    self.say("{} brought you {} {}.".format(SCOUTS[name]["name"], amount, ITEMS[item]["name"]), CREAM)
            if self.nights_survived >= settings.NIGHTS_TO_WIN and not self.won:
                self.won = True
                self.save()
                self.show_win()
                return
            if settings.AUTOSAVE_AT_DAWN:
                self.save()

    def update_fire(self, dt):
        if self.fire_fuel <= 0:
            return
        self.fire_fuel -= self.fire_burn_rate() * dt
        if self.fire_fuel < 20 and not self.low_fuel_warned:
            self.low_fuel_warned = True
            self.say("The campfire is getting low! Add a log.", GOLD)
        if self.fire_fuel <= 0:
            self.fire_fuel = 0
            self.say("The fire went out! Add a log quickly!", BAD)

    # ================================================================ doing things
    def knock_out(self, c):
        c.gone = True
        for item, amount in c.info["drops"].items():
            for _ in range(amount):
                self.drop_item(item, c.x, c.y)

    def action(self):
        """SPACE: hit a creature with your weapon, or a tree/rock with your tool."""
        p = self.player
        if p.swing > 0:
            return
        p.swing = 0.35
        fx, fy = p.facing_point()

        for c in self.creatures:
            if distance(c.x, c.y - 8, fx, fy) < 30:
                if c.behaviour == "gloom":
                    self.say("Your swing passes right through! Wisps hate LIGHT.", PURPLE)
                    return
                self.burst(c.x, c.y - 8, (230, 230, 230))
                if c.take_hit(p.hit_power()):
                    self.knock_out(c)
                return

        pos, obj = self.facing_object()
        if obj:
            self.hit_object(pos, obj)
        elif GEAR.get(p.equipment.get("weapon"), {}).get("ranged"):
            self.shoot()

    def shoot(self):
        p = self.player
        if p.count("arrow") == 0:
            self.say("No arrows! Craft some at the workbench.", DIM)
            return
        p.remove("arrow")
        vx, vy = p.facing_vector()
        self.arrows.append({"x": p.x, "y": p.y - 14, "vx": vx * 440, "vy": vy * 440, "life": 0.9})

    def hit_object(self, pos, obj):
        p = self.player
        kind = obj["kind"]
        cx, cy = self.world.tile_center(*pos)
        if kind in ("campfire", "workbench"):
            self.interact()
        elif kind == "cage":
            obj["hp"] -= max(p.chop_power(), p.hit_power() // 4)
            self.shakes[pos] = 0.15
            self.burst(cx, cy - 10, (150, 100, 60))
            if obj["hp"] <= 0:
                self.free_scout(pos, obj)
        elif kind in ("bush", "mushroom"):
            item = "berry" if kind == "bush" else "mushroom"
            self.give(item, random.randint(2, 3))
            self.burst(cx, cy, (200, 50, 80))
            self.world.use_up(pos)
        elif kind == "bush_empty":
            self.float_text("No berries yet...", cx, cy - 30, DIM)
        elif kind in ("tree", "rock", "ore", "crystal", "scrap"):
            need = NEEDS_CHOP.get(kind, 0)
            if p.chop_power() < need:
                self.float_text("Too hard!", cx, cy - 30, BAD)
                self.say("You need {} for that. Equip it in your tool slot (Q).".format(TOOL_FOR_CHOP[need]), DIM)
                return
            obj["hp"] -= p.chop_power() if kind != "scrap" else 1
            self.shakes[pos] = 0.15
            colour = {"tree": (150, 100, 60), "rock": (160, 160, 170), "ore": (200, 120, 60),
                      "crystal": (140, 210, 250), "scrap": (200, 120, 60)}[kind]
            self.burst(cx, cy - 10, colour)
            if obj["hp"] <= 0:
                if kind == "tree":
                    self.give("log", random.randint(4, 5) if obj["look"] == "elder" else random.randint(2, 3))
                elif kind == "rock":
                    self.give("stone", 2)
                    if random.random() < 0.3:
                        self.give("coal")
                elif kind == "ore":
                    self.give("iron_ore", 2)
                elif kind == "crystal":
                    self.give("crystal", random.randint(1, 2))
                else:
                    self.give("scrap", random.randint(1, 2))
                self.world.use_up(pos)

    def interact(self):
        """E: use the campfire or workbench if you're next to one."""
        if self.near("campfire"):
            self.open_menu(self.campfire_choices)
        elif self.near("workbench"):
            self.open_menu(self.workbench_choices)
        else:
            self.say("Nothing to use here. Walk up to the campfire or workbench.", DIM)

    def equip_selected(self):
        item = self.player.selected_item()
        if item in GEAR:
            self.say(self.player.equip(item), GOOD)
        else:
            self.say("You can't wear or hold that. Press TAB to see your gear.", DIM)

    def eat(self):
        item = self.player.eat_selected()
        if item:
            self.float_text("Ate {}".format(ITEMS[item]["name"]), self.player.x, self.player.y - 40, GOOD)
            if item == "raw_meat":
                self.say("Yuck! Raw meat hurts your tummy. Cook it at the fire.", BAD)
        else:
            self.say("You can't eat that! Pick food in your hotbar first.", DIM)

    # ---------------------------------------------------------------- campfire, workbench & gear menus
    def open_menu(self, builder):
        self.menu_builder = builder
        self.choice_index = 0
        self.state = "menu"
        self.choices = builder()

    def menu_title(self):
        return {self.campfire_choices: "Campfire", self.workbench_choices: "Workbench",
                self.gear_choices: "Your Gear"}.get(self.menu_builder, "")

    def campfire_choices(self):
        p = self.player
        choices = []
        for fuel_item in ("log", "coal"):
            gain = ITEMS[fuel_item]["fuel"]
            choices.append(("Add {} to the fire  (+{}s)".format(ITEMS[fuel_item]["name"], gain),
                            lambda f=fuel_item: self.add_fuel(f),
                            p.count(fuel_item) > 0 and self.fire_fuel < settings.FIRE_MAX_FUEL,
                            "you have {}".format(p.count(fuel_item))))
        for raw, cooked in COOKING.items():
            verb = {"log": "Burn slowly", "iron_ore": "Smelt"}.get(raw, "Cook")
            choices.append(("{} {} -> {}".format(verb, ITEMS[raw]["name"], ITEMS[cooked]["name"]),
                            lambda r=raw, c=cooked: self.cook(r, c),
                            p.count(raw) > 0 and self.fire_fuel > 0,
                            "you have {}".format(p.count(raw))))
        if self.fire_level - 1 < len(FIRE_UPGRADES):
            cost = FIRE_UPGRADES[self.fire_level - 1]
            opens = " & ".join(b["name"] for b in BIOMES.values() if b["ring"] == self.fire_level)
            choices.append(("Upgrade fire: opens {}".format(opens),
                            lambda c=cost: self.upgrade_fire(c), p.can_afford(cost), self.cost_text(cost)))
        else:
            choices.append(("Fire is fully upgraded! The whole forest is open.", None, False, ""))
        choices.append(("Close", self.close_menu, True, ""))
        return choices

    def workbench_choices(self):
        p = self.player
        tab = CRAFT_TABS[self.craft_tab]
        choices = []
        for item, recipe in RECIPES.items():
            if recipe["tab"] != tab:
                continue
            owned = item in GEAR and p.owns(item)
            makes = recipe.get("makes", 1)
            label = "Craft {}{}".format(ITEMS[item]["name"], " x{}".format(makes) if makes > 1 else "")
            if owned:
                label += "  (owned)"
            detail = self.cost_text(recipe["cost"])
            if item in GEAR:
                detail += "   |   " + self.gear_text(item).split(": ", 1)[1]
            choices.append((label, lambda i=item, r=recipe: self.craft(i, r),
                            p.can_afford(recipe["cost"]) and not owned, detail))
        choices.append(("Close", self.close_menu, True, ""))
        return choices

    def gear_choices(self):
        p = self.player
        choices = []
        for slot in GEAR_SLOTS:
            item = p.equipment.get(slot)
            if item:
                choices.append(("{}: {}".format(slot.title(), ITEMS[item]["name"]),
                                lambda s=slot: self.say(p.unequip(s), CREAM), True,
                                "take off  -  " + self.gear_text(item).split(": ", 1)[1]))
            else:
                choices.append(("{}: (empty)".format(slot.title()), None, False, ""))
        for item in list(p.inventory):
            if item in GEAR:
                choices.append(("Wear {}".format(ITEMS[item]["name"]),
                                lambda i=item: self.say(p.equip(i), GOOD), True, self.gear_text(item)))
        choices.append(("Close", self.close_menu, True, ""))
        return choices

    def change_tab(self, step):
        self.craft_tab = (self.craft_tab + step) % len(CRAFT_TABS)
        self.choice_index = 0

    def cost_text(self, cost):
        return ", ".join("{} {}".format(n, ITEMS[i]["name"]) for i, n in cost.items())

    def close_menu(self):
        self.state = "play"

    def add_fuel(self, item):
        self.player.remove(item)
        self.fire_fuel = min(settings.FIRE_MAX_FUEL, self.fire_fuel + ITEMS[item]["fuel"])
        self.low_fuel_warned = False
        self.burst(*self.world.fire_pos, (255, 170, 60), 10)

    def cook(self, raw, cooked):
        self.player.remove(raw)
        self.give(cooked)

    def upgrade_fire(self, cost):
        self.player.pay(cost)
        self.fire_level += 1
        self.world.unlocked_ring = self.fire_level - 1
        self.fire_fuel = min(settings.FIRE_MAX_FUEL, self.fire_fuel + 30)
        opened = " & ".join(b["name"] for b in BIOMES.values() if b["ring"] == self.world.unlocked_ring)
        self.show_banner("The mist pulls back!")
        self.say("Campfire level {}! {} is now open to explore.".format(self.fire_level, opened), GOLD)
        for name, scout in SCOUTS.items():
            if scout["ring"] == self.world.unlocked_ring and self.scouts[name] == "caged":
                self.say("You hear {} calling for help out there! Check your map (M).".format(scout["name"]), CREAM)
        self.burst(*self.world.fire_pos, (255, 200, 80), 25)

    def craft(self, item, recipe):
        p = self.player
        p.pay(recipe["cost"])
        self.give(item, recipe.get("makes", 1))
        if item in GEAR and GEAR[item]["slot"] not in p.equipment and p.count(item):
            self.say(p.equip(item) + " (It went straight into your empty slot.)", GOOD)
        elif item in GEAR:
            self.say("Made {}! Press TAB or Q to wear it.".format(ITEMS[item]["name"]), GOOD)

    # ================================================================ screens with list menus
    def go_to_title(self):
        self.state = "title"
        self.choice_index = 0
        self.choices = [
            ("Continue", lambda: self.open_slots("load"), True, ""),
            ("New Game", lambda: self.open_slots("new"), True, ""),
            ("How to Play", self.show_help, True, ""),
            ("Quit", self.quit, True, ""),
        ]

    def open_slots(self, mode):
        self.slot_mode = mode
        self.state = "slots"
        self.notice = ""
        self.choice_index = 0
        self.choices = [("Slot {}".format(s), lambda s=s: self.pick_slot(s), True, save_system.slot_summary(s))
                        for s in save_system.SLOTS]
        self.choices.append(("Back", self.go_to_title, True, ""))

    def pick_slot(self, slot):
        if self.slot_mode == "load":
            if not self.load(slot):
                self.notice = "That slot can't be loaded -- choose New Game instead."
        elif save_system.slot_exists(slot):
            self.pending_slot = slot
            self.state = "confirm"
            self.choice_index = 1
            self.choices = [("Yes, start a new forest", lambda: self.new_game(self.pending_slot), True, ""),
                            ("No, go back", lambda: self.open_slots("new"), True, "")]
        else:
            self.new_game(slot)

    def show_help(self):
        self.state = "help"
        self.choice_index = 0
        self.choices = [("Back", self.go_to_title, True, "")]

    def pause(self):
        self.state = "pause"
        self.choice_index = 0
        self.choices = [
            ("Resume", self.resume, True, ""),
            ("Save Game", lambda: (self.save(), self.resume()), True, ""),
            ("Save & Quit to Title", lambda: (self.save(), self.go_to_title()), True, ""),
            ("Quit without Saving", self.go_to_title, True, ""),
        ]

    def resume(self):
        self.state = "play"

    def open_map(self):
        self.map_image = self.build_map()
        self.state = "map"

    def show_dead(self):
        self.state = "dead"
        self.choice_index = 0
        self.choices = [("Load Last Save", lambda: self.load(self.slot), save_system.slot_exists(self.slot), ""),
                        ("Back to Title", self.go_to_title, True, "")]

    def show_win(self):
        self.state = "win"
        self.choice_index = 0
        self.choices = [("Keep Playing", self.resume, True, ""),
                        ("Back to Title", self.go_to_title, True, "")]

    def quit(self):
        pygame.quit()
        sys.exit()

    # ================================================================ input
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if self.world is not None and self.state in ("play", "pause", "menu", "peek", "map"):
                    self.save()
                self.quit()
            if self.state == "play":
                self.play_event(event)
            elif self.state in ("peek", "map"):
                if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    self.state = "play"
            else:
                self.choice_event(event)

    def play_event(self, event):
        p = self.player
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.action()
            elif event.key == pygame.K_e:
                self.interact()
            elif event.key == pygame.K_f:
                self.eat()
            elif event.key == pygame.K_q:
                self.equip_selected()
            elif event.key in (pygame.K_TAB, pygame.K_g):
                self.open_menu(self.gear_choices)
            elif event.key == pygame.K_m:
                self.open_map()
            elif event.key == pygame.K_c:
                self.state = "peek"
            elif event.key == pygame.K_F5:
                self.save()
            elif event.key in (pygame.K_ESCAPE, pygame.K_p):
                self.pause()
            elif event.key in HOTBAR_KEYS:
                p.selected = HOTBAR_KEYS.index(event.key)
        elif event.type == pygame.MOUSEWHEEL and p.inventory:
            p.selected = (p.selected - event.y) % max(1, len(p.inventory))
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.action()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            self.interact()

    def choice_event(self, event):
        if not self.choices:
            return
        n = len(self.choices)
        tabs = self.state == "menu" and self.menu_builder == self.workbench_choices
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.choice_index = (self.choice_index - 1) % n
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.choice_index = (self.choice_index + 1) % n
            elif tabs and event.key in (pygame.K_LEFT, pygame.K_a):
                self.change_tab(-1)
            elif tabs and event.key in (pygame.K_RIGHT, pygame.K_d):
                self.change_tab(1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e, pygame.K_KP_ENTER):
                self.pick_choice(self.choice_index)
            elif event.key in (pygame.K_ESCAPE, pygame.K_TAB):
                if self.state == "menu":
                    self.close_menu()
                elif self.state == "pause" and event.key == pygame.K_ESCAPE:
                    self.resume()
                elif self.state in ("slots", "help") and event.key == pygame.K_ESCAPE:
                    self.go_to_title()
        elif event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(self.choice_rects):
                if rect.collidepoint(event.pos):
                    self.choice_index = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if tabs:
                for i, rect in enumerate(self.tab_rects):
                    if rect.collidepoint(event.pos):
                        self.craft_tab = i
                        self.choice_index = 0
                        return
            for i, rect in enumerate(self.choice_rects):
                if rect.collidepoint(event.pos):
                    self.pick_choice(i)
                    return

    def pick_choice(self, i):
        if i >= len(self.choices):
            return
        label, callback, enabled, _ = self.choices[i]
        if enabled and callback:
            callback()

    # ================================================================ update
    def update(self, dt):
        self.time += dt
        if self.state == "menu":
            self.choices = self.menu_builder()
            self.choice_index = min(self.choice_index, len(self.choices) - 1)
        if self.state not in ("play", "menu"):
            return

        keys = pygame.key.get_pressed()
        held = {
            "left": keys[pygame.K_LEFT] or keys[pygame.K_a],
            "right": keys[pygame.K_RIGHT] or keys[pygame.K_d],
            "up": keys[pygame.K_UP] or keys[pygame.K_w],
            "down": keys[pygame.K_DOWN] or keys[pygame.K_s],
        }
        if self.state == "menu":                       # don't walk while choosing
            held = dict.fromkeys(held, False)
        p = self.player
        p.update(dt, held, self.world)
        p.health -= self.cold_rate() * dt

        tx, ty = p.tile
        self.world.explore_around(tx, ty)
        biome = self.player_biome()
        if biome != self.current_biome:
            if self.current_biome is not None:
                self.show_banner(BIOMES[biome]["name"])
            self.current_biome = biome

        self.update_clock(dt)
        if self.state == "win":
            return
        self.update_fire(dt)
        self.regrow_timer += dt
        if self.regrow_timer >= 1.0:
            self.world.update(self.regrow_timer, p.tile)
            self.regrow_timer = 0.0

        self.update_spawns(dt)
        for c in self.creatures:
            c.update(dt, self)
        self.update_arrows(dt)
        self.creatures = [c for c in self.creatures if not c.gone]
        self.update_scouts(dt)

        for item in self.ground_items[:]:
            if distance(item["x"], item["y"], p.x, p.y) < 22 and p.has_room_for(item["item"]):
                self.ground_items.remove(item)
                self.give(item["item"])

        self.update_effects(dt)
        if p.health <= 0:
            p.health = 0
            self.show_dead()

    def update_arrows(self, dt):
        for arrow in self.arrows:
            arrow["x"] += arrow["vx"] * dt
            arrow["y"] += arrow["vy"] * dt
            arrow["life"] -= dt
            obj_tile = (int(arrow["x"] // TILE), int((arrow["y"] + 14) // TILE))
            if self.world.is_blocked(*obj_tile):
                arrow["life"] = 0
            for c in self.creatures:
                if c.behaviour != "gloom" and not c.gone and distance(c.x, c.y - 10, arrow["x"], arrow["y"]) < 18:
                    self.burst(c.x, c.y - 8, (230, 230, 230))
                    if c.take_hit(ARROW_DAMAGE):
                        self.knock_out(c)
                    arrow["life"] = 0
                    break
        self.arrows = [a for a in self.arrows if a["life"] > 0]

    def update_effects(self, dt):
        for part in self.particles:
            part[0] += part[2] * dt
            part[1] += part[3] * dt
            part[3] += 300 * dt
            part[4] -= dt
        self.particles = [part for part in self.particles if part[4] > 0]
        for f in self.floaters:
            f[2] -= 30 * dt
            f[3] -= dt
        self.floaters = [f for f in self.floaters if f[3] > 0]
        for m in self.messages:
            m[2] -= dt
        self.messages = [m for m in self.messages if m[2] > 0]
        self.banner = (self.banner[0], self.banner[1] - dt)
        for pos in list(self.shakes):
            self.shakes[pos] -= dt
            if self.shakes[pos] <= 0:
                del self.shakes[pos]

        # Day & night life: butterflies by day, fireflies by night, snow in the north.
        p = self.player
        biome = self.player_biome()
        wanted = None
        if self.is_day() and biome in ("meadow", "pine", "grove"):
            wanted = "butterfly"
        elif self.is_night and biome not in ("snow",):
            wanted = "firefly"
        self.ambient = [a for a in self.ambient if a["type"] == wanted and a["life"] > 0
                        and distance(a["x"], a["y"], p.x, p.y) < 600]
        limit = {"butterfly": 6, "firefly": 16}.get(wanted, 0)
        if wanted and len(self.ambient) < limit and random.random() < 0.1:
            self.ambient.append({"type": wanted, "x": p.x + random.uniform(-450, 450),
                                 "y": p.y + random.uniform(-320, 320), "angle": random.uniform(0, math.tau),
                                 "life": random.uniform(8, 16), "phase": random.uniform(0, 6),
                                 "colour": random.choice([(255, 236, 120), (250, 160, 200), (170, 210, 255)])})
        for a in self.ambient:
            a["angle"] += random.uniform(-3, 3) * dt
            speed = 40 if a["type"] == "butterfly" else 14
            a["x"] += math.cos(a["angle"]) * speed * dt
            a["y"] += math.sin(a["angle"]) * speed * dt
            a["phase"] += dt
            a["life"] -= dt
        if biome == "snow":
            while len(self.snow) < 90:
                self.snow.append([random.uniform(0, SCREEN_WIDTH), random.uniform(-SCREEN_HEIGHT, 0),
                                  random.uniform(30, 70), random.uniform(0, 6)])
        for flake in self.snow:
            flake[1] += flake[2] * dt
            flake[3] += dt
            flake[0] += math.sin(flake[3]) * 12 * dt
        self.snow = [f for f in self.snow if f[1] < SCREEN_HEIGHT and (biome == "snow" or f[1] > -5)]

    # ================================================================ drawing the world
    def camera(self):
        world_px = self.world.size * TILE
        cx = min(max(self.player.x - SCREEN_WIDTH / 2, 0), world_px - SCREEN_WIDTH)
        cy = min(max(self.player.y - SCREEN_HEIGHT / 2, 0), world_px - SCREEN_HEIGHT)
        return int(cx), int(cy)

    def draw_world(self):
        cam_x, cam_y = self.camera()
        sp = self.sprites
        world = self.world
        first_tx, first_ty = cam_x // TILE, cam_y // TILE
        last_tx = min(world.size - 1, (cam_x + SCREEN_WIDTH) // TILE + 1)
        last_ty = min(world.size - 1, (cam_y + SCREEN_HEIGHT) // TILE + 1)
        wave = int(self.time * 2)
        drift = int(self.time * 0.8)

        misty = []
        for ty in range(first_ty, last_ty + 1):
            for tx in range(first_tx, last_tx + 1):
                ground = world.ground[ty][tx]
                if ground == "water":
                    img = sp.water[(wave + tx + ty) % 4]
                elif ground == "bog":
                    img = sp.bog[(wave + tx + ty) % 4]
                elif ground == "ice":
                    img = sp.ice[(tx + ty) % 2]
                elif ground == "dirt":
                    img = sp.dirt[(tx * 7 + ty * 13) % 3]
                else:
                    img = sp.ground[world.biome[ty][tx]][(tx * 5 + ty * 11 + tx * ty) % 4]
                self.screen.blit(img, (tx * TILE - cam_x, ty * TILE - cam_y))
                if world.is_misty(tx, ty):
                    misty.append((tx, ty))
        for tx, ty in misty:
            self.screen.blit(sp.mist[(tx * 3 + ty * 5 + drift) % 3], (tx * TILE - cam_x, ty * TILE - cam_y))

        # Everything that stands up gets sorted by how far down the screen
        # its feet are, so things in front are drawn on top.
        drawables = []
        for ty in range(first_ty, min(world.size, last_ty + 3)):
            for tx in range(max(0, first_tx - 1), min(world.size, last_tx + 2)):
                obj = world.objects.get((tx, ty))
                if obj and not world.is_misty(tx, ty):
                    drawables.append(((ty + 1) * TILE, "obj", (tx, ty), obj))
        for item in self.ground_items:
            drawables.append((item["y"] - 4, "item", None, item))
        for c in self.creatures:
            drawables.append((c.y, "creature", None, c))
        drawables.append((self.player.y, "player", None, self.player))
        for name, (x, y) in self.followers.items():
            drawables.append((y, "scout", name, (x, y)))
        for i, name in enumerate(self.rescued()):
            x, y = self.camp_spot(i)
            drawables.append((y, "scout", name, (x, y)))
        drawables.sort(key=lambda d: d[0])

        for _, what, pos, thing in drawables:
            if what == "obj":
                self.draw_object(pos, thing, cam_x, cam_y)
            elif what == "item":
                bob = math.sin(self.time * 4 + thing["x"]) * 2
                icon = sp.icons[thing["item"]]
                self.screen.blit(self.shadow, (thing["x"] - cam_x - 11, thing["y"] - cam_y - 2))
                self.screen.blit(icon, (thing["x"] - cam_x - 12, thing["y"] - cam_y - 22 + bob))
            elif what == "creature":
                self.draw_creature(thing, cam_x, cam_y)
            elif what == "scout":
                img = sp.scouts[pos]
                x, y = thing
                hop = abs(math.sin(self.time * 6 + x)) * 2 if pos in self.followers else 0
                self.screen.blit(self.shadow, (x - cam_x - 11, y - cam_y - 3))
                self.screen.blit(img, (x - cam_x - img.get_width() / 2, y - cam_y - img.get_height() + 3 - hop))
            else:
                self.draw_player(cam_x, cam_y)

        for arrow in self.arrows:
            x, y = arrow["x"] - cam_x, arrow["y"] - cam_y
            tail = (x - arrow["vx"] * 0.04, y - arrow["vy"] * 0.04)
            pygame.draw.line(self.screen, (122, 82, 50), tail, (x, y), 3)
            pygame.draw.circle(self.screen, (196, 196, 204), (int(x), int(y)), 2)
        for x, y, _, _, life, colour in self.particles:
            self.screen.fill(colour, (x - cam_x, y - cam_y, 4, 4))
        for a in self.ambient:
            if a["type"] == "butterfly":
                flap = 3 if int(a["phase"] * 10) % 2 else 1
                x, y = int(a["x"] - cam_x), int(a["y"] - cam_y)
                self.screen.fill(a["colour"], (x - 2 - flap, y, flap + 1, 3))
                self.screen.fill(a["colour"], (x + 2, y, flap + 1, 3))
                self.screen.fill((40, 30, 40), (x, y, 2, 3))

        # Sunset glow, then the darkness, then things that shine IN the dark.
        glow = self.sunset_glow()
        if glow > 0:
            self.tint.fill((255, 130, 60, int(70 * glow)))
            self.screen.blit(self.tint, (0, 0))
        lights = []
        fx, fy = world.fire_pos
        flicker = math.sin(self.time * 9) * 4 + math.sin(self.time * 23) * 2
        lights.append((fx - cam_x, fy - cam_y - 8, self.fire_radius() + flicker))
        light = self.player.stat("light")
        lights.append((self.player.x - cam_x, self.player.y - cam_y - 12, max(light, 46)))
        self.lighting.draw(self.screen, self.darkness(), lights,
                           (40, 6, 12) if self.howling else None)
        for a in self.ambient:
            if a["type"] == "firefly":
                bright = (math.sin(a["phase"] * 3) + 1) / 2
                if bright > 0.3:
                    x, y = int(a["x"] - cam_x), int(a["y"] - cam_y)
                    pygame.draw.circle(self.screen, (60, 80, 10), (x, y), 5, 0)
                    pygame.draw.circle(self.screen, (220, 255, 120), (x, y), 2)
        for x, y, _, _ in self.snow:
            self.screen.fill((250, 252, 255), (int(x), int(y), 3, 3))

        for text, x, y, life, colour in self.floaters:
            self.text(text, x - cam_x, y - cam_y, colour, self.small_font, center=True, alpha=min(1, life))

    def draw_object(self, pos, obj, cam_x, cam_y):
        sp = self.sprites
        kind = obj["kind"]
        if kind == "spot":
            return                                  # an empty patch, waiting to regrow
        img = sp.objects[obj["look"]] if kind == "tree" else sp.objects[kind]
        tx, ty = pos
        x = tx * TILE - cam_x + (TILE - img.get_width()) // 2
        y = (ty + 1) * TILE - cam_y - img.get_height()
        if pos in self.shakes:
            x += int(math.sin(self.time * 80) * 2)
        if kind == "cage":                         # the scout waits inside
            scout = sp.scouts[obj["scout"]]
            self.screen.blit(scout, (tx * TILE - cam_x + (TILE - scout.get_width()) // 2,
                                     (ty + 1) * TILE - cam_y - scout.get_height() - 3))
        self.screen.blit(img, (x, y))
        if kind == "campfire" and self.fire_fuel > 0:
            frame = sp.flames[int(self.time * 6) % 2]
            grow = 1 + 0.18 * (self.fire_level - 1) + (0.2 if self.fire_fuel > 120 else 0)
            if self.fire_fuel < 30:
                grow *= 0.6
            w, h = int(frame.get_width() * grow), int(frame.get_height() * grow)
            flame = pygame.transform.scale(frame, (w, h))
            # line the bottom of the flames up with the logs
            self.screen.blit(flame, (tx * TILE - cam_x + (TILE - w) // 2,
                                     (ty + 1) * TILE - cam_y - 8 - int(22 * grow)))

    def draw_creature(self, c, cam_x, cam_y):
        img = self.sprites.creatures[c.kind]
        if c.face_right:
            img = pygame.transform.flip(img, True, False)
        x = c.x - cam_x - img.get_width() / 2
        y = c.y - cam_y - img.get_height() + 4
        if c.behaviour == "gloom":
            img = img.copy()
            img.set_alpha(int(230 * max(0.0, 1 - c.fade)))
            y += math.sin(c.bob) * 4 - 10
        else:
            shadow = self.big_shadow if img.get_width() > 40 else self.shadow
            self.screen.blit(shadow, (c.x - cam_x - shadow.get_width() / 2, c.y - cam_y - 3))
        if c.flash > 0:
            img = img.copy()
            img.fill((140, 140, 140), special_flags=pygame.BLEND_RGB_ADD)
        self.screen.blit(img, (x, y))
        if c.hp < c.info["hp"] and c.behaviour != "gloom":
            w = 26
            bx, by = c.x - cam_x - w / 2, y - 6
            pygame.draw.rect(self.screen, (30, 20, 20), (bx, by, w, 4))
            pygame.draw.rect(self.screen, (220, 70, 70), (bx, by, w * c.hp / c.info["hp"], 4))

    def draw_player(self, cam_x, cam_y):
        p = self.player
        frame = int(p.walk_time * 8) % 2 if p.moving else 0
        img = self.sprites.ash(p.facing, frame, p.equipment)
        if p.hurt_flash > 0:
            img = img.copy()
            img.fill((120, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
        bob = -2 if (p.moving and frame) else 0
        self.screen.blit(self.shadow, (p.x - cam_x - 11, p.y - cam_y - 3))
        if p.in_mud and p.moving and int(self.time * 8) % 2:
            self.burst(p.x, p.y, (90, 80, 50), 1)
        self.screen.blit(img, (p.x - cam_x - img.get_width() / 2, p.y - cam_y - img.get_height() + 4 + bob))
        light = p.equipment.get("light")
        if light:
            side = -12 if p.facing == "left" else 8
            self.screen.blit(pygame.transform.scale(self.sprites.icons[light], (12, 12)),
                             (p.x - cam_x + side, p.y - cam_y - 20))
        if p.swing > 0.15:
            _, obj = self.facing_object()
            held = p.equipment.get("tool") if obj else p.equipment.get("weapon")
            if held:
                fx, fy = p.facing_point(20)
                self.screen.blit(self.sprites.icons[held], (fx - cam_x - 12, fy - cam_y - 16))

    # ================================================================ drawing the HUD
    def text(self, words, x, y, colour=WHITE, font=None, center=False, alpha=1.0, shadow=True, right=False):
        font = font or self.font
        img = font.render(words, True, colour)
        rect = img.get_rect()
        if center:
            rect.center = (int(x), int(y))
        elif right:
            rect.topright = (int(x), int(y))
        else:
            rect.topleft = (int(x), int(y))
        if shadow:
            back = font.render(words, True, (20, 12, 10))
            if alpha < 1:
                back.set_alpha(int(255 * alpha))
            self.screen.blit(back, rect.move(2, 2))
        if alpha < 1:
            img.set_alpha(int(255 * alpha))
        self.screen.blit(img, rect)
        return rect

    def panel(self, rect, colour=PANEL):
        rect = pygame.Rect(rect)
        pygame.draw.rect(self.screen, (20, 12, 10), rect.inflate(6, 6), border_radius=8)
        pygame.draw.rect(self.screen, PANEL_EDGE, rect.inflate(2, 2), border_radius=7)
        pygame.draw.rect(self.screen, colour, rect, border_radius=6)

    def bar(self, x, y, w, value, maximum, colour):
        pygame.draw.rect(self.screen, (20, 12, 10), (x - 2, y - 2, w + 4, 16), border_radius=4)
        pygame.draw.rect(self.screen, (60, 44, 40), (x, y, w, 12), border_radius=3)
        fill = int(w * max(0, min(1, value / maximum)))
        if fill:
            pygame.draw.rect(self.screen, colour, (x, y, fill, 12), border_radius=3)

    def draw_hud(self):
        p = self.player
        sp = self.sprites
        # Health, hunger & gear stats, top left
        self.panel((12, 12, 230, 98))
        self.screen.blit(sp.small["heart"], (20, 18))
        self.bar(52, 24, 176, p.health, settings.PLAYER_MAX_HEALTH, (220, 70, 70))
        self.screen.blit(sp.small["food"], (20, 48))
        self.bar(52, 54, 176, p.hunger, settings.PLAYER_MAX_HUNGER, (230, 160, 70))
        self.screen.blit(pygame.transform.scale(sp.small["armor"], (18, 18)), (22, 82))
        self.text(str(p.stat("armor")), 44, 84, WHITE, self.small_font)
        self.screen.blit(pygame.transform.scale(sp.small["cold"], (18, 18)), (74, 82))
        self.text(str(p.stat("warmth")), 96, 84, WHITE, self.small_font)
        self.screen.blit(pygame.transform.scale(sp.small["speed"], (18, 18)), (126, 82))
        self.text(str(int(p.speed())), 148, 84, BAD if p.in_mud and not p.stat("mud_proof") else WHITE,
                  self.small_font)
        self.text("TAB: gear", 182, 84, DIM, self.small_font, shadow=False)
        if self.cold_rate() > 0:
            if int(self.time * 3) % 2:
                self.screen.blit(sp.small["cold"], (250, 30))
            self.text("Freezing! Find light or warm clothes!", 280, 34, (180, 210, 255), self.small_font)

        # Campfire, top middle
        self.panel((SCREEN_WIDTH // 2 - 120, 12, 240, 40))
        self.screen.blit(sp.small["flame"], (SCREEN_WIDTH // 2 - 112, 20))
        fuel_colour = (255, 150, 50) if self.fire_fuel > 30 else (240, 80, 60)
        self.bar(SCREEN_WIDTH // 2 - 80, 26, 140, self.fire_fuel, settings.FIRE_MAX_FUEL, fuel_colour)
        self.text("Lv{}".format(self.fire_level), SCREEN_WIDTH // 2 + 70, 24, GOLD, self.small_font)
        scouts_line = "Scouts rescued: {}/{}".format(len(self.rescued()), len(SCOUTS))
        if self.followers:
            scouts_line += "   (lead them to the fire!)"
        self.text(scouts_line, SCREEN_WIDTH // 2, 64, CREAM, self.small_font, center=True)

        # Clock & where you are, top right
        self.panel((SCREEN_WIDTH - 232, 12, 220, 92))
        icon = sp.small["sun"]
        if self.is_night:
            icon = sp.small["red_moon"] if self.howling else sp.small["moon"]
        self.screen.blit(icon, (SCREEN_WIDTH - 224, 18))
        label = "{} {}".format("Night" if self.is_night else "Day", self.day)
        if self.howling:
            label += "  Howling Moon!"
        self.text(label, SCREEN_WIDTH - 190, 20, BAD if self.howling else CREAM)
        self.bar(SCREEN_WIDTH - 190, 44, 166, self.phase_length() - self.phase_time, self.phase_length(),
                 (150, 140, 230) if self.is_night else (250, 210, 90))
        self.text("Nights survived: {}/{}".format(self.nights_survived, settings.NIGHTS_TO_WIN),
                  SCREEN_WIDTH - 222, 62, DIM, self.small_font)
        self.text("{}   (M: map)".format(BIOMES[self.player_biome()]["name"]),
                  SCREEN_WIDTH - 222, 82, GOOD, self.small_font)

        self.draw_hotbar()

        hint = self.context_hint()
        if hint:
            self.text(hint, SCREEN_WIDTH // 2, SCREEN_HEIGHT - 96, CREAM, self.small_font, center=True)

        for i, (words, colour, life) in enumerate(reversed(self.messages)):
            self.text(words, 16, SCREEN_HEIGHT - 130 - i * 22, colour, self.font, alpha=min(1, life))

        words, life = self.banner
        if life > 0:
            self.text(words, SCREEN_WIDTH // 2, 150, GOLD, self.big_font, center=True, alpha=min(1, life))

    def draw_hotbar(self):
        p = self.player
        slots = p.slots()
        total = p.max_slots()
        size = min(46, (SCREEN_WIDTH - 40) // total)
        x0 = SCREEN_WIDTH // 2 - total * size // 2
        y0 = SCREEN_HEIGHT - 62
        self.panel((x0 - 6, y0 - 6, total * size + 12, size + 12))
        for i in range(total):
            rect = pygame.Rect(x0 + i * size + 2, y0, size - 4, size - 4)
            selected = i == p.selected
            pygame.draw.rect(self.screen, (120, 86, 60) if selected else PANEL_LIGHT, rect, border_radius=5)
            if selected:
                pygame.draw.rect(self.screen, GOLD, rect, 2, border_radius=5)
            if i < len(slots):
                item, count = slots[i]
                icon = self.sprites.icons[item]
                self.screen.blit(icon, icon.get_rect(center=rect.center))
                if count > 1:
                    self.text(str(count), rect.right - 3, rect.bottom - 15, WHITE, self.small_font, right=True)
            if i < len(HOTBAR_LABELS):
                self.text(HOTBAR_LABELS[i], rect.x + 3, rect.y + 1, DIM, self.small_font, shadow=False)
        item = p.selected_item()
        if item:
            info = ITEMS[item]["name"]
            if ITEMS[item]["food"] or ITEMS[item]["heal"] > 0:
                info += "   (F to eat)"
            elif item in GEAR:
                info += "   (Q to wear/hold)"
            self.text(info, SCREEN_WIDTH // 2, y0 - 18, WHITE, self.small_font, center=True)

    def context_hint(self):
        if self.near("campfire"):
            return "E: use the campfire"
        if self.near("workbench"):
            return "E: craft at the workbench"
        pos, obj = self.facing_object()
        if obj:
            return {"tree": "SPACE: chop tree", "rock": "SPACE: smash rock", "bush": "SPACE: pick berries",
                    "scrap": "SPACE: dig up scrap", "mushroom": "SPACE: pick mushrooms",
                    "ore": "SPACE: mine iron ore (needs a Stone Axe)",
                    "crystal": "SPACE: mine crystal (needs an Iron Axe)",
                    "cage": "SPACE: break the cage!"}.get(obj["kind"])
        if self.near_mist():
            return "Thick mist... upgrade the campfire to push it back."
        return None

    # ================================================================ drawing menus & screens
    def draw_choices(self, cx, top, width=380, row=44):
        self.choice_rects = []
        compact = row < 42
        for i, (label, callback, enabled, detail) in enumerate(self.choices):
            rect = pygame.Rect(cx - width // 2, top + i * row, width, row - 6)
            selected = i == self.choice_index
            pygame.draw.rect(self.screen, (124, 88, 60) if selected else PANEL_LIGHT, rect, border_radius=6)
            if selected:
                pygame.draw.rect(self.screen, GOLD, rect, 2, border_radius=6)
            colour = WHITE if enabled else DIM
            detail_colour = GOOD if enabled else (150, 120, 110)
            if detail and compact:
                self.text(label, rect.x + 12, rect.centery - 8, colour)
                self.text(detail, rect.right - 12, rect.centery - 6, detail_colour, self.small_font,
                          shadow=False, right=True)
            elif detail:
                self.text(label, rect.x + 14, rect.y + 4, colour)
                self.text(detail, rect.x + 14, rect.y + 22, detail_colour, self.small_font, shadow=False)
            else:
                self.text(label, rect.centerx, rect.centery, colour, center=True)
            self.choice_rects.append(rect)

    def draw_menu(self):
        cx = SCREEN_WIDTH // 2
        title = self.menu_title()
        n = len(self.choices)
        extra = 40 if title in ("Workbench", "Your Gear") else 0
        row = max(28, min(50, (SCREEN_HEIGHT - 110 - extra) // n))
        width = 640 if title != "Campfire" else 520
        height = n * row + 70 + extra
        top = max(10, SCREEN_HEIGHT // 2 - height // 2 - 30)
        self.panel((cx - width // 2 - 15, top, width + 30, height))
        self.text(title, cx, top + 26, GOLD, self.big_font, center=True)
        y = top + 54
        if title == "Workbench":
            self.tab_rects = []
            tab_w = width // len(CRAFT_TABS)
            for i, name in enumerate(CRAFT_TABS):
                rect = pygame.Rect(cx - width // 2 + i * tab_w, y, tab_w - 6, 30)
                active = i == self.craft_tab
                pygame.draw.rect(self.screen, (150, 104, 66) if active else PANEL_LIGHT, rect, border_radius=6)
                self.text(name, rect.centerx, rect.centery, GOLD if active else DIM, self.small_font, center=True)
                self.tab_rects.append(rect)
            self.text("< A / D >", cx + width // 2 - 30, top + 20, DIM, self.small_font, center=True, shadow=False)
            y += extra
        elif title == "Your Gear":
            p = self.player
            stats = "Armor {}   Warmth {}   Speed {}   Light {}   Bag {} slots".format(
                p.stat("armor"), p.stat("warmth"), int(p.speed()), p.stat("light"), p.max_slots())
            self.text(stats, cx, y + 12, CREAM, self.small_font, center=True)
            y += extra
        self.draw_choices(cx, y, width, row)

    def build_map(self):
        """Paint the whole world into a little picture, one pixel per tile."""
        world = self.world
        n = world.size
        img = pygame.Surface((n, n))
        for ty in range(n):
            for tx in range(n):
                if not world.is_explored(tx, ty):
                    colour = (16, 14, 20)
                elif world.is_misty(tx, ty):
                    colour = (150, 154, 168)
                else:
                    ground = world.ground[ty][tx]
                    colour = {"water": (64, 132, 190), "bog": (70, 86, 58), "ice": (178, 214, 236),
                              "dirt": (176, 138, 96)}.get(ground, MAP_COLOURS[world.biome[ty][tx]])
                    obj = world.objects.get((tx, ty))
                    if obj and obj["kind"] == "tree":
                        colour = tuple(int(c * 0.7) for c in colour)
                img.set_at((tx, ty), colour)
        return pygame.transform.scale(img, (n * 4, n * 4))

    def draw_map(self):
        self.dim((0, 0, 0, 200))
        img = self.map_image
        x0 = 30
        y0 = (SCREEN_HEIGHT - img.get_height()) // 2
        self.panel((x0 - 8, y0 - 8, img.get_width() + 16, img.get_height() + 16))
        self.screen.blit(img, (x0, y0))
        cx, cy = self.world.center
        self.screen.blit(self.sprites.small["flame"], (x0 + cx * 4 - 12, y0 + cy * 4 - 18))
        for name, (tx, ty) in self.world.cages.items():
            if self.scouts[name] == "caged" and not self.world.is_misty(tx, ty):
                mx, my = x0 + tx * 4, y0 + ty * 4
                pygame.draw.circle(self.screen, (255, 255, 255), (mx, my), 7)
                pygame.draw.circle(self.screen, SCOUTS[name]["scarf"], (mx, my), 5)
                self.text("!", mx, my - 16, GOLD, self.font, center=True)
        if int(self.time * 3) % 2:
            px, py = self.player.tile
            pygame.draw.circle(self.screen, (255, 255, 255), (x0 + px * 4, y0 + py * 4), 5)
            pygame.draw.circle(self.screen, (220, 50, 50), (x0 + px * 4, y0 + py * 4), 3)
        lx = x0 + img.get_width() + 40
        self.text("MAP", lx, y0, GOLD, self.big_font)
        y = y0 + 50
        for name, biome in BIOMES.items():
            unlocked = biome["ring"] <= self.world.unlocked_ring
            pygame.draw.rect(self.screen, biome["ground"] if unlocked else (150, 154, 168), (lx, y + 2, 18, 18))
            label = biome["name"] if unlocked else "??? (mist)"
            self.text(label, lx + 28, y + 2, WHITE if unlocked else DIM)
            if biome["cold"] and unlocked:
                self.text("cold!", lx + 200, y + 4, (180, 210, 255), self.small_font)
            y += 30
        y += 10
        for words in ["! = a lost scout's cage", "Black = not explored yet", "Grey = hidden in mist",
                      "Upgrade the campfire", "to open the next ring.", "", "Press any key to close"]:
            self.text(words, lx, y, DIM, self.small_font)
            y += 22

    def draw_title_background(self):
        self.screen.fill((18, 22, 36))
        sp = self.sprites
        for x in range(0, SCREEN_WIDTH, TILE):
            for y in range(SCREEN_HEIGHT - 160, SCREEN_HEIGHT, TILE):
                self.screen.blit(sp.ground["meadow"][(x // TILE + y // TILE) % 4], (x, y))
        looks = ["pine", "oak", "snow_pine", "willow", "pine", "oak"]
        for i, x in enumerate(range(-20, SCREEN_WIDTH, 70)):
            self.screen.blit(sp.objects[looks[i % len(looks)]], (x, SCREEN_HEIGHT - 200 + (i % 3) * 12))
        fire_x, fire_y = SCREEN_WIDTH // 2, SCREEN_HEIGHT - 90
        self.screen.blit(sp.objects["campfire"], (fire_x - 16, fire_y - 32))
        flame = pygame.transform.scale(sp.flames[int(self.time * 6) % 2], (48, 48))
        self.screen.blit(flame, (fire_x - 24, fire_y - 58))
        self.screen.blit(sp.ash("right", 0, {"head": "fur_hat", "body": "warm_coat"}), (fire_x - 70, fire_y - 34))
        self.screen.blit(sp.creatures["wolf"], (fire_x + 200, fire_y - 30))
        flicker = math.sin(self.time * 9) * 5
        self.lighting.draw(self.screen, 0.85, [(fire_x, fire_y - 20, 190 + flicker)])

    def draw_screen(self):
        cx = SCREEN_WIDTH // 2
        if self.state == "title":
            self.draw_title_background()
            self.text("EMBER WOODS", cx, 100, (255, 190, 90), self.title_font, center=True)
            self.text("Keep the fire burning. Push back the mist. Survive {} nights.".format(
                settings.NIGHTS_TO_WIN), cx, 150, CREAM, center=True)
            self.draw_choices(cx, 200, 300)
        elif self.state in ("slots", "confirm"):
            self.draw_title_background()
            if self.state == "slots":
                title = "Continue -- pick a save" if self.slot_mode == "load" else "New Game -- pick a slot"
            else:
                title = "Slot {} already has a save. Start over?".format(self.pending_slot)
            self.text(title, cx, 110, GOLD, self.big_font, center=True)
            self.draw_choices(cx, 170, 520, 54)
            if self.notice:
                self.text(self.notice, cx, 420, BAD, center=True)
        elif self.state == "help":
            self.draw_title_background()
            self.panel((cx - 350, 24, 700, 500))
            lines = [
                ("HOW TO PLAY", GOLD),
                ("WASD / arrows: walk      SPACE / left click: hit, chop, shoot", WHITE),
                ("E / right click: campfire & workbench      F: eat      Q: wear selected gear", WHITE),
                ("TAB: your gear      M: map      C: peek at code      ESC: pause      F5: save", WHITE),
                ("", WHITE),
                ("DAY: explore and gather. Animals roam: rabbits, boars, frogs, goats...", CREAM),
                ("NIGHT: hunters come out and the dark is FREEZING. Stay in the firelight!", CREAM),
                ("From night 3, gloom wisps appear. Weapons can't hurt them -- only light.", CREAM),
                ("Every 5th night is a HOWLING MOON with twice the hunters.", CREAM),
                ("", WHITE),
                ("The forest is hidden in MIST. Upgrade the campfire to push it back,", CREAM),
                ("one ring at a time: Meadow > Pine Forest > Swamp & Highlands", CREAM),
                ("> Frozen North > Ancient Grove. Each land has new things to find.", CREAM),
                ("", WHITE),
                ("Four LOST SCOUTS are caged out in the forest. Free them and lead them", GOLD),
                ("to the fire: every rescue makes nights shorter and adds a helper.", GOLD),
                ("Craft gear at the workbench: tools, weapons, a bow, clothes, packs.", CREAM),
                ("The Frozen North is cold even by day -- wear a fur hat and warm coat!", CREAM),
                ("The game saves every morning. Survive {} nights to win!".format(settings.NIGHTS_TO_WIN), GOOD),
            ]
            for i, (words, colour) in enumerate(lines):
                self.text(words, cx, 46 + i * 25, colour, center=True)
            self.draw_choices(cx, 540, 200)
        else:
            self.draw_world()
            self.draw_hud()
            if self.state == "menu":
                self.draw_menu()
            elif self.state == "map":
                self.draw_map()
            elif self.state == "pause":
                self.dim()
                self.text("Paused", cx, 150, GOLD, self.big_font, center=True)
                self.draw_choices(cx, 200, 320)
            elif self.state == "dead":
                self.dim((60, 0, 0, 170))
                self.text("You fainted in the dark...", cx, 170, BAD, self.big_font, center=True)
                self.text("You survived {} nights.".format(self.nights_survived), cx, 215, CREAM, center=True)
                self.draw_choices(cx, 270, 320)
            elif self.state == "win":
                self.dim((40, 30, 0, 160))
                self.text("YOU SURVIVED {} NIGHTS!".format(settings.NIGHTS_TO_WIN), cx, 160, GOLD,
                          self.big_font, center=True)
                self.text("The forest is quiet. You are a true Ember Keeper.", cx, 205, CREAM, center=True)
                self.draw_choices(cx, 260, 320)
            elif self.state == "peek":
                self.draw_peek()

    def dim(self, colour=(0, 0, 0, 150)):
        veil = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        veil.fill(colour)
        self.screen.blit(veil, (0, 0))

    def peek_topic(self):
        if self.near("campfire", 90):
            return "campfire"
        if self.near("workbench", 90):
            return "workbench"
        pos, obj = self.facing_object()
        if obj and obj["kind"] == "tree":
            return "tree"
        if self.followers or (obj and obj["kind"] == "cage"):
            return "scout"
        for c in self.creatures:
            if distance(c.x, c.y, self.player.x, self.player.y) < 300:
                if c.behaviour in ("hunter", "defensive", "gloom"):
                    return {"hunter": "wolf", "defensive": "boar", "gloom": "wisp"}[c.behaviour]
        if self.near_mist():
            return "mist"
        if BIOMES[self.player_biome()]["cold"]:
            return "cold"
        if self.player.equipment:
            return "gear"
        if self.player.hunger < 50:
            return "hunger"
        return "save"

    def draw_peek(self):
        peek = PEEKS[self.peek_topic()]
        self.dim()
        cx = SCREEN_WIDTH // 2
        height = 150 + len(peek["code"]) * 22
        top = SCREEN_HEIGHT // 2 - height // 2
        self.panel((cx - 300, top, 600, height))
        self.text("Code Peek: " + peek["title"], cx, top + 24, GOLD, self.font, center=True)
        self.text("Python idea: " + peek["concept"], cx, top + 48, GOOD, self.small_font, center=True)
        code_box = pygame.Rect(cx - 270, top + 66, 540, len(peek["code"]) * 22 + 16)
        pygame.draw.rect(self.screen, (24, 20, 28), code_box, border_radius=6)
        keywords = ("if", "elif", "else", "for", "class", "def", "return", "with")
        for i, line in enumerate(peek["code"]):
            colour = (255, 200, 120) if line.lstrip().startswith(keywords) else (220, 230, 220)
            code, _, comment = line.partition("#")
            img = self.code_font.render(code, True, colour)
            self.screen.blit(img, (code_box.x + 12, code_box.y + 8 + i * 22))
            if comment:
                self.screen.blit(self.code_font.render("#" + comment, True, (130, 170, 130)),
                                 (code_box.x + 12 + img.get_width(), code_box.y + 8 + i * 22))
        self.text("Real code: " + peek["file"], cx, code_box.bottom + 18, DIM, self.small_font, center=True)
        self.text("press any key", cx, top + height - 14, DIM, self.small_font, center=True)

    # ================================================================ the main loop
    def run(self):
        while True:
            dt = min(self.clock.tick(settings.FPS) / 1000, 0.05)
            self.handle_events()
            self.update(dt)
            self.draw_screen()
            pygame.display.flip()
