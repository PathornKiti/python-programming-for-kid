"""
art.py -- what every critter looks like, and the box that keeps all the pictures.
================================================================================

🧒 KID ZONE: change CRITTER_COLOURS and LOOKS as much as you like!

Critters are 3D models. LOOKS says which parts each one is made of, and
CRITTER_COLOURS says how to paint them. Try giving Bumbun blue fur, or bat wings!

    body    round, tall, wide, drop, square or ghost
    tops    cat bunny bear horns antler leaf flame fin crown antenna shroom tuft
            star crystal horn feather bow halo curl none   ("+" puts on two)
    side    wings, bat, fins, arms, leaves, spikes, legs or none
    mark    belly, stripes, spots, mask, plates or none
    age     0 = baby, 1 = teenager, 2 = grown-up

The shapes of the parts are in models.py.
"""
import functools
import math
import random

import pygame

import models
from critters import CRITTERS
from families import add_looks
from lands import LANDS
from settings import TILE
from solid import render

# critter -> five colours: main, shadow, tummy, special bits, little details
CRITTER_COLOURS = {
    "sproutle":   [(134, 200, 96), (92, 156, 70), (222, 240, 176), (64, 150, 62), (246, 150, 150)],
    "thornling":  [(104, 178, 88), (68, 132, 66), (214, 234, 164), (240, 130, 170), (252, 214, 92)],
    "briarbeast": [(78, 142, 78), (48, 100, 60), (190, 214, 140), (232, 90, 130), (252, 214, 92)],
    "cindpup":    [(236, 132, 66), (194, 92, 48), (255, 226, 170), (255, 206, 74), (240, 90, 70)],
    "blazehound": [(216, 88, 48), (160, 56, 40), (255, 214, 150), (255, 184, 56), (255, 236, 140)],
    "infernox":   [(170, 50, 48), (116, 32, 44), (246, 176, 110), (255, 140, 40), (255, 226, 110)],
    "drizzlet":   [(110, 186, 236), (70, 142, 204), (222, 244, 255), (60, 120, 200), (250, 160, 180)],
    "tidefin":    [(74, 150, 216), (46, 108, 176), (206, 236, 250), (46, 206, 200), (250, 220, 110)],
    "torrentusk": [(50, 108, 180), (34, 74, 136), (182, 220, 240), (250, 244, 224), (60, 210, 210)],
    "pebblet":    [(170, 158, 146), (124, 114, 108), (206, 196, 180), (120, 170, 90), (240, 160, 140)],
    "cragmaw":    [(150, 130, 112), (106, 90, 80), (196, 178, 152), (236, 220, 180), (232, 150, 60)],
    "titanox":    [(122, 108, 104), (82, 72, 76), (172, 156, 140), (90, 200, 190), (250, 236, 200)],
    "bumbun":     [(236, 214, 184), (200, 170, 138), (255, 246, 230), (248, 166, 176), (240, 130, 150)],
    "hoppalop":   [(206, 160, 118), (160, 116, 84), (250, 232, 206), (248, 156, 170), (110, 170, 230)],
    "zapkit":     [(250, 214, 78), (212, 164, 44), (255, 246, 196), (90, 80, 100), (250, 140, 110)],
    "voltlynx":   [(244, 188, 44), (194, 134, 30), (255, 240, 180), (64, 60, 92), (110, 220, 255)],
    "flurrit":    [(214, 236, 248), (162, 200, 226), (255, 255, 255), (110, 190, 236), (246, 170, 200)],
    "frostag":    [(170, 210, 236), (112, 160, 204), (240, 250, 255), (90, 220, 240), (250, 250, 255)],
    "gloomoth":   [(138, 110, 180), (98, 74, 140), (214, 196, 238), (196, 160, 232), (180, 255, 220)],
    "duskwing":   [(92, 66, 142), (60, 42, 102), (176, 150, 214), (226, 110, 180), (180, 255, 220)],
    "dunesnap":   [(222, 178, 104), (176, 132, 72), (248, 224, 164), (206, 120, 70), (240, 150, 120)],
    "scorchclaw": [(150, 62, 56), (104, 40, 46), (236, 150, 90), (255, 130, 40), (255, 220, 100)],
    "aurorix":    [(120, 110, 214), (80, 72, 166), (250, 226, 246), (250, 150, 210), (255, 232, 120)],
}

