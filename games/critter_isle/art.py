"""
art.py -- all the pixel art for Critter Isle, drawn with LISTS OF STRINGS.
==========================================================================

🧒 KID ZONE: you are ALLOWED to repaint anything in this file!

Critters are drawn as HALF a picture (the left half). The computer copies
it like a mirror to make the right half, so your critter always matches!

The letters mean:
    "." = see-through     "k" = dark outline / eyes / mouth     "w" = white
    "1" = main colour     "2" = shadow     "3" = tummy     "4" = special bits
    "5" = cheeks and other little details

The real colours are in CRITTER_COLOURS. Try giving Bumbun blue fur!

Trees, rocks and the player are borrowed from Ember Woods (sprites.py).
"""
import random

import pygame
from scenery import farm_icons, farm_things

from families import add_pictures
import sprites as ember                 # Ember Woods' art (see main.py)
from settings import PIXEL, TILE
from sprites import make_sprite, recolour

# critter -> colours for the numbers 1, 2, 3, 4, 5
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

CRITTER_ART = {
    "sproutle": [
        "....kk..", "...k44kk", "..k4444k", "...k4444", "....kk44", "......k4",
        "....kkkk", "..kk1111", ".k111111", ".k1wk111", ".k1kk111", ".k15511k",
        ".k111333", "..k13333", "..kk2222", "..k22kkk",
    ],
    "thornling": [
        "......k4", ".kk..k44", ".k4kk445", "..k44k44", "...kkkk4", "..kk1111",
        ".k111111", ".k1wk111", ".k1kk111", ".k11111k", "k2k11333", "k12k3333",
        "kk1k3333", ".kk12333", "..k22222", "..kkkkkk",
    ],
    "briarbeast": [
        ".kk.k4k.", "k44k454k", "k45k4445", "kk4411k4", "k4411111", "k1111111",
        "k1kk1111", "k1wkk111", "k11kk111", "k111111k", "k11k3kk3", "k2113333",
        "k2213333", "k2212333", "k22k2222", "kkkkkkkk",
    ],
    "cindpup": [
        "........", ".kk.....", ".k1k....", ".k11kkkk", ".k151114", ".k111144",
        ".k111111", ".k1wk111", ".k1kk111", ".k11133k", "..k1133k", "...kk111",
        "..k11333", "..k11333", "..k22222", "..kkkkkk",
    ],
    "blazehound": [
        ".kk....4", ".k1k..44", ".k11k445", ".k114455", ".k111445", "4k111111",
        "4k1kk111", "44k1wk11", "4kk11113", "44k1133k", ".k4k133k", ".k44k111",
        ".k114333", ".k111333", ".k22k222", ".kkkkkkk",
    ],
    "infernox": [
        "k..4...4", "kk.44.45", "k1k45445", "k11k5555", "4k114554", "44k11111",
        "45kkk111", "45k1wk11", "455k1111", "4554k133", "44554k3k", "k4455433",
        "k1445333", "k1112333", "k221k222", "kkkkkkkk",
    ],
    "drizzlet": [
        ".......k", "......k1", ".....k13", ".....k11", "....k111", "...k1111",
        "..k11111", ".k131111", ".k1wk111", "k11kk111", "k1155111", "k111111k",
        "k2111133", "k2211333", ".k222222", "..kkkkkk",
    ],
    "tidefin": [
        ".......k", "......k4", ".....k44", "...kkk44", "..k11111", ".k111111",
        ".k1wk111", ".k1kk111", ".k11111k", "kkk11133", "k44k1333", "k444k333",
        ".kk41333", "...k1333", "..k44k22", "..kkkkkk",
    ],
    "torrentusk": [
        "....k5k.", "...k55k5", "..kkkk55", ".k111111", "k1111111", "k11kk111",
        "k11wkk11", "k111kk11", "k1111111", "k11k44kk", "k21k4k33", "k221k433",
        "k22113k3", "k2221333", "k2k22222", "kkkkkkkk",
    ],
    "pebblet": [
        "........", "........", "........", ".....k4k", "....kk44", "...k1131",
        "..k13311", ".k131111", ".k11wk11", "k111kk11", "k1155111", "k211111k",
        "k2111111", "k2222111", ".k222222", "..kkkkkk",
    ],
    "cragmaw": [
        "........", "..kk....", ".k13kkkk", ".k111131", "k1131111", "k1kkk111",
        "k11wkk11", "k1111111", "k2kkkkkk", "k2k4k4k4", "k2kkkkkk", "k22k4k4k",
        "k222kkkk", ".k222111", ".k22k222", ".kkkkkkk",
    ],
    "titanox": [
        "k4k.....", "k44k.kk4", "k4k1k144", ".k131144", "k1311114", "k1kkk111",
        "k1145k11", "k11kkk11", "k2111111", "k2k5kkkk", "k21k5k33", "k2211333",
        "k22k1144", "k22k1114", "k22k2222", "kkkkkkkk",
    ],
    "bumbun": [
        "..kk....", ".k11k...", ".k14k...", ".k14k...", ".k14k...", ".k11k...",
        "..k11kkk", "..k11111", ".k111111", ".k1wk111", ".k1kk114", ".k15511k",
        "..k11133", "..k11333", "..k22222", "..kkkkkk",
    ],
    "hoppalop": [
        ".kk.....", "k11k....", "k141k...", "k144k...", ".k144k..", ".k1144k.",
        "..k111kk", "..k11111", ".k1kk111", ".k1wk114", ".k11111k", "..k55555",
        ".k1k5333", ".k11k333", "k222k222", "kkkkkkkk",
    ],
    "zapkit": [
        "........", ".kk.....", ".k4k....", ".k41k...", ".k411kkk", ".k111141",
        "k1111144", "k1111111", "k11wk111", "k11kk111", ".k15511k", "..k11111",
        "..k41133", "..k11333", "..k22k22", "..kkkkkk",
    ],
    "voltlynx": [
        "kk......", "k4k....5", "k41k..55", "k411kk5k", ".k114141", ".k111441",
        "k1kk1111", "k11wk111", "k111kk11", "5k11133k", "55k11133", "k5kk1111",
        "k41k1333", "k411k333", "k22k2222", "kkkkkkkk",
    ],
    "flurrit": [
        "........", "..kk....", ".k11k..4", ".k141k44", ".k114k14", "..k11111",
        ".k111111", ".k1wk111", ".k1kk111", ".k15511k", "..k11111", ".k333333",
        ".k133333", "..k11333", "..k22222", "..kkkkkk",
    ],
    "frostag": [
        "4..4....", "4.44..4.", "44.4.44.", ".4444...", "...44kkk", "..kk1111",
        ".k111114", "..kkk144", "..k1wk14", "...k1111", "...k133k", "..k33333",
        ".k133333", ".k113333", ".k2k2222", ".kkkkkkk",
    ],
    "gloomoth": [
        "....k...", ".....k..", ".....kk.", "kkk..kkk", "k44kk111", "k454k111",
        "k44k1wk1", "k444k5k1", ".k44k111", ".k444k1k", "..k44k33", ".k454k33",
        ".k444k33", "..kkkk22", "......k2", ".......k",
    ],
    "duskwing": [
        "kk...k..", "k4k...k.", "k44k..kk", "k454kk11", "k4554k11", "k4455k5k",
        "k44555k1", "k444551k", "kk444511", ".k4444k3", "k44k44k3", "k454k4k3",
        "k444k.k2", ".kkk..k2", ".......k", "........",
    ],
    "dunesnap": [
        "........", ".kkk....", "k444k...", "k4k44k..", "k44k4k..", ".kk4k...",
        "..k1kkkk", "...k1111", "..k11111", "..k1wk11", ".k11kk11", ".k15511k",
        "k2k11133", ".kk13333", "..k22222", "..k2kk2k",
    ],
    "scorchclaw": [
        ".kkk...k", "k444k..k", "k4k54k.k", "k44k54kk", "k444k4k5", ".kk44k14",
        "..kk4k11", "..k11111", ".k1kkk11", ".k115k11", "k2111111", "k2k1kkkk",
        "k21k3533", ".k213333", "k2k22222", "kkkkkkkk",
    ],
    "aurorix": [
        "k5....k5", "kk5..k55", ".k5kk155", ".kk11111", "..k1kk11", "k.k15wk1",
        "kkk11111", "k4kk1133", "k44k133k", "k444k133", "k454kk33", "k4454k33",
        "kk444133", ".k441133", "..k21222", "..kkkkkk",
    ],
}


