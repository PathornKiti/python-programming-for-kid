"""
game.py -- the heart of Critter Isle: what happens, moment by moment.
=====================================================================

    while True:
        handle_events()   # which keys did you press?
        update(dt)        # move everything a tiny bit
        draw()            # paint the picture (see painter.py)

Fights happen right here in the world. You walk, swing your tool and click your
critter's 4 skills; the rest it does by itself (see fighters.py).

Every menu is a list of choices. Each choice is a dictionary with a
"label" and a "do" -- the function to call when it's picked.
"""
import math
import os
import random
import sys
import warnings

import pygame

import save_system
import settings
from critters import CRITTERS, HELPERS, MOVES, STARTERS, TYPE_COLOURS
from farm import FarmLife, is_crop
from fighters import BURST_RANGE, STAGE, Critter, Walker, growth, type_bonus
from items import ABOUT, ITEMS, MINING_POWER, PRICES, RECIPES, THINGS, TRAINER_HIT
from lands import AROUND, DUNGEONS, FINAL_GUARDIAN, LANDS
from painter import Painter
from scenes import make_scene
from settings import TILE
from sound import SoundBox
from story import (CHAPTERS, ECHOES, ENDING, JOBS_PER_TALE, LAST_BOSS, LAST_PAGES, QUESTS, SONGS, TALES,
                   chapter_number)
from world import distance

FACING = {"down": (0, 1), "up": (0, -1), "left": (-1, 0), "right": (1, 0)}
CHARMS = ["charm", "iron_charm", "star_charm"]
DIZZY_SECONDS = 7
DOORS = ("shop_door", "clinic_door", "elder_door", "arena_door", "cabin", "cave")
CHIPS = {"bush": (84, 160, 78), "tall_grass": (122, 194, 88), "cactus": (92, 166, 92), "coal_block": (58, 54, 70),
         "iron_block": (236, 160, 104), "crystal_block": (120, 222, 248), "star_block": (255, 150, 206)}
EVOLVE_SECONDS = 5.0
HIT_SECONDS = 0.28          # one swing of your tool. It lands exactly halfway!
STEP_ON = ("door_mat", "stairs_up", "stairs_down", "portal")    # walk onto these to travel
ELDER_SAYS = [
    "Fire beats leaf, leaf beats water, water beats fire. Easy as one, two, three!",
    "Practice makes perfect: a move gets stronger every time it is used.",
    "A rock critter at the front of your team mines twice as fast.",
    "Dungeons are dark. Bring torches, potions, and a brave heart.",
    "Wild critters are bolder at night, but they don't like torches.",
    "Sell what you don't need at the shop. Then buy treats!",
    "Wood floors float! You can build a bridge anywhere, even over lava.",
]


class Trainer(Walker):
    """That's you!"""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.health = settings.MAX_HEALTH
        self.hunger = settings.MAX_HUNGER
        self.facing = "down"
        self.moving = False
        self.walk_time = self.hurt = 0.0
        self.action = None          # what your arms are doing: "hit", "till", "water", "throw", "reach" or "eat"
        self.swing = self.swing_time = 0.0      # seconds left, and how long the whole action takes
        self.aim = self.tool = None             # the tile you're hitting, and what with

    def act(self, action, seconds, aim=None, tool=None):
        """Start moving your arms (painter.py shows it)."""
        self.action, self.swing, self.swing_time, self.aim, self.tool = action, seconds, seconds, aim, tool