# critter -> (body, tops, side, mark, age)
LOOKS = {
    "sproutle":   ("round", "leaf", "none", "belly", 0),
    "thornling":  ("round", "leaf+horns", "leaves", "belly", 1),
    "briarbeast": ("wide", "leaf+horns", "spikes", "plates", 2),
    "cindpup":    ("round", "cat+tuft", "none", "belly", 0),
    "blazehound": ("tall", "cat+flame", "none", "belly", 1),
    "infernox":   ("round", "horns+flame", "arms", "mask", 2),
    "drizzlet":   ("drop", "curl", "none", "belly", 0),
    "tidefin":    ("drop", "fin", "fins", "belly", 1),
    "torrentusk": ("wide", "fin+horns", "fins", "belly", 2),
    "pebblet":    ("round", "tuft", "none", "none", 0),
    "cragmaw":    ("wide", "horns", "arms", "plates", 1),
    "titanox":    ("square", "horns+crystal", "arms", "plates", 2),
    "bumbun":     ("round", "bunny", "none", "belly", 0),
    "hoppalop":   ("tall", "bunny", "arms", "belly", 1),
    "zapkit":     ("round", "cat", "none", "stripes", 0),
    "voltlynx":   ("tall", "cat+tuft", "none", "stripes", 1),
    "flurrit":    ("round", "cat+tuft", "none", "belly", 0),
    "frostag":    ("tall", "antler", "none", "belly", 1),
    "gloomoth":   ("round", "antenna", "wings", "belly", 0),
    "duskwing":   ("drop", "antenna", "bat", "belly", 1),
    "dunesnap":   ("wide", "horns", "arms", "belly", 0),
    "scorchclaw": ("wide", "horns+flame", "arms", "plates", 1),
    "aurorix":    ("drop", "horns+star", "bat", "belly", 2),
}

add_looks(LOOKS, CRITTER_COLOURS)                  # everybody from families.py

BIG = 256               # the ground is one big picture that repeats every 8 tiles
TURNS = 16              # how many ways a model can look
FRAMES = 8              # pictures in one walk
WIND = 9                # pictures of a plant, from blown left to blown right
PLANTS = {"oak": 2.2, "pine": 2.0, "snow_pine": 2.0, "palm": 3.6, "bush": 3.0, "tall_grass": 9.0}      # how bendy