add_pictures(CRITTER_ART, CRITTER_COLOURS)         # everybody from families.py


def mirror(half):
    """Copy the left half like a mirror:  "k12" becomes "k1221k"."""
    return [row + row[::-1] for row in half]


def critter_picture(species, scale):
    palette = {"k": (38, 30, 44), "w": (255, 255, 255)}
    for number, colour in zip("12345", CRITTER_COLOURS[species]):
        palette[number] = colour
    return make_sprite(mirror(CRITTER_ART[species]), scale, palette)


# ---------------------------------------------------------------- things in the world
# These use Ember Woods' PALETTE letters (see sprites.py).
PALM = [
    "...kkk....kkk...", "..kGGGkkkkGGGk..", ".kGLGGGGGGGGLGk.", ".kGkkGGGGGGkkGk.",
    "kGk.kGGLGGGk.kGk", "kk.kGGkTTkGGk.kk", "..kGGk.kTk.kGk..", "..kGk..kTk..kk..",
    "...k...kTTk.....", ".......kTtk.....", "......kTTk......", "......kTtk......",
    "......kTTk......", ".....kTTtk......", ".....kTTtk......", "....kTTTttk.....",
]
CACTUS = [
    "................", "......kkkk......", ".....kGLGGk.....", ".....kGLGDk.....",
    ".kk..kGLGDk.....", "kGLk.kGLGDk.kk..", "kGLk.kGLGDkkGLk.", "kGLkkkGLGDkkGDk.",
    "kGGLLGGLGDkkGDk.", ".kGGGGGLGGGGGDk.", "..kkkkGLGGGGDk..", ".....kGLGDkkk...",
    ".....kGLGDk.....", ".....kGLGDk.....", ".....kGLGDk.....", "....kkkkkkkk....",
]
BURNT = [
    "..k......k..k...", ".kKk....kKkkKk..", ".kKk.k..kKkKk...", "..kKkKk.kKKk....",
    "...kKKk.kKk.....", "....kKKkKKk.....", ".....kKKKk..kk..", "......kKKk.kKk..",
    "......kKKkkKk...", "......kKKKKk....", "......kKKKk.....", "......kKfKk.....",
    "......kKKk......", "......kKFk......", ".....kKKKKk.....", "....kkkkkkkk....",
]
TALL_GRASS = [
    "................", "................", "................", "................",
    "................", "................", "...k....k.......", "..kLk..kLk..k...",
    "..kLk..kLk.kLk..", "k.kGLk.kGkkGLk..", "LkkGLkkGLkGGk.k.", "GLkGGkGGLkGGkkLk",
    "kGLkGGkGGkGGkLGk", "kGGkGGkGGkGkGGk.", ".kDGDGDGDGDGDk..", "..kkkkkkkkkkk...",
]
NEST = [
    "................", "................", "................", "................",
    "................", "................", "....kkkkkkkk....", "..kkWwwqqwwWkk..",
    ".kWwwwqqqqwwwWk.", "kWTwwwwqqwwwwTWk", "kTWTWwwwwwwWTWTk", "kWTWTWTWTWTWTWTk",
    ".kTWTWTWTWTWTWk.", "..kkTWTWTWTWkk..", "....kkkkkkkk....", "................",
]
BED = [
    ".kkkkkkkkkkkkkk.", "kTTTTTTTTTTTTTTk", "kTwwwwwwwwwwwwTk", "kTwwwwwwwwwwwwTk",
    "kTgwwwwwwwwwwgTk", "kTBBBBBBBBBBBBTk", "kTBBBBBBBBBBBBTk", "kTBBYBBBBBBYBBTk",
    "kTBBBBBBBBBBBBTk", "kTBBBBBYYBBBBBTk", "kTBBBBBBBBBBBBTk", "kTBBYBBBBBBYBBTk",
    "kTbbbbbbbbbbbbTk", "kTTTTTTTTTTTTTTk", "kttttttttttttttk", ".kkkkkkkkkkkkkk.",
]
PLANTER = [
    "................", "................", "................", "...k...k...k....",
    "..kLk.kLk.kLk...", "..kGLkGLkkGLk...", ".kGqGkqGGkGqGk..", ".kGGGGGGqGGGGk..",
    "kkkkkkkkkkkkkkk.", "kWWWWWWWWWWWWWk.", "kddddddddddddWk.", "kWTWWWTWWWTWWWk.",
    "kTTTTTTTTTTTTTk.", "kWWWTWWWTWWWTWk.", "kttttttttttttTk.", "kkkkkkkkkkkkkkk.",
]
TORCH = [
    "................", "................", ".......f........", "......fFf.......",
    "......fFf.......", ".....fFEFf......", ".....fFEFf......", "......kkk.......",
    "......kTk.......", "......kTk.......", "......kTk.......", "......kTk.......",
    "......kTk.......", "......kTk.......", "......kkk.......", "................",
]
STAR_LAMP = [
    "................", ".......kk.......", "......kYYk......", ".kkkkkkYYkkkkkk.",
    ".kYYYYEEEEYYYYk.", "..kYYEEEEEEYYk..", "...kYEEEEEEYk...", "...kYEEEEEEYk...",
    "..kYYYEEEEYYYk..", "..kYYkkYYkkYYk..", "..kkk.kMMk.kkk..", "......kMmk......",
    "......kMmk......", "......kMmk......", ".....kMMmmk.....", ".....kkkkkk.....",
]
GATE = [
    "kkk..........kkk", "kWk..........kWk", "kWkkkkkkkkkkkkWk", "kWWTWWWTWWWTWWWk",
    "kWkkkkkkkkkkkkWk", "kWkWk..kk..kWkWk", "kWkWk.kWWk.kWkWk", "kWkWkkWkkWkkWkWk",
    "kWkWkWkYYkWkWkWk", "kWkWkkWkkWkkWkWk", "kWkWk.kWWk.kWkWk", "kWkkkkkkkkkkkkWk",
    "kWWTWWWTWWWTWWWk", "kWkkkkkkkkkkkkWk", "kTk..........kTk", "kkk..........kkk",
]
SHRINE = [
    "......kkkk......", ".....kaaaak.....", "....kaAeeAak....", "....kAeeeeAk....",
    "....kaAeeAak....", ".....kaaaak.....", "...kkkkkkkkkk...", "...kVVCCCCcck...",
    "....kVCCCcck....", "....kVCaaCck....", "....kVCaaCck....", "....kVCCCcck....",
    "...kVVCCCCcck...", "..kVVCCCCCCcck..", ".kVVCCCCCCCCcck.", ".kkkkkkkkkkkkkk.",
]
STAR_GATE = [
    "....kkkkkkkk....", "..kkVVYYYYVVkk..", ".kVVkkkkkkkkVVk.", ".kVk........kVk.",
    "kVk..........kVk", "kYk..........kYk", "kVk..........kCk", "kVk..........kCk",
    "kVk..........kCk", "kYk..........kYk", "kVk..........kCk", "kVk..........kCk",
    "kVk..........kCk", "kVVk........kCCk", "kVVCk......kCCck", "kkkkkkkkkkkkkkkk",
]