class Game(FarmLife):
    def __init__(self):
        SoundBox.get_ready()
        pygame.init()
        self.sound = SoundBox()
        pygame.display.set_caption("Critter Isle")
        # SCALED: we always paint the same size, and pygame stretches it to fit the window.
        os.environ.setdefault("SDL_RENDER_SCALE_QUALITY", "linear")         # smooth, not blocky
        self.screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT),
                                              pygame.SCALED | pygame.RESIZABLE)
        self.fit_window()
        self.clock = pygame.time.Clock()
        self.painter = Painter(self)
        self.time = 0.0
        self.state = "title"
        self.menus = []
        self.world = None
        self.to_title()

    # ================================================================ starting, saving, loading
    def _fresh(self, slot, seed):
        self.slot = slot
        self.seed = seed
        self.scenes = {}                # every place you've been (see scenes.py)
        self.world = self.scene("island")
        cx, cy = self.world.center
        x, y = self.world.tile_center(cx, cy)
        self.player = Trainer(x, y)
        self.home = ["island", x, y]
        self.outside = [x, y]           # where you come out of a building
        self.gift_day = 0
        self.friends, self.gave = {}, {}       # hearts, and the day of your last present
        self.chore_wait = 0.0
        self.team, self.ranch = [], []
        self.items = {}
        self.stats = {}                 # "got wood" -> 12, "made charm" -> 2 ...
        self.dex = {}                   # species -> "seen" or "caught"
        self.gems = []
        self.quest = 0
        self.chapter = -1               # the last chapter you have read
        self.job = None                 # see job_choices()
        self.played = 0.0               # seconds
        self.song = ""
        self.day, self.night, self.phase = 1, False, 0.0
        self.won = False
        self.selected = 0
        # things that never get saved:
        self.wild, self.shots, self.throws, self.traps = [], [], [], []
        self.particles, self.floaters, self.rings, self.messages = [], [], [], []
        self.boss_fight = None
        self.effects = []               # little shows of leaves, sparks...: [type, x, y, seconds so far]
        self.shake = 0.0                # how much the screen shakes right now
        self.evolving = []              # critters that are changing: [old species, new species, seconds so far]
        self.digging = {}
        self.spawn_wait = 0.0
        self.banner = ("", 0.0)
        self.to_read = []               # story pages waiting for you: (title, pages)
        self.land_name = None
        self.weather_warned = False

    def new_game(self, slot, starter):
        self._fresh(slot, random.randrange(1, 10 ** 9))
        for item, amount in settings.START_ITEMS.items():
            self.items[item] = amount
        self.add_critter(Critter(starter, settings.STARTER_LEVEL))
        self.menus = []
        self.state = "play"
        self.say("Welcome to Critter Isle!", "gold")
        self.say("Move with WASD. Your quest is at the top right.")
        self.save()

    def save_data(self):
        p = self.player
        return {
            "seed": self.seed, "scenes": {name: scene.to_dict() for name, scene in self.scenes.items()},
            "place": self.world.name, "outside": self.outside, "gift_day": self.gift_day,
            "friends": self.friends, "gave": self.gave,
            "player": {"x": p.x, "y": p.y, "health": p.health, "hunger": p.hunger},
            "home": self.home,
            "team": [c.to_dict() for c in self.team], "ranch": [c.to_dict() for c in self.ranch],
            "items": self.items, "stats": self.stats, "dex": self.dex, "gems": self.gems,
            "quest": self.quest, "won": self.won,
            "chapter": self.chapter, "job": self.job, "played": self.played, "song": self.song,
            "clock": {"day": self.day, "night": self.night, "phase": self.phase},
        }

    def save(self):
        if save_system.save_game(self.slot, self.save_data()):
            self.say("Game saved.", "good")
        else:
            self.say("Couldn't save the game!", "bad")

    def load(self, slot):
        data = save_system.load_game(slot)
        try:
            self._fresh(slot, data["seed"])
            for name, changes in data["scenes"].items():
                self.scene(name).load_dict(changes)
            self.world = self.scene(data["place"])
            self.outside, self.gift_day = data["outside"], data["gift_day"]
            self.friends, self.gave = data.get("friends", {}), data.get("gave", {})
            p = self.player
            p.x, p.y = data["player"]["x"], data["player"]["y"]
            p.health, p.hunger = data["player"]["health"], data["player"]["hunger"]
            self.home = data["home"]
            # If you deleted a critter or item from the KID ZONE files, skip it.
            self.team = [Critter.from_dict(c) for c in data["team"] if c["species"] in CRITTERS]
            self.ranch = [Critter.from_dict(c) for c in data["ranch"] if c["species"] in CRITTERS]
            self.items = {i: n for i, n in data["items"].items() if i in ITEMS}
            self.stats, self.dex, self.gems = data["stats"], data["dex"], data["gems"]
            self.quest, self.won = data["quest"], data["won"]
            self.chapter, self.job = data["chapter"], data["job"]
            self.played, self.song = data["played"], data["song"]
            clock = data["clock"]
            self.day, self.night, self.phase = clock["day"], clock["night"], clock["phase"]
            if not self.team:
                self.team = [self.ranch.pop(0) if self.ranch else Critter(STARTERS[0], settings.STARTER_LEVEL)]
        except (KeyError, TypeError, ValueError, IndexError):
            self.world = None
            self.to_title()
            self.painter.notice = "That save file is broken. Sorry!"
            return
        self.gather_team()
        self.menus = []
        self.state = "play"
        self.spawn_wait = 1.0
        self.say("Welcome back!", "gold")

    # ================================================================ going places
    def scene(self, name):
        """Find a place by its name, building it the first time."""
        if name not in self.scenes:
            self.scenes[name] = make_scene(name, self.seed)
        return self.scenes[name]

    def travel(self, name, x, y):
        """Move everybody to another place. x and y are in pixels."""
        self.end_boss_fight()
        self.wild, self.shots, self.throws, self.traps = [], [], [], []
        self.particles, self.floaters, self.rings, self.digging = [], [], [], {}
        self.effects = []
        self.world = self.scene(name)
        self.sound.play("door")
        self.player.x, self.player.y = x, y
        self.player.swing = 0.0                         # don't finish an old swing in a new place
        self.spawn_wait = 1.0
        self.land_name = None
        self.gather_team()

    def enter(self, door):
        """Walk through a door on the island."""
        self.outside = [self.player.x, self.player.y]
        name = door["to"]
        if name.startswith("cave "):                    # beaten before? then it's a brand new maze!
            land = name.split()[1]
            again = self.stats.get("cleared " + land, 0)
            name += " {}".format(again) if again else ""
            self.scenes = {n: s for n, s in self.scenes.items()
                           if not n.startswith("cave " + land) or (n.split() + ["0"])[3] == str(again)}
        self.travel(name, *self.world.tile_center(*self.scene(name).start))
        self.track("visited", name.split()[0])

    def step_on(self, kind):
        """You walked onto a door mat, some stairs or a portal."""
        world = self.world
        if kind == "stairs_down" or (kind == "stairs_up" and world.floor > 1):
            down = kind == "stairs_down"
            words = world.name.split()
            words[2] = str(world.floor + (1 if down else -1))
            name = " ".join(words)
            there = self.scene(name)
            self.travel(name, *world.tile_center(*(there.start if down else there.back_spot)))
        else:
            if kind == "portal" and world.thing_at(world.end)["kind"] == "chest":
                self.use(world.end)                     # don't leave the treasure behind!
            self.travel("island", *self.outside)

    # ================================================================ little helpers
    def say(self, text, colour="white"):
        self.messages.append([text, colour, 6.0])
        self.messages = self.messages[-6:]

    def float_text(self, text, x, y, colour="white"):
        self.floaters.append([text, x + random.uniform(-8, 8), y, 1.0, colour])

    def poof(self, x, y, colour, count=10):
        for _ in range(count):
            self.particles.append([x, y, random.uniform(-90, 90), random.uniform(-120, 10),
                                   random.uniform(0.3, 0.7), colour])

    def count(self, item):
        return self.items.get(item, 0)

    def give(self, item, amount=1, quiet=False):
        self.items[item] = self.count(item) + amount
        self.track("got", item, amount)
        if not quiet:
            self.sound.play("pickup")
            self.float_text("+{} {}".format(amount, ITEMS[item]["name"]), self.player.x, self.player.y - 44, "gold")

    def take(self, item, amount=1):
        self.items[item] -= amount
        if self.items[item] <= 0:
            del self.items[item]

    def track(self, verb, what, amount=1):
        """Remember what you've done, so quests can check it."""
        for name in (what, "any"):
            key = "{} {}".format(verb, name)
            self.stats[key] = self.stats.get(key, 0) + amount

    def squad(self):
        return self.team[:settings.SQUAD_SIZE]

    def helper(self):
        """The type of the critter at the front of your team."""
        return self.team[0].type

    def tier(self):
        return max([ITEMS[i]["tier"] for i in self.items if "tier" in ITEMS[i]], default=0)

    def hotbar(self):
        """Everything you own that can be used, thrown or built."""
        return [i for i, info in ITEMS.items() if i in self.items
                and any(k in info for k in ("food", "care", "wakes", "charm", "xp", "place", "tool", "seed"))]

    def holding(self):
        bar = self.hotbar()
        if not bar:
            return None
        self.selected = min(self.selected, len(bar) - 1)
        return bar[self.selected]

    def darkness(self):
        if self.world.kind != "island":
            return self.world.dark
        length = settings.NIGHT_LENGTH if self.night else settings.DAY_LENGTH
        left = length - self.phase
        if not self.night:
            return 0.5 * max(0.0, 1 - left / 20)
        return min(0.95, 0.5 + 0.45 * self.phase / 12, 0.95 * left / 12)

    def weather(self):
        """What falls from the sky where you stand: "rain", "snow", "embers" or None."""
        if self.world.kind != "island":
            return None
        land = self.world.land_at(self.player.x, self.player.y)
        if land in ("snow", "volcano"):
            return "snow" if land == "snow" else "embers"
        luck = random.Random("{} rain {}".format(self.seed, self.day))      # the same all day long
        wet = self.day > 1 and luck.random() < settings.RAINY_DAYS
        start = luck.uniform(20, settings.DAY_LENGTH - 100)
        return "rain" if wet and land != "desert" and not self.night and start < self.phase < start + 90 else None

    def in_fight(self):
        return any(c.angry for c in self.wild)

    # ================================================================ quests
    def quest_count(self, need):
        """How far are you with this quest?"""
        verb, what, _ = need
        if verb == "caught":
            return sum(v == "caught" for v in self.dex.values())
        if verb == "level":
            return max(c.level for c in self.team + self.ranch)
        if verb == "gem":
            return int(what in self.gems)
        if verb == "won":
            return int(self.won)
        return self.stats.get("{} {}".format(verb, what), 0)

    def quest_done(self, need):
        return self.quest_count(need) >= need[2]

    def hush(self):
        """How strong the Hush makes every wild critter (0 in the first half)."""
        return CHAPTERS[max(0, self.chapter)]["hush"]

    def check_story(self):
        """A new chapter? Then it's time to read."""
        if self.menus or self.boss_fight:
            return
        if self.to_read:
            self.tell(*self.to_read.pop(0), self.close_menus)
            return
        if self.won and not self.song:                      # (also if you quit halfway through it)
            self.ending()
            return
        now = chapter_number(min(self.quest, len(QUESTS) - 1))
        if now > self.chapter:
            self.chapter = now
            self.tell(CHAPTERS[now]["title"], CHAPTERS[now]["pages"], self.close_menus)

    def tell(self, title, pages, after):
        """Show story pages one by one, then call after()."""
        species, words = pages[0]

        def turn():
            self.menus.pop()
            self.tell(title, pages[1:], after) if len(pages) > 1 else after()
        choice = {"label": "Next" if len(pages) > 1 else "OK!", "lines": [words], "do": turn}
        if species:
            choice["species"] = species
        self.open_menu(title, lambda: [choice], side="story")

    def ending(self):
        """You did it. Teach Hushmaw a song, read the last pages, see the credits."""
        def teach(song):
            self.song = song
            self.menus = []
            self.tell("The End", [("hushmaw", SONGS[song])] + LAST_PAGES + [(None, self.credits())], done)

        def done():
            self.close_menus()
            self.save()

        def choose():
            self.open_menu("Teach Hushmaw...", lambda: [
                {"label": song, "do": lambda song=song: teach(song)} for song in SONGS], side=False)
        self.tell("The Silent Song", ENDING, choose)

    def play_time(self):
        return "{} h {} min".format(int(self.played // 3600), int(self.played // 60 % 60))

    def credits(self):
        return ("You finished Critter Isle!  Time played: {}.  Days on the island: {}.  Critters in your book: {} of {}.  "
                "Jobs done: {}.  Matches won: {}.  Best level: {}.  Your song: {}.  Thank you for playing!").format(
            self.play_time(), self.day, self.quest_count(("caught", "any", 0)), len(CRITTERS),
            self.stats.get("did job", 0), self.stats.get("beat arena", 0), self.quest_count(("level", "any", 0)), self.song)

    # ================================================================ jobs (press J)
    def make_jobs(self):
        """Three jobs for today. Random, but the same until you finish one."""
        rng = random.Random("{} {}".format(self.seed, self.stats.get("did job", 0)))
        lands = ["meadow", "forest", "beach"] + [a for a in AROUND[1:] if AROUND[AROUND.index(a) - 1] in self.gems]
        lands = lands[-4:] if not self.hush() else lands
        kinds = ["fight", "tame", "dig", "arena", "chest", "type"]
        if not self.gems:                                   # just started: stay close to home
            lands, kinds = ["meadow", "beach"], ["fight", "tame", "dig", "arena"]
        jobs = []
        for kind in rng.sample(kinds, 3):
            land = rng.choice(lands)
            place = LANDS[land]["name"]
            if kind == "fight":
                jobs.append(("Calm {} wild critters in {}", "calmed", land, rng.randint(12, 18), place, 1.0))
            elif kind == "tame":
                jobs.append(("Catch {} critters in {}", "tamed_in", land, rng.randint(3, 5), place, 3.0))
            elif kind == "dig":
                item, name = rng.choice([("wood", "wood"), ("stone", "stone"), ("coal", "coal"), ("fiber", "fiber")])
                jobs.append(("Gather {} {} for the village", "dug", item, rng.randint(30, 45), name, 0.3))
            elif kind == "arena":
                jobs.append(("Win {} matches in the {}", "beat", "arena", rng.randint(4, 6), "Battle Arena", 2.5))
            elif kind == "chest":
                jobs.append(("Open {} treasure chests in {}", "opened", "chest", rng.randint(3, 5), "dungeons", 3.0))
            else:
                element = rng.choice([t for t in TYPE_COLOURS if t != "star"])
                jobs.append(("Calm {} {} critters", "calmed_type", element, rng.randint(6, 9), element, 2.0))
        return [{"text": text.format(n, words), "verb": verb, "what": what, "amount": n,
                 "kills": round(n * worth * 0.6)} for text, verb, what, n, words, worth in jobs]

    def job_count(self):
        return self.stats.get("{} {}".format(self.job["verb"], self.job["what"]), 0) - self.job["start"]

    def job_choices(self):
        if self.job:
            return [{"label": "{}  ({} done)".format(self.job["text"], self.job_count()), "do": self.close_menus},
                    {"label": "Give up this job", "do": lambda: setattr(self, "job", None)}]

        def take(job):
            start = self.stats.get("{} {}".format(job["verb"], job["what"]), 0)
            self.job = dict(job, start=start)
            self.close_menus()
        return [{"label": job["text"], "do": lambda job=job: take(job)} for job in self.make_jobs()]

    def check_job(self):
        if self.job and self.job_count() >= self.job["amount"]:
            best = max(c.level for c in self.squad())
            kills, self.job = self.job["kills"], None
            self.track("did", "job")
            self.sound.play("quest")
            self.give("coin", 15 + best, quiet=True)
            for c in self.squad():
                self.give_xp(c, 4 * best * kills)
            self.banner = ("Job done!  +{} XP".format(4 * best * kills), 4.0)
            self.say("Job done! Press J for a new one.", "gold")
            number, extra = divmod(self.stats["did job"], JOBS_PER_TALE)
            if not extra and number <= len(TALES):
                title, species, words = TALES[number - 1]
                self.to_read.append(("A tale: " + title, [(species, words)]))

    def check_quests(self):
        while self.quest < len(QUESTS) and self.quest_done(QUESTS[self.quest]["need"]):
            gift = QUESTS[self.quest]["gift"]
            if QUESTS[self.quest]["after"]:
                self.to_read.append((CHAPTERS[max(0, self.chapter)]["title"], QUESTS[self.quest]["after"]))
            self.quest += 1
            self.sound.play("quest")
            self.say("Quest done! You got " + ", ".join(
                "{} {}".format(n, ITEMS[i]["name"]) for i, n in gift.items()), "gold")
            for item, amount in gift.items():
                self.give(item, amount, quiet=True)

    # ================================================================ your critters
    def add_critter(self, critter):
        critter.wild = critter.angry = critter.boss = False
        if len(self.team) < settings.TEAM_SIZE:
            self.team.append(critter)
            critter.x, critter.y = self.player.x - 26, self.player.y + 6
        else:
            self.ranch.append(critter)
            self.say("Your team is full, so {} went to the ranch.".format(critter.name))
        self.dex[critter.species] = "caught"

    def gather_team(self):
        for i, c in enumerate(self.team):
            c.reset() if c.awake else None
            c.x, c.y = self.player.x - 12 + 12 * i, self.player.y + 4

    def next_friend(self):
        """Call the next critter that is awake. The one who was out goes to the back of the line."""
        if self.world.ground[self.player.tile[1]][self.player.tile[0]] == "water" and self.team[0].awake:
            self.say("Not while you are swimming!")
            return
        for i, c in enumerate(self.team):
            if i and c.awake:
                self.team = self.team[i:] + self.team[:i]
                c.x, c.y = self.player.x - 14, self.player.y + 4
                self.poof(c.x, c.y - 10, TYPE_COLOURS[c.type], 14)
                self.sound.play("cry " + c.species)
                self.float_text("Go, {}!".format(c.name), c.x, c.y - 44, "good")
                return

    def heal_team(self):
        for c in self.team + self.ranch:
            c.hp, c.faint_time = c.max_hp, 0.0

    def give_xp(self, critter, amount):
        news = critter.gain_xp(amount)
        if news and critter in self.squad():
            self.sound.play("level")
        for line in news:
            self.say(line, "gold")
            self.poof(critter.x, critter.y - 16, (255, 226, 110))
        ready = critter.can_evolve()
        if ready and "needs" not in ready:
            self.evolve(critter)

    def evolve(self, critter):
        old, species = critter.name, critter.species
        critter.evolve()
        self.evolving.append([species, critter.species, 0.0])
        self.sound.play("evolve")
        self.dex[critter.species] = "caught"
        self.track("evolved", critter.species)
        self.banner = ("{} evolved into {}!".format(old, critter.name), 4.0)
        self.say(self.banner[0], "gold")
        self.rings.append([critter.x, critter.y, 0.0, (255, 240, 160)])
        self.poof(critter.x, critter.y - 16, (255, 255, 255), 40)

    # ================================================================ fighting (live!)
    def enemies_of(self, critter):
        if critter.wild:
            return [c for c in self.squad() if c.awake] + [self.player]
        return [c for c in self.wild if c.angry and c.awake and not c.trapped]

    def make_angry(self, critter):
        """Hitting one critter makes its friends nearby join in."""
        for c in self.wild:
            if c is critter or (c.species == critter.species and c.awake and not c.trapped
                                and distance(c.x, c.y, critter.x, critter.y) < 4 * TILE):
                c.angry = True

    def use_skill(self, number):
        """You clicked a skill (0 to 3): the critter does it as soon as it can."""
        c = self.team[0]
        if not self.in_fight() or not c.awake or number >= len(c.skills()):
            return
        move = c.skills()[number]
        if move in c.rests:
            self.float_text("Not ready yet!", c.x, c.y - 48, "dim")
        else:
            c.order = move

    def show_move(self, critter, move):
        if "does" in MOVES[move]:
            self.sound.play(MOVES[move]["does"])            # "heal", "shield" or "boost"
        if move == "tackle":
            return
        if critter.wild and "does" not in MOVES[move]:
            return                                          # too many words on screen!
        colour = TYPE_COLOURS[MOVES[move]["type"]]
        self.float_text(MOVES[move]["name"], critter.x, critter.y - 48, colour)

    def burst_ring(self, critter, move):
        kind = MOVES[move]["type"]
        self.rings.append([critter.x, critter.y, 0.0, TYPE_COLOURS[kind]])
        for i in range(7):
            self.effects.append([kind, critter.x + math.cos(i * 0.9) * 55, critter.y + math.sin(i * 0.9) * 36, -0.04 * i])
        self.shake = max(self.shake, 0.5)

    def shoot(self, critter, move, target):
        gap = distance(critter.x, critter.y, target.x, target.y) or 1
        shot = {"x": critter.x, "y": critter.y - 12, "life": 1.3, "from": critter, "move": move,
                "vx": (target.x - critter.x) / gap * 250, "vy": (target.y - critter.y) / gap * 250,
                "colour": TYPE_COLOURS[MOVES[move]["type"]]}
        self.shots.append(shot)
        self.sound.play("shoot")
        if isinstance(target, Critter):
            target.maybe_dodge(shot)

    def land_hit(self, attacker, target, move):
        self.effects.append([MOVES[move]["type"], target.x, target.y, 0.0])
        self.sound.play(MOVES[move]["type"])
        if target is self.player:
            self.shake = max(self.shake, 0.4)
            self.hurt_player(attacker.damage_to_trainer(move))
            return
        amount = attacker.damage_to(target, move)
        bonus = type_bonus(MOVES[move]["type"], target.type)
        colour = "gold" if bonus > 1 else "dim" if bonus < 1 else "white"
        if bonus > 1 or MOVES[move]["power"] >= 65 or amount >= target.hp:
            self.shake = max(self.shake, 0.7 if bonus > 1 else 0.45)
        self.float_text("{}{}".format(amount, "!!" if bonus > 1 else ""), target.x, target.y - 28, colour)
        self.poof(target.x, target.y - 12, TYPE_COLOURS[MOVES[move]["type"]], 5)
        self.hurt_critter(target, amount)

    def hurt_critter(self, target, amount):
        if not target.awake:
            return
        target.take_hit(amount)
        if target.wild:
            self.make_angry(target)
        if target.awake:
            return
        if target.wild:
            self.defeat(target)
        else:
            target.faint_time = settings.WAKE_UP_SECONDS
            self.sound.play("faint")
            self.say("{} fainted! It will wake up soon.".format(target.name), "bad")
            if target is self.team[0]:
                self.next_friend()                      # somebody else jumps in

    def defeat(self, critter):
        """A wild critter lost: everybody learns something, and it gets dizzy."""
        critter.angry = False
        critter.dizzy = DIZZY_SECONDS
        self.sound.play("cry " + critter.species, 0.7)      # a sad, low voice
        xp = critter.xp_worth()
        if self.boss_fight and self.boss_fight["land"] == "arena":
            xp //= 8                                        # only a practice match
        self.track("calmed", self.world.land_at(critter.x, critter.y))
        self.track("calmed_type", critter.type)
        self.float_text("+{} XP".format(xp), critter.x, critter.y - 40, "good")
        for i, c in enumerate(self.team):
            if c.awake:
                self.give_xp(c, xp if i < settings.SQUAD_SIZE else xp // 2)
        self.give("fluff", 2 if self.helper() == "wild" else 1, quiet=True)
        self.give("coin", 2 + critter.level // 4)
        if critter.type in ("shadow", "star") or STAGE[critter.species] > 0:
            self.give("spirit_dust")
        self.track("beat", critter.species)
        if self.boss_fight and critter in self.boss_fight["critters"]:
            self.poof(critter.x, critter.y - 16, (255, 226, 110), 30)
            self.wild.remove(critter)
            self.boss_fight["critters"].remove(critter)
            if not self.boss_fight["critters"]:
                self.beat_guardian()

    def hurt_player(self, amount):
        p = self.player
        if self.count("iron_armor"):
            amount *= 0.5
        p.health -= amount
        p.hurt = 0.2
        self.sound.play("ouch")
        self.float_text("-{}".format(max(1, int(amount))), p.x, p.y - 40, "bad")

    def player_faints(self):
        """Nothing is lost! You wake up at home the next morning."""
        self.end_boss_fight()
        self.wild, self.shots, self.throws, self.traps = [], [], [], []
        self.travel(*self.home)
        self.player.health = settings.MAX_HEALTH
        self.player.hunger = max(50, self.player.hunger)
        self.heal_team()
        self.next_morning()
        self.banner = ("You fainted... and woke up at home.", 4.0)

    # ================================================================ guardians
    def challenge(self, land):
        """Wake up the guardian of a shrine (or the Star Dragon)."""
        if self.boss_fight:
            return
        if land == "star":
            missing = [LANDS[name]["guardian"]["gem"] for name in AROUND if name not in self.gems]
            if self.won:
                self.say("The Star Gate is quiet. A happy kind of quiet.", "gold")
                return
            hollow = [LANDS[name]["name"] for name in AROUND if "echo " + name not in self.gems]
            if "star" in self.gems and hollow:
                self.say("Free the guardians first: " + ", ".join(hollow), "gold")
                return
            if missing:
                self.say("The Star Gate still needs: " + ", ".join(missing), "gold")
                return
            info, spot = LAST_BOSS if "star" in self.gems else FINAL_GUARDIAN, self.world.star_gate
        elif land.startswith("cave "):
            info, spot = DUNGEONS[self.world.cave]["boss"], self.world.end
            info = dict(info, level=max(info["level"], self.hush()))
        elif land == "arena":
            # Three surprise critters, as strong as your best squad member.
            level = max(c.level for c in self.squad())
            kinds = [s for s in CRITTERS if CRITTERS[s]["lands"] and STAGE[s] <= (level >= 16)]
            info = {"species": random.choice(kinds), "level": level, "friends": random.choices(kinds, k=2)}
            spot = (self.world.size // 2, self.world.size // 2 - 3)
        else:
            info, spot = LANDS[land]["guardian"], self.world.shrines[land]
            if "star" in self.gems and "echo " + land not in self.gems:
                info = ECHOES[land]
            elif land in self.gems:
                self.say("You already have the {}.".format(info["gem"]))
                return
        fighters = []
        for i, species in enumerate([info["species"]] + info["friends"]):
            x, y = self.world.tile_center(spot[0] - 2 + 2 * i, spot[1] + 2)
            c = Critter(species, info["level"] - (3 if i else 0), x, y, wild=True)
            c.angry = True
            c.boss = i == 0 and land != "arena"
            c.guard = True
            c.hp = c.max_hp
            c.busy = 1.5
            self.dex.setdefault(species, "seen")
            fighters.append(c)
        self.wild += fighters
        self.sound.play("boss")
        self.sound.play("cry " + fighters[0].species, 0.6)
        self.boss_fight = {"land": land, "spot": self.world.tile_center(*spot), "critters": list(fighters)}
        self.banner = ("Fight!" if land == "arena" else "{} wakes up!".format(fighters[0].name), 3.0)

    def end_boss_fight(self):
        if self.boss_fight:
            self.wild = [c for c in self.wild if c not in self.boss_fight["critters"]]
            self.boss_fight = None

    def beat_guardian(self):
        land = self.boss_fight["land"]
        self.sound.play("fanfare")
        self.boss_fight = None
        if land == "star":
            if "star" not in self.gems:
                self.gems.append("star")
                self.add_critter(Critter("aurorix", FINAL_GUARDIAN["level"]))
                self.banner = ("Aurorix is your friend!", 5.0)
            else:
                self.won = True
                self.add_critter(Critter("hushmaw", LAST_BOSS["level"]))
                self.banner = ("Hushmaw sits down...", 5.0)     # check_story() shows the ending
        elif "star" in self.gems and land in AROUND:
            self.gems.append("echo " + land)
            self.banner = ("The guardian of {} can sing again!".format(LANDS[land]["name"]), 5.0)
        elif land == "arena":
            self.track("beat", "arena")
            prize = 20 + 3 * max(c.level for c in self.squad())
            self.give("coin", prize)
            self.banner = ("You won the match!  +{} coins".format(prize), 4.0)
        elif land.startswith("cave "):
            cave = self.world.cave
            self.track("cleared", cave)
            x, y = self.world.end
            self.world.put((x, y), {"kind": "chest", "loot": dict(DUNGEONS[cave]["treasure"])})
            self.world.put((x, y - 2), {"kind": "portal"})
            self.banner = ("{} cleared! Open the treasure!".format(DUNGEONS[cave]["name"]), 5.0)
        else:
            self.gems.append(land)
            gem = LANDS[land]["guardian"]["gem"]
            self.banner = ("You won the {}!  ({} of {})".format(gem, len(self.gems), len(AROUND)), 5.0)
            self.give("spirit_dust", 3, quiet=True)
        self.say(self.banner[0], "gold")
        self.heal_team()
        self.save()

    # ================================================================ catching
    def catch_target(self):
        """The wild critter you're most likely aiming at."""
        mx, my = self.painter.mouse_in_world()
        p = self.player
        near = [c for c in self.wild if not c.trapped and distance(c.x, c.y, p.x, p.y) < 7.5 * TILE]
        for c in near:
            if self.painter.mouse_used and distance(c.x, c.y - 14, mx, my) < 26:
                return c
        # Dizzy critters first, then ones in the fight, then the closest.
        return min(near, key=lambda c: (c.awake, not c.angry, distance(c.x, c.y, p.x, p.y)), default=None)

    def best_charm(self):
        if self.holding() in CHARMS:
            return self.holding()
        return next((c for c in CHARMS if self.count(c)), None)

    def throw_charm(self):
        charm, target = self.best_charm(), self.catch_target()
        if charm is None:
            self.say("No charms left! Craft some with C (grass fiber + berry).", "bad")
        elif target is None:
            self.say("No wild critter close enough.")
        elif self.boss_fight and target in self.boss_fight["critters"]:
            self.say("Guardians can't be caught!", "bad")
        elif not any(t["target"] is target for t in self.throws):
            self.take(charm)
            self.player.act("throw", 0.3)
            self.sound.play("throw")
            self.throws.append({"x": self.player.x, "y": self.player.y - 18, "target": target, "charm": charm})

    def update_catching(self, dt):
        for throw in list(self.throws):
            target = throw["target"]
            gap = distance(throw["x"], throw["y"], target.x, target.y - 12)
            step = 420 * dt
            if target not in self.wild:
                self.throws.remove(throw)
                self.give(throw["charm"])               # it left: you get the charm back
            elif gap > step:
                throw["x"] += (target.x - throw["x"]) / gap * step
                throw["y"] += (target.y - 12 - throw["y"]) / gap * step
            else:
                self.throws.remove(throw)
                target.trapped = True
                self.sound.play("wobble")
                chance = target.catch_chance(ITEMS[throw["charm"]]["charm"])
                self.traps.append({"critter": target, "charm": throw["charm"], "time": 1.5,
                                   "works": random.random() < chance})
        for trap in list(self.traps):
            trap["time"] -= dt
            if trap["time"] > 0:
                continue
            self.traps.remove(trap)
            c = trap["critter"]
            c.trapped = False
            if c not in self.wild:
                continue
            if trap["works"]:
                self.wild.remove(c)
                new = self.dex.get(c.species) != "caught"
                self.sound.play("caught")
                self.poof(c.x, c.y - 12, (255, 226, 110), 24)
                self.banner = ("You caught {}!".format(c.name) + ("  New!" if new else ""), 3.0)
                self.say(self.banner[0], "gold")
                c.reset()
                c.hp = max(c.hp, c.max_hp * 0.5)
                self.track("tamed", c.species)
                self.track("tamed_in", self.world.land_at(c.x, c.y))
                self.add_critter(c)
            else:
                self.sound.play("pop")
                self.float_text("Popped out!", c.x, c.y - 40, "bad")
                if c.awake:
                    self.make_angry(c)
                else:
                    c.dizzy = max(c.dizzy, 4)

    # ================================================================ mining, building, using
    def facing_tile(self):
        """The tile in front of you, or the one under your feet (for tall grass)."""
        dx, dy = FACING[self.player.facing]
        tx, ty = self.player.tile
        front = (tx + dx, ty + dy)
        under = self.world.thing_at((tx, ty))
        if self.world.thing_at(front) is None and under and under["kind"] not in ("wood_floor", "soil") and not is_crop(under["kind"]):
            return tx, ty
        return front

    def mouse_tile(self):
        mx, my = self.painter.mouse_in_world()
        pos = int(mx // TILE), int(my // TILE)
        x, y = self.world.tile_center(*pos)
        close = distance(x, y, self.player.x, self.player.y) < settings.REACH * TILE
        return pos if close else None

    def start_hit(self, pos):
        """SPACE or left click: lift your tool. update_player calls hit() when it lands."""
        if self.player.swing > 0:
            return
        thing = self.world.thing_at(pos) if pos else None
        soft = thing and THINGS[thing["kind"]].get("tier") == 0         # wood and plants: use an axe
        self.sound.play("swing")
        self.player.act("hit", HIT_SECONDS, pos, None if self.tier() == 0 else "axe" if soft else "pick")

    def hit(self, pos):
        """The tool lands: bonk a critter, or chop / mine a tile."""
        p = self.player
        dx, dy = FACING[p.facing]
        ahead = (p.x + dx * 22, p.y + dy * 22)
        near = [c for c in self.wild if c.awake and not c.trapped and distance(c.x, c.y, *ahead) < 34]
        if near:
            target = min(near, key=lambda c: distance(c.x, c.y, *ahead))
            power = TRAINER_HIT[self.tier()]
            self.sound.play("bonk")
            self.float_text(str(power), target.x, target.y - 28)
            self.hurt_critter(target, power)
            return
        thing = self.world.thing_at(pos) if pos else None
        if thing is None:
            return
        info = THINGS[thing["kind"]]
        if "hp" not in info or not self.world.editable:   # a building, or someone else's shop!
            return
        if pos == p.tile and thing["kind"] == "wood_floor":
            return                                        # don't saw off the branch you sit on!
        if self.tier() < info["tier"]:
            need = next(i for i, d in ITEMS.items() if d.get("tier") == info["tier"])
            self.sound.play("nope")
            self.float_text("Needs a " + ITEMS[need]["name"], p.x, p.y - 44, "bad")
            return
        power = MINING_POWER[self.tier()] * (2 if self.helper() == "rock" else 1)
        self.digging[pos] = self.digging.get(pos, 0) + power
        x, y = self.world.tile_center(*pos)
        self.poof(x, y - 6, CHIPS.get(thing["kind"], (150, 146, 150) if info["tier"] else (190, 140, 90)), 6)
        broken = self.digging[pos] >= info["hp"]
        soft = thing["kind"] in ("bush", "tall_grass", "cactus")
        self.sound.play("rustle" if soft else "break" if broken else "clink" if info["tier"] else "chop")
        if broken:
            del self.digging[pos]
            self.world.break_thing(pos)
            double = 2 if self.helper() == "leaf" and info.get("regrow") and thing["kind"] != "rock" else 1
            for item, amount in info["drops"].items():
                self.give(item, amount * double)
                self.track("dug", item, amount * double)

    def use(self, pos):
        """E or right click: use what's in front of you, or what you're holding."""
        thing = self.world.thing_at(pos) if pos else None
        kind = thing["kind"] if thing else None
        if kind in ("nest", "planter", "chest", "shrine", "totem") or is_crop(kind):
            self.player.act("reach", 0.35, pos)
        if kind in ("workbench", "furnace"):
            self.open_menu("Craft", self.craft_choices)
        elif kind == "nest":
            self.heal_team()
            self.player.health = settings.MAX_HEALTH
            self.sound.play("heal")
            self.say("Everyone feels great!", "good")
        elif kind == "bed":
            self.sleep()
        elif kind == "planter":
            if thing["ripe_in"] > 0:
                self.say("The berries need {} more seconds.".format(int(thing["ripe_in"])))
            else:
                self.give("berry", 6 if self.helper() == "leaf" else 3)
                self.world.put(pos, {"kind": "planter", "ripe_in": settings.PLANTER_SECONDS})
        elif is_crop(kind):
            self.use_crop(pos, thing)
        elif kind == "shrine":
            self.challenge(thing["land"])
        elif kind == "star_gate":
            self.challenge("star")
        elif kind == "totem":
            self.challenge(self.world.name)
        elif kind in DOORS:
            self.enter(thing)
        elif kind == "chest":
            self.world.put(pos, {"kind": "chest_open"})
            self.track("opened", "chest")
            self.sound.play("treasure")
            for item, amount in thing["loot"].items():
                self.give(item, amount, quiet=True)
            self.say("Treasure!  " + ", ".join("{} {}".format(n, ITEMS[i]["name"])
                                               for i, n in thing["loot"].items()), "gold")
        elif kind == "counter":
            self.talk(thing["who"])
        elif self.holding():
            self.use_item(self.holding(), pos)

    def talk(self, who):
        if who == "shop":
            self.visit(who, "Shop", lambda: self.open_menu("Shop", self.shop_choices))
        elif who == "clinic":
            self.visit(who, "Buy seeds and tools", lambda: self.open_menu("Seeds", self.seed_choices))
        elif who == "arena":
            self.visit(who, "Fight a match!", lambda: (self.close_menus(), self.challenge("arena")))
        else:
            self.say("Elder: " + random.choice(ELDER_SAYS))
            self.visit(who, "Jobs", lambda: self.open_menu("Jobs", self.job_choices, side=False))
            if self.gift_day != self.day:               # one present every day
                self.gift_day = self.day
                item = random.choice(["charm", "potion", "berry_pie", "treat"])
                self.give(item, 2)
                self.say("Elder: And here is a little present for today.", "gold")

    def use_item(self, item, pos=None):
        info = ITEMS[item]
        p = self.player
        if "tool" in info:
            if info["tool"] == "water":
                p.act("water", 0.5, pos)
            (self.till if info["tool"] == "till" else self.water)(pos)
        elif "seed" in info:
            self.plant(item, pos)
        elif "place" in info:
            self.build(item, pos)
        elif "charm" in info:
            self.throw_charm()
        elif "food" in info:
            if p.hunger > settings.MAX_HUNGER - 3:
                self.say("You're full!")
                return
            p.hunger = min(settings.MAX_HUNGER, p.hunger + info["food"])
            p.health = min(settings.MAX_HEALTH, p.health + info["food"] / 3)
            self.take(item)
            p.act("eat", 0.6)
            self.sound.play("eat")
            self.float_text("Yum!", p.x, p.y - 44, "good")
        elif "care" in info:
            hurt = [c for c in self.team if c.awake and c.hp < c.max_hp]
            if not hurt:
                self.say("Nobody needs a potion right now.")
                return
            c = min(hurt, key=lambda c: c.hp / c.max_hp)
            c.hp = min(c.max_hp, c.hp + c.max_hp * info["care"])
            self.take(item)
            self.sound.play("heal")
            self.say("{} feels better!".format(c.name), "good")
        elif "wakes" in info:
            asleep = [c for c in self.team if not c.awake]
            if not asleep:
                self.say("Everyone is already awake.")
                return
            for c in asleep:
                c.hp, c.faint_time = c.max_hp * 0.6, 0.0
            self.take(item)
            self.sound.play("heal")
            self.say("Rise and shine!", "good")
        elif "xp" in info:
            if not self.team[0].awake:
                self.say("{} is asleep.".format(self.team[0].name))
                return
            self.take(item)
            self.give_xp(self.team[0], info["xp"] * self.team[0].level)
            self.sound.play("eat")
            self.say("{} loved the treat!".format(self.team[0].name), "good")

    def build(self, item, pos):
        kind = ITEMS[item]["place"]
        world = self.world
        if pos is None or not world.in_bounds(*pos) or world.thing_at(pos):
            return
        if not world.editable:
            self.say("You can't build in here.", "bad")
            return
        if kind == "cabin":
            self.build_cabin(pos)
            return
        ground = world.ground[pos[1]][pos[0]]
        if ground in ("lava", "water") and kind != "wood_floor":
            self.say("You can't build that there.", "bad")
            return
        if THINGS[kind]["solid"]:
            # Keep feet out of walls: check the trainer AND every critter.
            box = pygame.Rect(pos[0] * TILE, pos[1] * TILE, TILE, TILE).inflate(16, 10)
            if any(box.collidepoint(w.x, w.y) for w in [self.player] + self.wild):
                self.float_text("Someone is in the way!", self.player.x, self.player.y - 44, "bad")
                return
        self.player.act("reach", 0.3, pos)
        world.put(pos, {"kind": kind, "ripe_in": settings.PLANTER_SECONDS} if kind == "planter" else {"kind": kind})
        self.take(item)
        self.track("placed", kind)
        self.sound.play("place")

    def build_cabin(self, pos):
        """A cabin fills 3 x 2 tiles. Its door is on the tile you point at."""
        world = self.world
        tiles = world.building_tiles(*pos)
        feet = {self.player.tile} | {c.tile for c in self.wild}
        if world.kind != "island" or any(
                world.thing_at(t) or world.ground[t[1]][t[0]] not in ("land", "path") or t in feet for t in tiles):
            self.say("A cabin needs an empty space, 3 tiles wide and 2 tall.", "bad")
            return
        for tile in tiles:
            world.put(tile, {"kind": "wall_part"})
        world.put(pos, {"kind": "cabin", "to": "cabin {} {}".format(*pos)})
        self.take("cabin")
        self.track("placed", "cabin")
        self.sound.play("craft")
        self.say("Your very own cabin! Walk in through the door.", "gold")

    def sleep(self):
        self.home = [self.world.name, self.player.x, self.player.y]
        if not self.night and settings.DAY_LENGTH - self.phase > 20:
            self.say("This is home now! Come back at night to sleep.", "good")
            return
        if self.in_fight():
            self.say("You can't sleep during a fight!", "bad")
            return
        self.heal_team()
        self.player.health = settings.MAX_HEALTH
        self.wild = []
        self.next_morning()

    def next_morning(self):
        self.day += 1
        self.sound.play("morning")
        self.grow_crops()
        self.night, self.phase = False, 0.0
        self.banner = ("Good morning! Day {}".format(self.day), 3.0)
        self.save()

    def craft(self, item):
        recipe = RECIPES[item]
        if not self.can_craft(item):
            return
        for part, amount in recipe["cost"].items():
            self.take(part, amount)
        self.items[item] = self.count(item) + recipe.get("makes", 1)
        self.track("made", item)
        self.sound.play("craft")
        self.painter.notice = "Made {}!".format(ITEMS[item]["name"])

    def at_station(self, station):
        return station == "hand" or self.world.near_thing(self.player.x, self.player.y, station)

    def can_craft(self, item):
        recipe = RECIPES[item]
        return self.at_station(recipe["at"]) and all(self.count(i) >= n for i, n in recipe["cost"].items())

    # ================================================================ menus
    def open_menu(self, title, choices, side=True):
        self.painter.notice = ""
        self.menus.append({"title": title, "choices": choices, "index": 0, "side": side})

    def back(self):
        self.painter.notice = ""
        if self.menus and self.menus[-1]["side"] == "story":
            return                                          # ESC can't skip the story by accident
        if len(self.menus) > 1 or (self.menus and self.state == "play"):
            self.menus.pop()

    def close_menus(self):
        self.menus = []

    def to_title(self):
        self.state = "title"
        self.menus = []
        self.open_menu("", self.title_choices, side=False)

    def title_choices(self):
        return [{"label": "New Game", "do": lambda: self.open_menu("Pick a slot", self.new_slots, side=False)},
                {"label": "Continue", "do": lambda: self.open_menu("Continue", self.load_slots, side=False)},
                {"label": "How to Play", "do": self.open_help},
                {"label": "Quit", "do": self.quit}]

    def open_help(self):
        self.open_menu("How to Play", lambda: [{"label": "Got it!", "do": self.back}], side="help")

    def slot_note(self, slot):
        data = save_system.load_game(slot)
        if data is None:
            return "Broken save" if save_system.slot_exists(slot) else "Empty"
        try:
            return "Day {} - {} gems - {} critters - {}".format(
                data["clock"]["day"], len(data["gems"]), len(data["team"]) + len(data["ranch"]), data["saved_at"])
        except (KeyError, TypeError):
            return "Broken save"

    def new_slots(self):
        def pick(slot):
            if save_system.slot_exists(slot):           # never wipe an old game by accident!
                self.open_menu("Replace this saved game?", lambda: [
                    {"label": "No, keep it", "do": self.back},
                    {"label": "Yes, start over", "do": lambda: self.pick_starter(slot)}], side=False)
            else:
                self.pick_starter(slot)
        return [{"label": "Slot {}".format(s), "note": self.slot_note(s), "do": lambda s=s: pick(s)}
                for s in save_system.SLOTS]

    def load_slots(self):
        return [{"label": "Slot {}".format(s), "note": self.slot_note(s), "on": save_system.load_game(s) is not None,
                 "do": lambda s=s: self.load(s)} for s in save_system.SLOTS]

    def pick_starter(self, slot):
        """You don't choose your first friend: you find one who needs help."""
        starter = random.choice(STARTERS)
        name = CRITTERS[starter]["name"]
        self.new_game(slot, starter)
        self.tell("A Cry in the Grass", [
            (starter, "Something small is shivering in the tall grass. It is a {}, lost and very hungry.".format(name)),
            (starter, "You share your lunch. It eats every crumb, then curls up on your boot. "
                      "It looks like {} is staying with you.".format(name)),
            (None, "You have a Hoe, a Watering Can and some Turnip Seeds. Press 1-9 to hold one, then E. "
                   "Water your crops and sleep, and they will grow.")], self.close_menus)

    def book_choices(self):
        """Every bit of story you have found so far, to read again."""
        found = []
        for number, chapter in enumerate(CHAPTERS[:self.chapter + 1]):
            done = [page for i, q in enumerate(QUESTS[:self.quest]) if chapter_number(i) == number for page in q["after"]]
            found.append((chapter["title"], chapter["pages"] + done))
        for title, species, words in TALES[:self.stats.get("did job", 0) // JOBS_PER_TALE]:
            found.append((title, [(species, words)]))
        if self.song:
            found.append(("The End", ENDING + [("hushmaw", SONGS.get(self.song, ""))] + LAST_PAGES + [(None, self.credits())]))
        return [{"label": title, "do": lambda t=title, p=pages: self.tell(t, p, lambda: None)} for title, pages in found]

    def pause_choices(self):
        return [{"label": "Keep playing", "note": "played " + self.play_time(), "do": self.close_menus},
                {"label": "Story Book", "do": lambda: self.open_menu("Story Book", self.book_choices, side=False)},
                {"label": "Save", "do": lambda: (self.save(), self.close_menus())},
                {"label": "How to Play", "do": self.open_help},
                {"label": "Music", "note": "on" if self.sound.music else "off", "do": lambda: self.switch("music")},
                {"label": "Sounds", "note": "on" if self.sound.effects else "off", "do": lambda: self.switch("effects")},
                {"label": "Full screen", "note": "F11", "do": self.full_screen},
                {"label": "Save and go to title", "do": lambda: (self.save(), self.to_title())}]

    def craft_choices(self):
        choices = []
        for item, recipe in RECIPES.items():
            here = self.at_station(recipe["at"])
            lines = [ABOUT.get(item, "You need this to craft other things."), ""]
            lines += ["{} {}  (you have {})".format(n, ITEMS[i]["name"], self.count(i))
                      for i, n in recipe["cost"].items()]
            if not here:
                lines += ["", "Stand next to a {}!".format(ITEMS[recipe["at"]]["name"])]
            makes = recipe.get("makes", 1)
            choices.append({"label": ITEMS[item]["name"] + (" x{}".format(makes) if makes > 1 else ""),
                            "icon": item, "on": self.can_craft(item), "lines": lines,
                            "note": "have {}".format(self.count(item)) if self.count(item) else
                                    "" if here else ITEMS[recipe["at"]]["name"].lower(),
                            "do": lambda item=item: self.craft(item)})
        choices.sort(key=lambda c: not c["on"])          # things you can make come first
        return choices

    def shop_choices(self):
        coins = self.count("coin")
        head = "You have {} coins.".format(coins)

        def buy(item):
            self.take("coin", PRICES[item])
            self.give(item, quiet=True)
            self.painter.notice = "You bought {}!".format(ITEMS[item]["name"])

        def sell(item):
            self.take(item)
            self.give("coin", PRICES[item] // 2, quiet=True)
            self.painter.notice = "Sold {} for {} coins.".format(ITEMS[item]["name"], PRICES[item] // 2)

        def page(verb):
            choices = []
            for item, price in PRICES.items():
                if verb == "sell":
                    price //= 2
                    if not self.count(item) or price == 0:
                        continue
                choices.append({"label": ITEMS[item]["name"], "icon": item, "note": "{} coins".format(price),
                                "on": verb == "sell" or self.count("coin") >= price,
                                "lines": [ABOUT.get(item, "Useful for crafting."), "",
                                          "You have {} of these.".format(self.count(item)),
                                          "You have {} coins.".format(self.count("coin"))],
                                "do": lambda item=item: (buy if verb == "buy" else sell)(item)})
            return choices or [{"label": "Nothing to sell", "do": self.back}]
        return [{"label": "Buy", "lines": [head], "icon": "coin", "do": lambda: self.open_menu("Buy", lambda: page("buy"))},
                {"label": "Sell", "lines": [head, "Selling pays half the price."], "icon": "coin",
                 "do": lambda: self.open_menu("Sell", lambda: page("sell"))},
                {"label": "Goodbye!", "lines": [head], "icon": "coin", "do": self.close_menus}]

    def bag_choices(self):
        def use(item):
            if any(k in ITEMS[item] for k in ("place", "charm", "tool", "seed")):
                self.selected = self.hotbar().index(item)
                self.close_menus()
                self.say("Holding {}. Press E to use it.".format(ITEMS[item]["name"]))
            else:
                self.use_item(item)
        usable = self.hotbar()
        return [{"label": ITEMS[i]["name"], "icon": i, "note": str(self.items[i]), "on": i in usable,
                 "lines": [ABOUT.get(i, "Good for eating!" if "food" in ITEMS[i] else "Useful for crafting.")],
                 "do": lambda i=i: use(i)}
                for i in ITEMS if i in self.items] or [{"label": "Your bag is empty", "do": self.back}]

    def critter_lines(self, c):
        lines = ["Level {}   {} type".format(c.level, c.type),
                 "Health {} / {}".format(int(c.hp), c.max_hp),
                 "XP {} / {}".format(c.xp, c.xp_needed()),
                 "Attack {}   Defense {}   Speed {}".format(
                     *(int(c.info[s] * growth(c.level)) for s in ("attack", "defense", "speed"))), "", "Moves:"]
        for move in ["tackle"] + c.skills():
            stars = c.stars(move)
            lines.append("  {}{}   used {}x".format(MOVES[move]["name"], " +{}".format(stars) if stars else "",
                                                   c.uses.get(move, 0)))
        lines += ["", "Helps: " + HELPERS[c.type]]
        return lines

    def team_choices(self):
        choices = []
        for i, c in enumerate(self.team + self.ranch):
            place = "with you" if i < settings.SQUAD_SIZE else \
                "resting" if i < len(self.team) else "ranch"
            choices.append({"label": "{}  Lv {}".format(c.name, c.level), "note": place, "species": c.species,
                            "lines": self.critter_lines(c), "bar": c.hp / c.max_hp,
                            "do": lambda c=c: self.open_menu(c.name, lambda: self.critter_choices(c))})
        return choices

    def critter_choices(self, c):
        common = {"species": c.species, "lines": self.critter_lines(c)}
        swimming = self.world.ground[self.player.tile[1]][self.player.tile[0]] == "water"

        def move_to(front):
            home = self.team if c in self.team else self.ranch
            home.remove(c)
            if front:
                self.team.insert(0, c)
                if len(self.team) > settings.TEAM_SIZE:
                    self.ranch.append(self.team.pop())
                c.reset()
                c.x, c.y = self.player.x, self.player.y
            else:
                self.ranch.append(c)
            self.back()

        evolves = c.info.get("evolves")
        choices = [{"label": "Come with me!", "on": c is not self.team[0] and not swimming,
                    "do": lambda: move_to(True)}]
        if evolves:
            item = evolves.get("needs")
            ready = c.can_evolve() is not None and (item is None or self.count(item) > 0)

            def do_evolve():
                if item:
                    self.take(item)
                self.evolve(c)
                self.close_menus()
            choices.append({"label": "Evolve!", "on": ready, "do": do_evolve,
                            "note": "level {}{}".format(evolves["level"], " + " + ITEMS[item]["name"] if item else "")})
        choices.append({"label": "Send to the ranch", "do": lambda: move_to(False),
                        "on": c in self.team and len(self.team) > 1 and not swimming})
        choices.append({"label": "Back", "do": self.back})
        return [dict(common, **choice) for choice in choices]

    def dex_choices(self):
        choices = []
        for species, info in CRITTERS.items():
            known = self.dex.get(species)
            lines = ["You haven't met this critter yet."]
            if known:
                where = ", ".join(LANDS[land]["name"] for land in info["lands"]) or "Not found in the wild"
                lines = [info["about"], "", "{} type".format(info["type"]), "Lives in: " + where,
                         "Seen: " + {"any": "day and night"}.get(info["when"], info["when"])]
                if "evolves" in info:
                    lines.append("Evolves at level {}".format(info["evolves"]["level"]))
            choices.append({"label": info["name"] if known else "???", "note": known or "", "species": species,
                            "hidden": not known, "lines": lines, "do": lambda: None})
        return choices

    @staticmethod
    def fit_window():
        """Make the window as big as looks good on this computer."""
        wide, tall = pygame.display.get_desktop_sizes()[0]
        zoom = 0.85 * min(wide / settings.SCREEN_WIDTH, tall / settings.SCREEN_HEIGHT)
        if zoom > 1:
            with warnings.catch_warnings():             # pygame wants to rename this one day
                warnings.simplefilter("ignore")
                window = pygame.Window.from_display_module()
            window.size = int(settings.SCREEN_WIDTH * zoom), int(settings.SCREEN_HEIGHT * zoom)
            window.position = pygame.WINDOWPOS_CENTERED

    def switch(self, what):
        """Turn the music or the sounds on or off."""
        setattr(self.sound, what, not getattr(self.sound, what))

    def full_screen(self):
        try:
            pygame.display.toggle_fullscreen()
            if not pygame.display.is_fullscreen():
                self.fit_window()
        except pygame.error:
            self.say("This computer can't do full screen.", "bad")

    def quit(self):
        if self.world is not None and self.state != "title":
            self.save()
        pygame.quit()
        sys.exit()

    # ================================================================ events
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            if event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
                self.painter.mouse_used = True
            if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                self.full_screen()
            elif self.menus:
                self.menu_event(event)
            elif self.state == "play" and self.evolving:
                if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN) and self.evolving[0][2] > 1:
                    self.sound.stop("evolve")
                    self.evolving.pop(0)                # seen it before? skip it
            elif self.state == "map":
                if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    self.state = "play"
            else:
                self.play_event(event)

    def menu_event(self, event):
        menu = self.menus[-1]
        choices = menu["choices"]()
        n = len(choices)
        menu["index"] = before = min(menu["index"], n - 1)
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                menu["index"] = (menu["index"] - 1) % n
                self.sound.play("tick")
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                menu["index"] = (menu["index"] + 1) % n
                self.sound.play("tick")
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_e):
                self.pick(choices[menu["index"]])
            elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                self.back()
        elif event.type == pygame.MOUSEWHEEL:
            menu["index"] = max(0, min(n - 1, menu["index"] - event.y))
        elif event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            for i, rect in self.painter.rows:
                if i < n and rect.collidepoint(event.pos) and i != before:
                    self.sound.play("tick")
                if i < n and rect.collidepoint(event.pos):
                    menu["index"] = i
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        self.pick(choices[i])
                    return

    def pick(self, choice):
        self.sound.play("select" if choice.get("on", True) else "nope")
        if choice.get("on", True):
            choice["do"]()

    def play_event(self, event):
        if event.type == pygame.KEYDOWN:
            key = event.key
            if key == pygame.K_e:
                self.use(self.facing_tile())
            elif key == pygame.K_q:
                self.throw_charm()
            elif key == pygame.K_c:
                self.open_menu("Craft", self.craft_choices)
            elif key in (pygame.K_t, pygame.K_TAB):
                self.open_menu("Your Critters", self.team_choices)
            elif key == pygame.K_r:
                self.next_friend()
            elif key == pygame.K_b:
                self.open_menu("Bag", self.bag_choices)
            elif key == pygame.K_k:
                self.open_menu("Critter Book", self.dex_choices)
            elif key == pygame.K_m and self.world.kind != "room":
                self.painter.build_map()
                self.state = "map"
            elif key == pygame.K_j:
                self.open_menu("Jobs", self.job_choices, side=False)
            elif key == pygame.K_F5:
                self.save()
            elif key in (pygame.K_ESCAPE, pygame.K_p):
                self.open_menu("Paused", self.pause_choices, side=False)
            elif self.in_fight() and pygame.K_1 <= key <= pygame.K_4:
                self.use_skill(key - pygame.K_1)
            elif pygame.K_1 <= key <= pygame.K_9:
                self.selected = self.painter.bar_start + key - pygame.K_1
        elif event.type == pygame.MOUSEWHEEL and self.hotbar():
            self.selected = (self.selected - event.y) % len(self.hotbar())
        elif event.type == pygame.MOUSEBUTTONDOWN and self.painter.skill_at(event.pos) is not None:
            if event.button == 1:
                self.use_skill(self.painter.skill_at(event.pos))
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            self.face_mouse()
            self.use(self.mouse_tile())

    def face_mouse(self):
        mx, my = self.painter.mouse_in_world()
        dx, dy = mx - self.player.x, my - self.player.y
        if abs(dx) > abs(dy):
            self.player.facing = "right" if dx > 0 else "left"
        else:
            self.player.facing = "down" if dy > 0 else "up"

    # ================================================================ update
    def update(self, dt):
        self.time += dt
        if self.state != "title":
            self.played += dt
        if self.state != "play" or self.menus:
            return
        if self.evolving:                               # everybody stops to watch
            self.evolving[0][2] += dt
            if self.evolving[0][2] > EVOLVE_SECONDS:
                self.evolving.pop(0)
            return
        self.update_player(dt)
        self.update_clock(dt)
        self.update_spawns(dt)
        for c in list(self.wild):
            self.update_wild(c, dt)
        for i, c in enumerate(self.team):
            self.update_friend(i, c, dt)
        self.spread_out(dt)
        self.update_shots(dt)
        self.update_catching(dt)
        self.update_effects(dt)
        self.world.update(dt, {self.player.tile} | {c.tile for c in self.wild + self.squad()})
        self.chore_wait -= dt
        if self.chore_wait <= 0:
            self.chore_wait = 1.5
            self.farm_help()
        self.check_job()
        self.check_quests()
        self.check_story()
        if self.boss_fight and distance(self.player.x, self.player.y, *self.boss_fight["spot"]) > 16 * TILE:
            self.end_boss_fight()
            self.say("The guardian went back to sleep.")
        if self.player.health <= 0:
            self.player_faints()

    def update_player(self, dt):
        p = self.player
        keys = pygame.key.get_pressed()
        dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
        p.moving = bool(dx or dy)
        if p.moving:
            if dx:
                p.facing = "right" if dx > 0 else "left"
            if dy and not dx:
                p.facing = "down" if dy > 0 else "up"
            step = settings.PLAYER_SPEED * dt * (0.7071 if dx and dy else 1)
            step *= 1.3 if self.helper() == "spark" else 1
            y_before, tile_before = p.y, p.tile
            p.move(self.world, dx * step, dy * step, swim=self.helper() == "water")
            under = self.world.thing_at(p.tile)
            if under and under["kind"] in STEP_ON and p.tile != tile_before:
                self.step_on(under["kind"])
                return
            if dy < 0 and p.y == y_before:                  # walking up into a door opens it
                front = self.world.thing_at((p.tile[0], p.tile[1] - 1))
                if front and front["kind"] in DOORS:
                    self.enter(front)
                    return
            p.walk_time += dt
        p.hurt = max(0.0, p.hurt - dt)
        before, p.swing = p.swing, max(0.0, p.swing - dt)
        if p.action == "hit" and before > p.swing_time / 2 >= p.swing:
            self.hit(p.aim)                                 # now it lands!
        if keys[pygame.K_SPACE]:
            self.start_hit(self.facing_tile())
        elif pygame.mouse.get_pressed()[0] and self.painter.skill_at(pygame.mouse.get_pos()) is None:
            if p.swing <= 0:
                self.face_mouse()
            self.start_hit(self.mouse_tile())

        p.hunger = max(0.0, p.hunger - settings.HUNGER_PER_SECOND * dt)
        if p.hunger <= 0:
            p.health -= settings.STARVING_DAMAGE * dt
        elif p.hunger > 50 and not self.in_fight():
            p.health = min(settings.MAX_HEALTH, p.health + settings.REGEN_PER_SECOND * dt)
        if self.helper() == "star":
            p.health = min(settings.MAX_HEALTH, p.health + 2 * dt)

        land = self.world.land_at(p.x, p.y)
        if land != self.land_name:
            self.land_name = land
            low, high = self.world.levels or LANDS[land]["levels"]
            name = LANDS[land]["name"]
            if self.world.kind == "dungeon":
                name = "{}, floor {}".format(DUNGEONS[self.world.cave]["name"], self.world.floor)
            self.banner = (name + ("" if self.world.kind == "room" else "   (wild level {}-{})".format(low, high)), 3.0)
            self.weather_warned = False
        weather = LANDS[land]["weather"]
        safe = (weather is None or (weather == "cold" and (self.count("warm_coat") or self.helper() == "fire"))
                or (weather == "hot" and (self.count("lava_boots") or self.helper() == "ice")))
        if not safe:
            p.health -= settings.WEATHER_DAMAGE * dt
            if not self.weather_warned:
                self.weather_warned = True
                self.say({"cold": "Brrr! You need a Warm Coat, or a fire critter in front.",
                          "hot": "Too hot! You need Lava Boots, or an ice critter in front."}[weather], "bad")
        self.world.explore_around(*p.tile, radius=9 if self.world.kind == "island" else 5)

    def update_clock(self, dt):
        self.phase += dt
        if self.phase < (settings.NIGHT_LENGTH if self.night else settings.DAY_LENGTH):
            return
        if self.night:
            self.next_morning()
        else:
            self.night, self.phase = True, 0.0
            self.sound.play("night")
            self.banner = ("Night falls... stay near the light!", 3.0)

    def update_spawns(self, dt):
        self.spawn_wait -= dt
        if self.spawn_wait > 0 or self.world.kind == "room":
            return
        self.spawn_wait = 1.2
        p = self.player
        guards = self.boss_fight["critters"] if self.boss_fight else []
        self.wild = [c for c in self.wild if c in guards or c.trapped
                     or distance(c.x, c.y, p.x, p.y) < 27 * TILE]
        if len(self.wild) - len(guards) >= settings.WILD_CRITTERS or self.boss_fight:
            return
        tile = self.world.random_open_tile(random, p.tile, 17, 25)      # just off the screen
        if tile is None:
            return
        x, y = self.world.tile_center(*tile)
        land_name = self.world.land_at(x, y)
        land = LANDS[land_name]
        now = "night" if self.night else "day"
        level = random.randint(*(self.world.levels or land["levels"]))
        kinds = self.world.species or [s for s, info in CRITTERS.items() if land_name in info["lands"] and info["when"] in ("any", now)]
        if not kinds or self.world.near_light(x, y):
            return
        hush = self.hush()
        if hush:
            level = max(level, random.randint(hush - 6, hush))
        # Easy-to-catch critters are also the most common ones.
        species = random.choices(kinds, [CRITTERS[s]["catch"] + 0.1 for s in kinds])[0]
        while "evolves" in CRITTERS[species] and level > CRITTERS[species]["evolves"]["level"] and random.random() < 0.6:
            species = CRITTERS[species]["evolves"]["into"]          # a grown-up one!
        c = Critter(species, level, x, y, wild=True)
        c.bold = random.random() < land["bold"] + (0.35 if self.night and self.world.kind == "island" else 0)
        self.wild.append(c)

    def update_wild(self, c, dt):
        p = self.player
        if c.trapped:
            return
        c.tick(dt)
        if not c.awake:
            c.dizzy -= dt
            if c.dizzy <= 0:
                self.poof(c.x, c.y - 12, (240, 240, 250))
                self.wild.remove(c)
            return
        gap = distance(c.x, c.y, p.x, p.y)
        guard = self.boss_fight and c in self.boss_fight["critters"]
        if gap < 9 * TILE:
            self.dex.setdefault(c.species, "seen")
        if c.angry:
            sees = self.world.clear_line(c.x, c.y, p.x, p.y)
            c.lost = 0 if sees else getattr(c, "lost", 0) + dt
            if (gap > 11 * TILE or c.lost > 4) and not guard:
                c.angry = False                             # you got away, or hid behind a wall!
                c.lost = 0
                return
            friends = [f for f in self.squad() if f.awake]
            target = min(friends, key=lambda f: distance(c.x, c.y, f.x, f.y), default=p)
            # They only turn on YOU if you stand much closer. With fewer critters out to
            # protect you they must be even closer, or every fight would be about the trainer.
            if gap < distance(c.x, c.y, target.x, target.y) * 0.2 * settings.SQUAD_SIZE:
                target = p
            c.fight(dt, self, target)
            return
        c.hp = min(c.max_hp, c.hp + c.max_hp * 0.05 * dt)
        if getattr(c, "bold", False) and gap < 5 * TILE and self.helper() != "shadow" \
                and not self.world.near_light(p.x, p.y) and self.world.clear_line(c.x, c.y, p.x, p.y):
            c.angry = True
            self.sound.play("alert")
            self.sound.play("cry " + c.species)
            self.float_text("!", c.x, c.y - 40, "bad")
            return
        c.wander(self.world, dt)

    def update_friend(self, i, c, dt):
        p = self.player
        c.tick(dt)
        if not c.awake:
            c.faint_time -= dt
            if c.faint_time <= 0:
                c.hp = c.max_hp * 0.3
                c.x, c.y = p.x, p.y
                self.say("{} woke up!".format(c.name), "good")
                if not self.team[0].awake:
                    self.next_friend()
            return
        fighting = self.in_fight()
        if not fighting:
            c.hp = min(c.max_hp, c.hp + c.max_hp * settings.REST_HEAL * dt)
        if i >= settings.SQUAD_SIZE:
            return                                          # resting: not out in the world
        gap = distance(c.x, c.y, p.x, p.y)
        if gap > 12 * TILE:                                 # lost! hop back to the trainer
            c.x, c.y = p.x, p.y
            self.poof(c.x, c.y - 10, (240, 240, 250), 6)
            return
        # Friends can always swim, so they never get stuck behind a pond.
        enemies = [e for e in self.enemies_of(c) if e.guard or distance(c.x, c.y, e.x, e.y) < 3 * TILE
                   or self.world.clear_line(c.x, c.y, e.x, e.y)]
        if enemies:
            c.fight(dt, self, min(enemies, key=lambda e: distance(c.x, c.y, e.x, e.y)), swim=True)
            return
        c.order = None
        if gap > 38 + 24 * i:
            c.step_to(self.world, p.x, p.y, max(c.speed(), 190) if gap > 110 else 155, dt, swim=True)

    def spread_out(self, dt):
        """Critters gently push each other apart, so they don't stand in one pile."""
        crowd = [c for c in self.wild + self.squad() if c.awake and not c.trapped]
        for c in crowd:
            for other in crowd:
                if other is not c and distance(c.x, c.y, other.x, other.y) < (44 if c.boss or other.boss else 28):
                    c.step_to(self.world, other.x + 0.1, other.y + 0.1, 45, dt, swim=not c.wild, away=True)

    def update_shots(self, dt):
        for shot in list(self.shots):
            shot["x"] += shot["vx"] * dt
            shot["y"] += shot["vy"] * dt
            shot["life"] -= dt
            # +12: shots fly at chest height, but walls are measured at the feet
            if shot["life"] <= 0 or self.world.blocked_at(shot["x"], shot["y"] + 12, swim=True, wild=True):
                self.shots.remove(shot)
                self.poof(shot["x"], shot["y"], shot["colour"], 3)
                continue
            for enemy in self.enemies_of(shot["from"]):
                size = 24 if getattr(enemy, "boss", False) else 15
                if distance(shot["x"], shot["y"] + 12, enemy.x, enemy.y) < size:
                    self.shots.remove(shot)
                    self.land_hit(shot["from"], enemy, shot["move"])
                    break

    def update_effects(self, dt):
        self.shake = max(0.0, self.shake - 2.2 * dt)
        for e in self.effects:
            e[3] += dt
        self.effects = [e for e in self.effects if e[3] < 0.5][-40:]
        for q in self.particles:
            q[0] += q[2] * dt
            q[1] += q[3] * dt
            q[3] += 260 * dt
            q[4] -= dt
        self.particles = [q for q in self.particles if q[4] > 0][-300:]
        for f in self.floaters:
            f[2] -= 34 * dt
            f[3] -= dt
        self.floaters = [f for f in self.floaters if f[3] > 0][-40:]
        for r in self.rings:
            r[2] += dt * BURST_RANGE * 3
        self.rings = [r for r in self.rings if r[2] < BURST_RANGE]
        for m in self.messages:
            m[2] -= dt
        self.messages = [m for m in self.messages if m[2] > 0]
        self.banner = (self.banner[0], max(0.0, self.banner[1] - dt))

    # ================================================================ the main loop
    def run(self):
        slowness = 0.0
        while True:
            # Be kind to small computers: menus need few pictures per second, and if
            # drawing is slow, a steady 30 looks better than a wobbly 60.
            slowness += (self.clock.get_rawtime() - slowness) * 0.05        # milliseconds of work per picture
            fps = settings.FPS if slowness < 13 else 30
            dt = min(self.clock.tick(min(fps, 30) if self.menus or self.state != "play" else fps) / 1000, 0.05)
            self.handle_events()
            self.update(dt)
            self.painter.draw()
            self.sound.update(self)
            pygame.display.flip()