def ground_picture(colour, spots, blades=None, pebbles=False):
    """Soft, seamless ground: blurry patches, then a few crisp details."""
    rng = random.Random(sum(colour))
    pic = pygame.Surface((BIG, BIG))
    pic.fill(colour)

    def everywhere(draw, x, y):                    # near an edge? then also on the other side
        for dx in (-BIG, 0, BIG):
            for dy in (-BIG, 0, BIG):
                draw(x + dx, y + dy)
    for _ in range(46):
        x, y, w = rng.randrange(BIG), rng.randrange(BIG), rng.randrange(20, 60)
        c = tuple((p + q * 2) // 3 for p, q in zip(rng.choice(spots), colour))
        everywhere(lambda px, py: pygame.draw.ellipse(pic, c, (px, py, w, w * 0.7)), x, y)
    wide = pygame.Surface((BIG * 2, BIG * 2))
    for x in (-BIG // 2, BIG // 2, BIG * 3 // 2):
        for y in (-BIG // 2, BIG // 2, BIG * 3 // 2):
            wide.blit(pic, (x, y))
    pic = pygame.transform.gaussian_blur(wide, 7).subsurface((BIG // 2, BIG // 2, BIG, BIG)).copy()
    for _ in range(90):
        x, y, c = rng.randrange(BIG), rng.randrange(BIG), rng.choice(spots)
        if blades:
            for lean in (-2, 0, 2):
                everywhere(lambda px, py: pygame.draw.aaline(pic, c, (px + lean * 0.5, py), (px + lean, py - 5)), x, y)
        elif pebbles:
            r = rng.choice((1, 2, 2, 3))
            dark = tuple(n * 3 // 4 for n in colour)
            everywhere(lambda px, py: (pygame.draw.ellipse(pic, dark, (px - r, py, r * 2 + 1, r + 2)),
                                       pygame.draw.ellipse(pic, c, (px - r, py - 1, r * 2, r + 1))), x, y)
    return pic.convert()


def water_picture(base, shine, time):
    """One moment of wavy water (or lava). It also repeats every 8 tiles."""
    pic = pygame.Surface((BIG, BIG))
    pic.fill(base)
    turn = math.tau / BIG
    for row in range(0, BIG, 16):
        for x in range(0, BIG, 32):
            size = 9 + 5 * math.sin(x * turn * 3 + row + time * math.tau)
            y = row + 4 * math.sin((x + row) * turn * 2 + time * math.tau)
            px = x + (row // 16 % 2) * 16
            for dx in (0, -BIG):
                pygame.draw.arc(pic, shine, (px + dx - size, y, size * 2, 9), 0.4, math.pi - 0.4, 2)
    return pygame.transform.box_blur(pic, 1).convert()


def soft_shadow(w, h):
    pic = pygame.Surface((w + 12, h + 12), pygame.SRCALPHA)
    pic.fill((20, 14, 46, 0))
    pygame.draw.ellipse(pic, (20, 14, 46, 96), (6, 6, w, h))
    return pygame.transform.box_blur(pic, 3)


def fit(parts, size, yaw=0.0, sort=False):
    """A picture of a model that fills a square, for the bag and the menus."""
    img = render(parts, yaw, 1, sort, outline=0.8, sharp=4).img
    zoom = size / max(img.get_size())
    if zoom > 1:                                    # paint it again, bigger, so it stays sharp
        img = render(parts, yaw, zoom, sort, outline=0.8, sharp=3).img
        zoom = size / max(img.get_size())
    w, h = max(1, int(img.get_width() * zoom)), max(1, int(img.get_height() * zoom))
    pic = pygame.Surface((size, size), pygame.SRCALPHA)
    pic.blit(pygame.transform.smoothscale(img, (w, h)), ((size - w) // 2, (size - h) // 2))
    return pic


class ArtBox:
    """Paints a picture of a model the first time it is needed, then remembers it."""

    def __init__(self):
        self.ground = {}
        for land, info in LANDS.items():
            green = land in ("meadow", "forest")
            self.ground[land] = ground_picture(info["ground"], info["speckles"], blades=green, pebbles=not green)
        planks = self.ground["indoors"] = ground_picture(LANDS["indoors"]["ground"], LANDS["indoors"]["speckles"])
        for y in range(0, BIG, 16):
            pygame.draw.line(planks, (150, 108, 70), (0, y), (BIG, y), 1)
            pygame.draw.line(planks, (212, 172, 124), (0, y + 1), (BIG, y + 1), 1)
            for x in range(y * 5 % 64, BIG, 64):
                pygame.draw.line(planks, (150, 108, 70), (x, y), (x, y + 15), 1)
        self.path = ground_picture((206, 164, 114), [(190, 146, 98), (222, 184, 134)], pebbles=True)
        self.water = [water_picture((78, 158, 214), (146, 208, 240), i / 8) for i in range(8)]
        self.lava = [water_picture((226, 88, 40), (255, 190, 84), i / 8) for i in range(8)]
        # Tall things stand on y = 0; blocks are looked at from straight above so they fit together.
        self.things = {name: render(parts, sort=False) for name, parts in models.THINGS_3D.items()}
        self.blocks = {name: [render(parts, sort=False, lean=1, outline=0) for parts in kinds]
                       for name, kinds in models.BLOCKS_3D.items()}
        self.plants = {name: [render(models.windy(models.THINGS_3D[name], bend * (i / (WIND - 1) * 2 - 1)), sort=False)
                              for i in range(WIND)] for name, bend in PLANTS.items()}
        self.shots = {kind: render(parts, sort=False).img for kind, parts in models.SHOTS_3D.items()}
        self.crops = {(name, step): render(models.crop(name, step), sort=False)
                      for name in ("turnip", "carrot", "pumpkin") for step in range(3)}
        for who, look in models.PEOPLE.items():
            self.things["person " + who] = render(models.trainer(look))

    @staticmethod
    def spot(tx, ty):
        """Which bit of the big ground picture belongs on this tile?"""
        return (tx * TILE % BIG, ty * TILE % BIG, TILE, TILE)

    @functools.lru_cache(maxsize=None)
    def shadow(self, w, h):
        return soft_shadow(w, h)

    @functools.lru_cache(maxsize=None)
    def light(self, w, h, colour):
        """A soft light. Add it to the picture with BLEND_RGB_ADD."""
        pic = pygame.Surface((w, h))
        for i in range(12):
            part = 1 - i / 12
            pygame.draw.ellipse(pic, tuple(int(c * (i + 1) / 12) for c in colour),
                                (w / 2 * (1 - part), h / 2 * (1 - part), w * part, h * part))
        return pic.convert()

    @functools.lru_cache(maxsize=None)
    def icon(self, item, size=26):
        if item in models.ITEMS_3D:
            return fit(models.ITEMS_3D[item], size, sort=item == "watering_can")
        return fit(models.THINGS_3D.get(item) or models.BLOCKS_3D[item][0], size)

    @functools.lru_cache(maxsize=1500)
    def critter(self, species, size, turn=0, frame=0, lunge=False, closed=False):
        """turn: 0 to 15, which way it looks.  frame: 0 to 7, which moment of a hop."""
        return render(self.critter_parts(species, frame, lunge, closed), turn * math.tau / TURNS, size)

    @functools.lru_cache(maxsize=80)
    def portrait(self, species, size):
        return fit(self.critter_parts(species), size, yaw=0.35, sort=True)

    @staticmethod
    def critter_parts(species, frame=0, lunge=False, closed=False):
        body, top, side, mark, age = LOOKS[species]
        return models.critter(body, top, side, mark, CRITTERS[species]["type"], CRITTER_COLOURS[species], age,
                              frame / FRAMES, float(lunge), closed)

    @functools.lru_cache(maxsize=800)
    def trainer(self, turn, frame, action, moment, tool, tier, back, coat, boots):
        """frame: None when standing still.  moment: 0 to 20, how far into the action."""
        look = dict(models.TRAINER)
        if coat:
            look["shirt"] = {"warm_coat": (206, 96, 76), "iron_armor": (186, 196, 212)}[coat]
        if boots:
            look["boots"] = (226, 104, 52)
        colour = models.BLUE if tool == "can" else models.IRON if tool == "hoe" else models.PICK_COLOURS[tier]
        parts = models.trainer(look, None if frame is None else frame / FRAMES, action, moment / 20, tool, colour,
                               models.PICK_COLOURS[tier] if back else None)
        return render(parts, turn * math.tau / TURNS)