ICONS = {
    "fiber":        ["..k...k.", ".kLk.kLk", ".kGk.kGk", "..kGkGk.", "..kGGGk.", "...kGk..", "..kWWWk.", "...kkk.."],
    "star_ore":     ["...kk...", "..kqqk..", "kkkqqkkk", "kqqEEqqk", ".kqEEqk.", ".kqqqqk.", "kqqkkqqk", "kkk..kkk"],
    "fluff":        ["..kkkk..", ".kwwwwk.", "kwwwwwwk", "kwwwwwgk", "kwwwwggk", "kgwwgggk", ".kggggk.", "..kkkk.."],
    "spirit_dust":  ["...a....", "..aAa...", "...a..e.", "......ee", ".a....e.", "aAa..a..", ".a..aAa.", ".....a.."],
    "charm":        ["..kkkk..", ".kGGLLk.", "kGGGGLLk", "kkkYYkkk", "kwwYYwwk", "kwwwwwgk", ".kwwggk.", "..kkkk.."],
    "iron_charm":   ["..kkkk..", ".kMMVVk.", "kMMMMVVk", "kkkYYkkk", "kBBYYBBk", "kBBBBBbk", ".kBBbbk.", "..kkkk.."],
    "star_charm":   ["..kkkk..", ".kqqqqk.", "kqqYYqqk", "kkYEEYkk", "kAYEEYAk", "kAAYYAAk", ".kAAAAk.", "..kkkk.."],
    "cactus_fruit": ["...kk...", "..kGGk..", ".kqqqqk.", "kqQqqQqk", "kqqqqqqk", "kqQqqQqk", ".kqqqqk.", "..kkkk.."],
    "berry_pie":    ["........", "..kkkk..", ".kqQqQk.", "kWqqqqWk", "kWWWWWWk", ".kTTTTk.", "..kkkk..", "........"],
    "potion":       ["..kkkk..", "...VV...", "..k..k..", ".k....k.", "kqqqqqqk", "kqwqqqQk", "kqqqqQQk", ".kkkkkk."],
    "big_potion":   ["..kkkk..", "...VV...", "..k..k..", ".kaaaak.", "kaawaaAk", "kawaaaAk", "kaaaaAAk", ".kkkkkk."],
    "wake_tea":     ["..w..w..", "...w..w.", "........", "kkkkkk..", "kLLLLkk.", "kwwwwk.k", "kwwwwkk.", ".kkkk..."],
    "treat":        [".kk..kk.", "kWWkkWWk", "kWWWWWWk", ".kWTTWk.", ".kWTTWk.", "kWWWWWWk", "kWWkkWWk", ".kk..kk."],
    "evo_crystal":  ["...kk...", "..kiek..", ".kiieek.", "kaiieeqk", "kaaieqqk", ".kaaqqk.", "..kaqk..", "...kk..."],
    "wood_pick":    [".kkkkk..", "kWWWWWk.", ".kkkTkWk", "...kTkWk", "..kTk.k.", ".kTk....", "kTk.....", "kk......"],
    "warm_coat":    [".kk..kk.", "kffkkffk", "kfwffwfk", "kffwwffk", "kkffffkk", ".kffffk.", ".kwwwwk.", ".kkkkkk."],
    "iron_armor":   [".kk..kk.", "kMMkkMMk", "kVMMMMmk", "kkVMMmkk", ".kVMMmk.", ".kVMMmk.", ".kMmmmk.", ".kkkkkk."],
    "lava_boots":   [".kkk....", ".kfk....", ".kfk....", ".kffk...", ".kfffkk.", ".kfffFfk", ".kFFFFFk", ".kkkkkk."],
}
for _pick, _head in (("stone_pick", "C"), ("iron_pick", "V"), ("crystal_pick", "i")):
    ICONS[_pick] = recolour(ICONS["wood_pick"], {"W": _head})


def block_picture(top, front, specks=(), lines=False):
    """A chunky 3D block: a light top and a darker front. Blocks are 32 wide
    and 42 tall, so they stick up above the tile behind them."""
    rng = random.Random(sum(top) + len(specks))
    pic = pygame.Surface((TILE, TILE + 10))
    pic.fill(top, (0, 0, TILE, 26))
    pic.fill(front, (0, 26, TILE, 16))
    light = tuple(min(255, c + 22) for c in top)
    dark = tuple(max(0, c - 22) for c in front)
    for _ in range(10):
        pic.fill(light, (rng.randrange(2, 28, 2), rng.randrange(2, 22, 2), 4, 2))
        pic.fill(dark, (rng.randrange(2, 28, 2), rng.randrange(28, 38, 2), 4, 2))
    for colour in specks:
        for x, y in ((6, 6), (18, 4), (12, 14), (22, 16), (4, 18), (8, 30), (20, 32)):
            pic.fill(tuple(c * 2 // 3 for c in colour), (x, y, 6, 6))
            pic.fill(colour, (x, y, 4, 4))
    if lines:
        for y in (8, 17, 34):
            pic.fill(dark, (0, y, TILE, 2))
        for x, y in ((10, 0), (22, 10), (8, 19), (16, 27), (24, 36)):
            pic.fill(dark, (x, y, 2, 7))
    pygame.draw.rect(pic, (38, 30, 40), pic.get_rect(), 1)
    pic.fill((38, 30, 40), (0, 25, TILE, 1))
    return pic


INK = (38, 30, 40)


def house_picture(roof, wall, sign=None):
    """A little house, 3 tiles wide, painted with rectangles."""
    pic = pygame.Surface((96, 100), pygame.SRCALPHA)
    dark_roof = tuple(c * 3 // 4 for c in roof)
    pic.fill(INK, (4, 44, 88, 56))
    pic.fill(wall, (6, 46, 84, 52))
    for y in range(52, 98, 8):
        pic.fill(tuple(c * 9 // 10 for c in wall), (6, y, 84, 2))
    for i in range(12):                                     # the roof gets wider row by row
        y, w = 4 + i * 4, 52 + i * 4
        pic.fill(INK, (48 - w // 2 - 2, y, w + 4, 4))
        pic.fill(roof if i % 3 else dark_roof, (48 - w // 2, y, w, 4))
    pic.fill(INK, (48 - 26, 2, 52, 2))
    pic.fill(INK, (0, 52, 96, 2))
    pic.fill(INK, (36, 66, 24, 34))
    pic.fill((122, 82, 50), (38, 68, 20, 32))
    pic.fill((255, 214, 92), (53, 84, 3, 3))
    for x in (12, 68):
        pic.fill(INK, (x, 66, 16, 16))
        pic.fill((255, 240, 170), (x + 2, 68, 12, 12))
        pic.fill(INK, (x + 7, 68, 2, 12))
    if sign:
        pygame.draw.circle(pic, INK, (48, 34), 16)
        pygame.draw.circle(pic, (250, 244, 228), (48, 34), 14)
        pic.blit(sign, sign.get_rect(center=(48, 34)))
    return pic


def cave_picture():
    pic = pygame.Surface((96, 76), pygame.SRCALPHA)
    for i in range(18):
        w = 40 + min(i, 12) * 4
        shade = 112 - i * 2
        pic.fill(INK, (48 - w // 2 - 2, i * 4, w + 4, 4))
        pic.fill((shade + 10, shade + 4, shade + 6), (48 - w // 2, i * 4, w, 4))
    pic.fill(INK, (46 - 20, 0, 44, 2))
    pygame.draw.circle(pic, (16, 12, 22), (48, 50), 20)
    pic.fill((16, 12, 22), (28, 50, 40, 26))
    for x, y in ((24, 16), (66, 12), (14, 40), (76, 46)):
        pic.fill((150, 144, 146), (x, y, 8, 4))
    return pic


def stairs_picture(down):
    pic = pygame.Surface((TILE, TILE))
    for i in range(4):
        shade = 170 - i * 36 if down else 62 + i * 36
        pic.fill((shade, shade - 6, shade), (0, i * 8, TILE, 8))
        pic.fill(INK, (0, i * 8, TILE, 1))
    pygame.draw.rect(pic, INK, pic.get_rect(), 2)
    return pic


CHEST = [
    "................", "................", "................", "..kkkkkkkkkkkk..",
    ".kWWWWWWWWWWWWk.", ".kWTTTTTTTTTTWk.", ".kTTTTTTTTTTTTk.", ".kYYYYYkkYYYYYk.",
    ".kkkkkkYYkkkkkk.", ".kWWWWkYYkWWWWk.", ".kTTTTTkkTTTTTk.", ".kTTTTTTTTTTTTk.",
    ".kttttttttttttk.", ".kYYYYYYYYYYYYk.", ".kkkkkkkkkkkkkk.", "................",
]
CHEST_OPEN = [
    ".kkkkkkkkkkkkkk.", ".kWWWWWWWWWWWWk.", ".kttttttttttttk.", ".kKKKKKKKKKKKKk.",
    ".kKKKKKKKKKKKKk.", ".kKKKKKKKKKKKKk.", ".kKKKKKKKKKKKKk.", ".kYYYYYYYYYYYYk.",
    ".kkkkkkkkkkkkkk.", ".kWWWWWWWWWWWWk.", ".kTTTTTTTTTTTTk.", ".kTTTTTTTTTTTTk.",
    ".kttttttttttttk.", ".kYYYYYYYYYYYYk.", ".kkkkkkkkkkkkkk.", "................",
]
TOTEM = [
    "...kkkkkkkkkk...", "..kCVVCCCCVVCk..", "..kCffCCCCffCk..", "..kCfYCCCCYfCk..",
    "..kCCCCkkCCCCk..", "..kCkkkkkkkkCk..", "..kCkwkwkwkkCk..", "..kCCkkkkkkCCk..",
    "...kkkkkkkkkk...", "..kccCCCCCCcck..", "..kcAACCCCAAck..", "..kccCCAACCcck..",
    "..kcccCAACccck..", ".kccccccccccckk.", ".kcccccccccccck.", ".kkkkkkkkkkkkkk.",
]
SHELF = [
    "kkkkkkkkkkkkkkkk", "kWWWWWWWWWWWWWWk", "kttttttttttttttk", "ktqqtBBtYYtLLttk",
    "ktqqtBBtYYtLLttk", "ktqqtBBtYYtLLttk", "kWWWWWWWWWWWWWWk", "kttttttttttttttk",
    "ktLLtaattqqtFFtk", "ktLLtaattqqtFFtk", "ktLLtaattqqtFFtk", "kWWWWWWWWWWWWWWk",
    "kttttttttttttttk", "ktYYtqqtBBttaatk", "ktYYtqqtBBttaatk", "kkkkkkkkkkkkkkkk",
]
ICONS["coin"] = ["..kkkk..", ".kYYYYk.", "kYEYYYFk", "kYEYFYFk", "kYYYFYFk", "kYYYYFFk", ".kFFFFk.", "..kkkk.."]


class ArtBox:
    """Builds every picture once at the start, so drawing is fast later."""

    FLAT = ("wood_floor", "nest", "door_mat", "stairs_up", "stairs_down", "portal")     # lie on the ground

    def __init__(self, lands, items):
        ember.PALETTE.update({"R": (46, 158, 150), "r": (32, 112, 110)})     # our trainer's cap
        bank = ember.SpriteBank(lands, {})
        self.trainer = bank.ash
        self.small = bank.small
        self.ground = bank.ground
        self.water = bank.water
        self.lava = [bank._water_tile(i, (208, 74, 36), (255, 186, 70)) for i in range(4)]
        old = bank.objects
        stone, stone_front = (150, 146, 142), (108, 104, 104)
        self.things = {
            "oak": old["oak"], "pine": old["pine"], "snow_pine": old["snow_pine"],
            "bush": old["bush"], "rock": old["rock"], "workbench": old["workbench"],
            "palm": make_sprite(PALM, 3), "cactus": make_sprite(CACTUS), "burnt_tree": make_sprite(BURNT, 3),
            "tall_grass": make_sprite(TALL_GRASS), "nest": make_sprite(NEST), "bed": make_sprite(BED),
            "planter": make_sprite(PLANTER), "torch": make_sprite(TORCH), "star_lamp": make_sprite(STAR_LAMP),
            "gate": make_sprite(GATE), "shrine": make_sprite(SHRINE, 3), "star_gate": make_sprite(STAR_GATE, 5),
            "stone_block": block_picture(stone, stone_front),
            "coal_block": block_picture(stone, stone_front, [(52, 50, 56)]),
            "iron_block": block_picture(stone, stone_front, [(222, 154, 104)]),
            "crystal_block": block_picture(stone, stone_front, [(120, 220, 246)]),
            "star_block": block_picture((96, 84, 92), (66, 56, 66), [(255, 150, 200)]),
            "wood_wall": block_picture((190, 142, 90), (146, 102, 62), lines=True),
            "stone_wall": block_picture((176, 172, 168), (128, 124, 124), lines=True),
            "furnace": block_picture((126, 122, 122), (90, 86, 88)),
        }
        self.things["furnace"].fill((38, 30, 40), (8, 28, 16, 12))
        self.things["furnace"].fill((255, 150, 50), (10, 32, 12, 8))
        self.things["furnace"].fill((255, 220, 120), (13, 35, 6, 5))
        floor = pygame.Surface((TILE, TILE))
        floor.fill((184, 138, 88))
        for y in (0, 8, 16, 24):
            floor.fill((146, 102, 62), (0, y, TILE, 1))
            floor.fill((146, 102, 62), ((y * 3 + 6) % TILE, y, 1, 8))
        self.things["wood_floor"] = floor
        # buildings, people and dungeon things
        self.path = bank.dirt
        sign = {name: make_sprite(ICONS[icon], 2) for name, icon in
                (("shop", "coin"), ("arena", "star_ore"))}
        sign["clinic"] = pygame.transform.scale(farm_things()["turnip", 2], (24, 24))
        self.things.update({
            "shop_door": house_picture((70, 130, 200), (236, 214, 176), sign["shop"]),
            "clinic_door": house_picture((214, 160, 60), (240, 224, 186), sign["clinic"]),
            "elder_door": house_picture((110, 160, 84), (214, 178, 130)),
            "arena_door": house_picture((150, 100, 190), (206, 198, 196), sign["arena"]),
            "cabin": house_picture((196, 104, 66), (190, 142, 90)),
            "cave": cave_picture(),
            "house_wall": block_picture((214, 178, 134), (168, 124, 84), lines=True),
            "cave_wall": block_picture((70, 64, 78), (48, 42, 56)),
            "counter": block_picture((206, 160, 104), (150, 106, 66)),
            "shelf": make_sprite(SHELF), "chest": make_sprite(CHEST), "chest_open": make_sprite(CHEST_OPEN),
            "totem": make_sprite(TOTEM, 3), "glow_crystal": old["crystal"],
            "stairs_up": stairs_picture(False), "stairs_down": stairs_picture(True),
        })
        mat = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        pygame.draw.rect(mat, (150, 60, 60), (2, 6, 28, 20), border_radius=3)
        pygame.draw.rect(mat, (230, 190, 120), (5, 9, 22, 14), 2, border_radius=2)
        portal = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        for radius, colour in ((15, (90, 60, 160)), (11, (150, 110, 230)), (7, (210, 190, 255)), (3, (255, 255, 255))):
            pygame.draw.circle(portal, colour, (16, 16), radius)
        self.things["door_mat"], self.things["portal"] = mat, portal
        for who, cap, shirt in (("shop", (70, 130, 200), (240, 200, 90)), ("clinic", (226, 190, 90), (90, 150, 90)),
                                ("elder", (190, 190, 196), (110, 140, 84)), ("arena", (150, 100, 190), (70, 66, 86))):
            colours = dict(ember.PALETTE, R=cap, r=tuple(c * 3 // 4 for c in cap), B=shirt,
                           b=tuple(c * 3 // 4 for c in shirt))
            self.things["person " + who] = make_sprite(
                ember.ASH_HEAD_DOWN + ember.ASH_BODY + ember.ASH_LEGS[0], palette=colours)

        self.empty_planter = make_sprite(recolour(PLANTER, {"q": "G"}))
        self.regrowing = {"bush": old["bush_empty"], "rock": old["rubble"]}
        for tree in ("oak", "pine", "snow_pine", "palm", "burnt_tree"):
            self.regrowing[tree] = old["stump"]

        self.farm = farm_things()
        farm_pictures = farm_icons(self.farm)
        borrowed = {"wood": "log"}                     # Ember Woods calls wood "log"
        self.icons = {}
        for item, info in items.items():
            if item in farm_pictures:
                self.icons[item] = farm_pictures[item]
            elif item in ICONS:
                self.icons[item] = make_sprite(ICONS[item], 3)
            elif borrowed.get(item, item) in bank.icons and "place" not in info:
                self.icons[item] = bank.icons[borrowed.get(item, item)]
            else:
                self.icons[item] = pygame.transform.scale(self.things[info["place"]], (24, 24))
        self._critters = {}

    def critter(self, species, scale):
        if (species, scale) not in self._critters:
            self._critters[species, scale] = critter_picture(species, scale)
        return self._critters[species, scale]
