"""
sprites.py -- all the pixel art, drawn with LISTS OF STRINGS.
==============================================================

🧒 KID ZONE: you are ALLOWED to repaint anything in this file!

Every picture is a *list* of text rows. Every letter is one pixel, and
the PALETTE dictionary says which colour each letter means:

    "k" = dark outline     "." = see-through (no pixel)

make_sprite() uses a loop inside a loop (rows, then letters in a row)
to paint each pixel -- exactly like the Pixel Art Studio in Lesson 7.

Try it: change Ash's red cap ("R") to blue by editing PALETTE["R"].
Or draw a new face by moving the "k" eye pixels around!
"""
import random

import pygame

from settings import PIXEL, TILE

# letter -> (red, green, blue)
PALETTE = {
    "k": (38, 30, 40),      # outline
    "R": (206, 62, 52),     # Ash's cap
    "r": (150, 38, 40),     # cap shadow
    "S": (244, 196, 148),   # skin
    "s": (214, 158, 116),   # skin shadow
    "H": (101, 63, 38),     # hair
    "B": (64, 128, 186),    # shirt
    "b": (44, 92, 140),     # shirt shadow
    "N": (88, 70, 54),      # trousers
    "G": (76, 150, 64),     # leaves
    "L": (126, 196, 88),    # leaf highlight
    "D": (44, 98, 52),      # leaf shadow
    "P": (36, 104, 74),     # pine needles
    "p": (58, 140, 96),     # pine highlight
    "T": (122, 82, 50),     # tree trunk
    "t": (86, 56, 36),      # trunk shadow
    "W": (178, 132, 84),    # light wood
    "C": (150, 150, 158),   # stone
    "c": (108, 108, 120),   # stone shadow
    "V": (196, 196, 204),   # stone highlight
    "M": (138, 144, 152),   # metal
    "m": (88, 94, 104),     # metal shadow
    "O": (196, 110, 48),    # rust / orange
    "Y": (255, 214, 92),    # yellow
    "F": (255, 150, 50),    # flame orange
    "f": (232, 72, 40),     # flame red
    "E": (255, 244, 180),   # flame core
    "Q": (170, 30, 60),     # berry
    "q": (232, 80, 110),    # berry shine
    "w": (238, 234, 226),   # white fur
    "g": (190, 184, 176),   # light grey fur
    "Z": (120, 116, 122),   # wolf grey
    "z": (82, 78, 88),      # wolf dark
    "A": (120, 80, 190),    # wisp purple
    "a": (176, 136, 236),   # wisp light
    "e": (170, 255, 230),   # glowing eyes
    "K": (60, 60, 64),      # coal
    "n": (170, 110, 70),    # cooked meat
    "U": (230, 120, 120),   # raw meat
    "h": (124, 84, 60),     # boar / leather brown
    "d": (82, 54, 42),      # dark brown
    "u": (196, 78, 58),     # mushroom cap
    "o": (232, 222, 200),   # mushroom stem
    "i": (110, 196, 240),   # crystal blue
    "J": (112, 140, 72),    # willow / swamp green
    "j": (70, 94, 52),      # dark swamp green
    "X": (58, 150, 136),    # elder leaves
    "x": (126, 212, 190),   # elder leaf highlight
    "y": (34, 92, 100),     # elder leaf shadow
    "I": (196, 178, 156),   # pale elder bark
    "l": (150, 132, 114),   # pale bark shadow
}

# Ash's clothes change colour to show what you're wearing!
# item -> {letter to repaint: new colour}
OUTFITS = {
    "fur_hat":       {"R": (232, 226, 214), "r": (176, 150, 120)},
    "iron_helmet":   {"R": (176, 182, 192), "r": (112, 118, 130)},
    "warm_coat":     {"B": (200, 72, 62), "b": (142, 46, 42)},
    "leather_armor": {"B": (146, 100, 64), "b": (100, 68, 44)},
    "iron_armor":    {"B": (166, 172, 184), "b": (106, 112, 126)},
    "swamp_boots":   {"N": (70, 94, 52)},
    "swift_boots":   {"N": (64, 128, 186)},
}


def make_sprite(rows, scale=PIXEL, palette=None):
    """Paint a list of strings into a pygame picture."""
    palette = palette or PALETTE
    width = max(len(row) for row in rows)
    height = len(rows)
    picture = pygame.Surface((width * scale, height * scale), pygame.SRCALPHA)
    for y, row in enumerate(rows):            # loop over every row...
        for x, letter in enumerate(row):      # ...and every letter in it
            if letter in palette:
                rect = (x * scale, y * scale, scale, scale)
                picture.fill(palette[letter], rect)
    return picture


def recolour(rows, swaps):
    """Swap letters in a picture, e.g. recolour(WOLF, {"Z": "g"})."""
    return ["".join(swaps.get(letter, letter) for letter in row) for row in rows]


# ---------------------------------------------------------------- Ash
ASH_HEAD_DOWN = [
    "................",
    ".....kkkkkk.....",
    "....kRRRRRRk....",
    "...kRRRRRRRRk...",
    "..kkrrrrrrrrkk..",
    "...kHSSSSSSHk...",
    "...kSkSSSSkSk...",
    "...kSSSSSSSSk...",
    "....ksSSSSsk....",
    ".....kkkkkk.....",
]
ASH_HEAD_UP = [
    "................",
    ".....kkkkkk.....",
    "....kRRRRRRk....",
    "...kRRRRRRRRk...",
    "..kkrrrrrrrrkk..",
    "...kHHHHHHHHk...",
    "...kHHHHHHHHk...",
    "...kHHHHHHHHk...",
    "....kHHHHHHk....",
    ".....kkkkkk.....",
]
ASH_HEAD_SIDE = [
    "................",
    ".....kkkkkk.....",
    "....kRRRRRRk....",
    "...kRRRRRRRRk...",
    "..kkrrrrrrrrrk..",
    "....kHHSSSSSk...",
    "....kHHSSSkSk...",
    "....kHSSSSSSk...",
    ".....kSSSSsk....",
    "......kkkkk.....",
]
ASH_BODY = [
    "....kBBBBBBk....",
    "...kSBBBBBBSk...",
    "...kSbBBBBbSk...",
    "....kbbbbbbk....",
]
ASH_BODY_SIDE = [
    ".....kBBBBk.....",
    ".....kBBBBk.....",
    ".....kbBSSk.....",
    ".....kbbbbk.....",
]
ASH_LEGS = [  # two walking frames
    ["....kNNkkNNk....", "....kNNk.kNk....", "....kkk..kkk...."],
    ["....kNNkkNNk....", "....kNk.kNNk....", "....kkk..kkk...."],
]
ASH_LEGS_SIDE = [
    [".....kNNNNk.....", ".....kNk.kNk....", ".....kk...kk...."],
    [".....kNNNNk.....", "......kNNk......", "......kkkk......"],
]

# ---------------------------------------------------------------- trees
OAK = [
    "......kkkk......",
    "....kkGGGGkk....",
    "...kGGGLGGGGk...",
    "..kGGLLGGGGGGk..",
    "..kGGGGGGGLGGk..",
    ".kGGGGGGGLLGGGk.",
    ".kGLGGGGGGGGGGk.",
    ".kGGGGDGGGGGLGk.",
    "kGGGGGGGGGGGGGGk",
    "kGGLGGGGGDGGGGGk",
    "kGGGGGGGGGGGGLGk",
    ".kGGGDGGGGGGGGk.",
    ".kDGGGGGGLGGGDk.",
    "..kDDGGGGGGDDk..",
    "...kkDDDDDDkk...",
    ".....kkTTkk.....",
    "......kTtk......",
    "......kTtk......",
    "......kTtk......",
    "......kTtk......",
    ".....kTTtTk.....",
    "....kTTTttTk....",
]
PINE = [
    ".......kk.......",
    "......kPPk......",
    ".....kPpPPk.....",
    "....kPPpPPPk....",
    "....kkPPPPkk....",
    "...kPPPPPpPPk...",
    "..kPPpPPPPPPPk..",
    "..kkkPPPPPPkkk..",
    "..kPPPPPpPPPPk..",
    ".kPPPpPPPPPPPPk.",
    "kPPPPPPPPPPpPPPk",
    "kkkkPPPPPPPPkkkk",
    ".kPPPPPpPPPPPPk.",
    "kPPpPPPPPPPPPPPk",
    "kDDPPPPPPPPpPDDk",
    ".kkDDDDDDDDDDkk.",
    "......kTtk......",
    "......kTtk......",
    "......kTtk......",
    "......kTtk......",
    ".....kTTtTk.....",
    "....kTTTttTk....",
]
STUMP = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    ".....kkkkkk.....",
    "....kWWTWWWk....",
    "....kWTWWTWk....",
    "....kTWWWWTk....",
    "....kTTttTTk....",
    "...kTTTttTTTk...",
    "....kkkkkkkk....",
]
ROCK = [
    "................",
    "................",
    "................",
    "................",
    "................",
    ".......kkkk.....",
    ".....kkCCCCk....",
    "....kCCCVVCCk...",
    "...kCCVVCCCCCk..",
    "...kCCCCCCCcCk..",
    "..kCCCCCCCccCCk.",
    "..kcCCCCCCCCCck.",
    "..kccCCCCCCCcck.",
    "...kkccccccckk..",
    ".....kkkkkkk....",
    "................",
]
RUBBLE = [
    "................", "................", "................", "................",
    "................", "................", "................", "................",
    "................", "................", "................",
    "......kk........",
    ".....kCCk..kk...",
    "....kCcck.kCck..",
    ".....kkk...kk...",
    "................",
]
BUSH = [
    "................",
    "................",
    "................",
    "................",
    "......kkkk......",
    "....kkGGGGkk....",
    "...kGGQGGGLGk...",
    "..kGGqQGGGGGGk..",
    "..kGGGGGGQGGGk..",
    ".kGLGGGGGqQGGGk.",
    ".kGGQGGGGGGGLGk.",
    ".kGqQGGLGGGGGGk.",
    ".kDGGGGGGGQDDDk.",
    "..kDDDGGDDDDDk..",
    "...kkkkkkkkkk...",
    "................",
]
SCRAP = [
    "................", "................", "................", "................",
    "................", "................",
    "........kk......",
    ".......kMMk.....",
    "....kk.kMmkkk...",
    "...kMMkkMkOOMk..",
    "..kMOMMkkMMmMk..",
    "..kMmmOMMOMMMk..",
    ".kOMMMMmMMMOMmk.",
    ".kmmmmmmmmmmmmk.",
    "..kkkkkkkkkkkk..",
    "................",
]

# ---------------------------------------------------------------- camp
CAMPFIRE_BASE = [
    "................", "................", "................", "................",
    "................", "................", "................", "................",
    "................",
    "....kTkkkkkTk...",
    "...kWTTtkTTWk...",
    "..kCkWWTTWWkCk..",
    ".kCVkkkkkkkkCck.",
    ".kcCCkCVCkCCcck.",
    "..kkkkkkkkkkkk..",
    "................",
]
FLAMES = [
    [
        "................", "................", "................",
        ".......f........",
        "......fF........",
        "......fFf..f....",
        ".....fFFFf.ff...",
        "....fFFEFFfFf...",
        "....fFEEEFFFf...",
        "....fFEEEEFFf...",
        ".....fFEEFFf....",
        "................", "................", "................", "................", "................",
    ],
    [
        "................", "................", "................",
        "........f.......",
        "........Ff......",
        "...f...fFf......",
        "...ff.fFFFf.....",
        "...fFfFFEFFf....",
        "...fFFFEEEFf....",
        "...fFFEEEEFf....",
        "....fFFEEFf.....",
        "................", "................", "................", "................", "................",
    ],
]
WORKBENCH = [
    "................", "................", "................", "................",
    "................",
    "....kk....kk....",
    "...kMMk..kTTk...",
    "...kmMk..kTWk...",
    "kkkkkkkkkkkkkkkk",
    "kWWWWWWWWWWWWWWk",
    "kTTTTTTTTTTTTTTk",
    "kkkkkkkkkkkkkkkk",
    ".kTk........kTk.",
    ".kTk........kTk.",
    ".kTk........kTk.",
    ".kkk........kkk.",
]

# ---------------------------------------------------------------- creatures
RABBIT = [
    "....kk.kk.......",
    "...kwgkwgk......",
    "...kwgkwgk......",
    "....kwwwwk......",
    "...kwkwwwwk.....",
    "...kwwwwwwk.kk..",
    "....kkwwwwwkwwk.",
    "....kwwwwwwwwwk.",
    "....kwwwwwwwwk..",
    ".....kgkkkgkk...",
    ".....kk...kk....",
]
WOLF = [
    "................",
    "................",
    "..kk.kk.........",
    "..kZkkZk........",
    ".kZZZZZZk.......",
    ".kZYkZZZZk......",
    "kzZZZZZZZkkkkk..",
    "kzzkZZZZZZZZZZk.",
    ".kk.kZZZZZZZZZZk",
    "....kZZgggZZZZzk",
    "....kZggggZZZzk.",
    "....kzkzkkzkzk..",
    "....kzkzk.kzkzk.",
    "....kkkkk.kkkkk.",
    "................",
    "................",
]
WISP = [
    "................",
    "......kkkk......",
    "....kkAAAAkk....",
    "...kAAaaaaAAk...",
    "..kAAaaaaaaAAk..",
    "..kAaeeaaeeaAk..",
    "..kAaeeaaeeaAk..",
    "..kAAaaaaaaAAk..",
    "..kAAAAAAAAAAk..",
    "..kAAAAAAAAAAk..",
    "..kAAkAAAAkAAk..",
    "..kAk.kAAk.kAk..",
    "...k...kk...k...",
    "................",
]

# ---------------------------------------------------------------- item icons (8x8)
ICONS = {
    "log":        ["........", ".kkkkkk.", "kWTWTTtk", "kTWWTTtk", "kWTWTTtk", ".kkkkkk.", "........", "........"],
    "stone":      ["........", "...kkk..", "..kCVCk.", ".kCCCCck", ".kcCCcck", "..kkkkk.", "........", "........"],
    "scrap":      ["........", "..kk....", ".kMOkkk.", "kMmMMOMk", "kOMMmMMk", ".kkkkkk.", "........", "........"],
    "coal":       ["........", "..kkk...", ".kKKKk..", "kKMKKKk.", "kKKKKMk.", ".kkkkk..", "........", "........"],
    "berry":      ["....kG..", "...kGk..", "..kQQk..", ".kQqQQk.", ".kQQQQk.", "..kkkk..", "........", "........"],
    "raw_meat":   ["........", "..kkkk..", ".kUUUUk.", "kUUwUUUk", "kUUUUUkw", ".kkkkkkw", "........", "........"],
    "cooked_meat": ["........", "..kkkk..", ".knnnnk.", "knnWnnnk", "knnnnnkw", ".kkkkkkw", "........", "........"],
    "stew":       ["..W..W..", "...W....", "kkkkkkkk", "kTnQnTTk", ".kTTTTk.", "..kkkk..", "........", "........"],
    "bandage":    ["........", ".kkkkkk.", "kwwwwwwk", "kwwQQwwk", "kwwwwwwk", ".kkkkkk.", "........", "........"],
    "pelt":       ["........", ".kk..kk.", "kZZkkZZk", "kZZZZZZk", ".kZggZk.", ".kZZZZk.", "..kkkk..", "........"],
    "stone_axe":  ["..kkk...", ".kCCCk..", ".kCckTk.", "..kkTk..", "...kTk..", "...kTk..", "...kTk..", "...kk..."],
    "iron_axe":   ["..kkk...", ".kVMMk..", ".kMmkTk.", "..kkTk..", "...kTk..", "...kTk..", "...kTk..", "...kk..."],
    "spear":      [".....kk.", "....kVk.", "...kCk..", "..kTk...", ".kTk....", "kTk.....", "kk......", "........"],
    "torch":      ["...fk...", "..fFFk..", "..kEFk..", "...kk...", "...kTk..", "...kTk..", "...kTk..", "...kk..."],
    "lantern":    ["...kk...", "..k..k..", ".kkkkkk.", ".kMEEMk.", ".kMFEMk.", ".kkkkkk.", "........", "........"],
    "warm_coat":  ["........", ".kk..kk.", "kZZkkZZk", "kRRZZRRk", ".kRRRRk.", ".kRRRRk.", ".kkkkkk.", "........"],
    "fur":        ["........", "..kkkk..", ".kwgwwk.", "kwwgwgwk", "kgwwwwgk", ".kkkkkk.", "........", "........"],
    "mushroom":   ["..kkkk..", ".kuouuk.", "kuuuuouk", "kkkkkkkk", "..kook..", "..kook..", "..kkkk..", "........"],
    "iron_ore":   ["........", "...kkk..", "..kCOCk.", ".kCCCOck", ".kOcCcck", "..kkkkk.", "........", "........"],
    "iron":       ["........", "........", "..kkkkk.", ".kVVVMk.", "kMMMMmk.", "kkkkkk..", "........", "........"],
    "crystal":    ["....k...", "...kik..", "..kieik.", "..kieik.", "..kiiik.", "...kik..", "....k...", "........"],
    "arrow":      ["......kV", ".....kVk", "....kTk.", "...kTk..", "..kTk...", "kwTk....", "wwk.....", "........"],
    "bow":        ["..kk....", ".kTwk...", "kTk.w...", "kTk..w..", "kTk.w...", ".kTwk...", "..kk....", "........"],
    "iron_sword": [".....kk.", "....kVk.", "...kVk..", "..kVk...", "kkVk....", ".kTk....", "kTkk....", "kk......"],
    "crystal_blade": [".....kk.", "....kek.", "...kik..", "..kik...", "kkik....", ".kIk....", "kIkk....", "kk......"],
    "crystal_lantern": ["...kk...", "..k..k..", ".kkkkkk.", ".kieeik.", ".kieeik.", ".kkkkkk.", "........", "........"],
    "fur_hat":    ["........", "..kkkk..", ".kwgwwk.", "kwwwwwwk", "kTTTTTTk", ".kkkkkk.", "........", "........"],
    "iron_helmet": ["........", "..kkkk..", ".kVMMMk.", "kMMMMMmk", "kmkkkkmk", "kk....kk", "........", "........"],
    "leather_armor": ["........", ".kk..kk.", "khhkkhhk", "khdhhdhk", ".khhhhk.", ".khhhhk.", ".kkkkkk.", "........"],
    "iron_armor": ["........", ".kk..kk.", "kVMkkMVk", "kMMMMMmk", ".kMmmMk.", ".kMMMMk.", ".kkkkkk.", "........"],
    "swamp_boots": ["........", "..kkk...", "..kjjk..", "..kjjk..", "..kjjjkk", ".kjjjjjk", ".kkkkkkk", "........"],
    "swift_boots": ["........", "..kkk...", "..kBBk..", "..kBBk.i", "..kBBBkk", ".kBBBBBk", ".kkkkkkk", "........"],
    "small_sack": ["...kk...", "..kTTk..", ".kWWWWk.", "kWWTWWWk", "kWWWWWWk", ".kkkkkk.", "........", "........"],
    "big_pack":   ["..kkkk..", ".khhhhk.", "khhkkhhk", "khhwwhhk", "khhhhhhk", "khhhhhhk", ".kkkkkk.", "........"],
}

HEART = ["........", ".kk.kk..", "kffkffk.", "kfffffk.", ".kfffk..", "..kfk...", "...k....", "........"]
DRUMSTICK = ICONS["cooked_meat"]
SUN = ["...Y....", ".Y.Y.Y..", "..YYY...", "YYYYYYY.", "..YYY...", ".Y.Y.Y..", "...Y....", "........"]
MOON = ["..kkk...", ".kVVk...", "kVVk....", "kVVk....", "kVVVk.k.", ".kVVVVk.", "..kkkk..", "........"]
FLAME_ICON = ICONS["torch"][:3] + ["..kkk...", ".kTTTk..", "........", "........", "........"]
SNOWFLAKE = ["...a....", ".a.a.a..", "..aaa...", "aaaeaaa.", "..aaa...", ".a.a.a..", "...a....", "........"]


SHIELD = ["kkkkkkk.", "kVMMMVk.", "kMMMMMk.", "kMMVMMk.", ".kMMMk..", "..kMk...", "...k....", "........"]
BOOT = ICONS["swift_boots"]

# ---------------------------------------------------------------- biome trees & things
WILLOW = [
    ".....kkkkkk.....",
    "...kkJJJJJJkk...",
    "..kJJjJJJJjJJk..",
    ".kJJJJJJjJJJJJk.",
    ".kJjJJJJJJJJjJk.",
    "kJJJJjJJJJjJJJJk",
    "kJjkJJJJJJJJkjJk",
    "kJjkJjJTTJjJkjJk",
    "kjJkJjkTtkjJkJjk",
    "kjjkjjkTtkjjkjjk",
    "kjk.kjkTtkjk.kjk",
    ".k..kjkTtkjk..k.",
    ".....k.Tt.k.....",
    "......kTtk......",
    "......kTtk......",
    "......kTtk......",
    ".....kTTtTk.....",
    "....kTTTttTk....",
]
SNOW_PINE = recolour(PINE, {"p": "w", "D": "g"})
ELDER = recolour(OAK, {"G": "X", "L": "x", "D": "y", "T": "I", "t": "l"})
ORE = recolour(ROCK, {"V": "O"})
ORE[9] = "...kCOCCCCCcCk.."
ORE[11] = "..kcCCCOOCCCCck."
CRYSTAL = [
    "................",
    "................",
    "................",
    "................",
    "........k.......",
    ".......kek......",
    "...k...keik.....",
    "..kek.keiik..k..",
    "..keikkeiik.kek.",
    "..keiikeiikkeik.",
    "...keikeiikeik..",
    "...keikeiikeik..",
    "..kkkkkkkkkkkk..",
    ".kcCCcCCCcCCcck.",
    "..kkkkkkkkkkkk..",
    "................",
]
MUSHROOMS = [
    "................", "................", "................", "................",
    "................", "................",
    "....kkkk........",
    "...kuouuk.......",
    "..kuuuuouk.kkk..",
    "..kkkkkkkkuouk..",
    "....kook.kkkkkk.",
    "....kook..kok...",
    "...kGkkGk.kok...",
    "..kGGGGGGkkkGk..",
    "...kkkkkkkkkk...",
    "................",
]

# ---------------------------------------------------------------- new creatures
BOAR = [
    "................",
    "................",
    "....kk..........",
    "...khhkkkkkk....",
    "..khhhhhhhhhkk..",
    ".kdhkhhhhhhhhhk.",
    "kddhhhhhhhhhhhhk",
    "kwkdhhhhhhhhhhhk",
    ".kkkdhhhhhhhhhdk",
    "....kdhhhhhhhdk.",
    "....kdkdkkdkdk..",
    "....kdkdk.kdkdk.",
    "....kkkkk.kkkkk.",
]
GOAT = recolour(BOAR, {"h": "w", "d": "g"})
GOAT[2] = "...k.k.........."
GOAT[3] = "..kdkdkkkkkk...."
FROG = [
    "............",
    "..kk...kk...",
    ".kYkk.kYkk..",
    ".kGGGkGGGk..",
    "kGGGGGGGGGk.",
    "kGLGGGGGLGk.",
    "kGGDDDDDGGk.",
    ".kGGGGGGGk..",
    "kGk.kkk.kGk.",
    "kk.......kk.",
]
BOG_LURKER = [
    "................",
    "......kkkk......",
    "....kkjJJjkk....",
    "...kjJJJJJJjk...",
    "..kjJYkJJYkJjk..",
    "..kjJYYJJYYJjk..",
    ".kjJJJJJJJJJJjk.",
    ".kjJkkkkkkkkJjk.",
    ".kjJkwkwwkwkJjk.",
    "kjjJJkkkkkkJJjjk",
    "kjJJJJJJJJJJJJjk",
    "kjjjJjjJJjjJjjjk",
    ".kkjkkjkkjkkjkk.",
    "..k..k..k..k....",
]
THORNBACK = [
    "....k...k...k.......",
    "...ktk.ktk.ktk......",
    "..kjjjkjjjkjjjk.....",
    ".kjjjjjjjjjjjjjk....",
    "kjjfjjjjjjjjjjjjkk..",
    "kjjjjjjjjjjjjjjjjjk.",
    "kwkjjjjjjjjjjjjjjjk.",
    "kkkkjjjjjjjjjjjjjjjk",
    "...kjjjjtjjjtjjjjjjk",
    "...kjjjjjjjjjjjjjjk.",
    "...kjjkjjk..kjjkjjk.",
    "...kjjkjjk..kjjkjjk.",
    "...kkkkkkk..kkkkkkk.",
]


# ---------------------------------------------------------------- lost scouts
# "R" is the scarf -- every scout gets their own scarf colour from scouts.py
SCOUT = [
    "....kkkk....",
    "...kHHHHk...",
    "..kHHHHHHk..",
    "..kSkSSkSk..",
    "..kSSSSSSk..",
    "...kSSSSk...",
    "..kRRRRRRk..",
    "..krRRRRrk..",
    ".kSkBBBBkSk.",
    "..kkBBBBkk..",
    "...kNkkNk...",
    "...kNk.kNk..",
    "...kk..kk...",
]
CAGE = [
    "..kkkkkkkkkkkk..",
    ".kjTjjTjjTjjTjk.",
    ".kTTTTTTTTTTTTk.",
    ".kT..T..T..T.Tk.",
    ".kj..T..j..T.jk.",
    ".kT..j..T..j.Tk.",
    ".kT..T..T..T.Tk.",
    ".kj..T..j..T.jk.",
    ".kT..j..T..j.Tk.",
    ".kT..T..T..T.Tk.",
    ".kj..T..j..T.jk.",
    ".kT..T..T..T.Tk.",
    ".kTTTTTTTTTTTTk.",
    ".kjTjjTjjTjjTjk.",
    ".kkkkkkkkkkkkkk.",
]


class SpriteBank:
    """Builds every picture once at start-up, so drawing is fast later."""

    def __init__(self, biomes, scouts):
        self._ash_cache = {}
        self.scouts = {}
        for name, scout in scouts.items():
            palette = dict(PALETTE)
            palette["R"] = scout["scarf"]
            palette["r"] = tuple(c * 2 // 3 for c in scout["scarf"])
            self.scouts[name] = make_sprite(SCOUT, palette=palette)
        self.objects = {
            "oak": make_sprite(OAK),
            "pine": make_sprite(PINE),
            "willow": make_sprite(WILLOW),
            "snow_pine": make_sprite(SNOW_PINE),
            "elder": make_sprite(ELDER, 3),          # ancient trees are extra big!
            "stump": make_sprite(STUMP),
            "rock": make_sprite(ROCK),
            "ore": make_sprite(ORE),
            "crystal": make_sprite(CRYSTAL),
            "mushroom": make_sprite(MUSHROOMS),
            "rubble": make_sprite(RUBBLE),
            "bush": make_sprite(BUSH),
            "bush_empty": make_sprite(recolour(BUSH, {"Q": "G", "q": "L"})),
            "scrap": make_sprite(SCRAP),
            "workbench": make_sprite(WORKBENCH),
            "campfire": make_sprite(CAMPFIRE_BASE),
            "cage": make_sprite(CAGE),
        }
        self.flames = [make_sprite(frame) for frame in FLAMES]
        self.creatures = {
            "rabbit": make_sprite(recolour(RABBIT, {"w": "W", "g": "T"})),
            "snow_hare": make_sprite(RABBIT),
            "boar": make_sprite(BOAR),
            "goat": make_sprite(GOAT),
            "frog": make_sprite(FROG),
            "wolf": make_sprite(WOLF),
            "frost_wolf": make_sprite(recolour(WOLF, {"Z": "g", "z": "C", "Y": "i"})),
            "bog_lurker": make_sprite(BOG_LURKER),
            "thornback": make_sprite(THORNBACK, 3),
            "wisp": make_sprite(WISP),
        }
        self.icons = {name: make_sprite(rows, 3) for name, rows in ICONS.items()}
        self.small = {
            "heart": make_sprite(HEART, 3),
            "food": make_sprite(DRUMSTICK, 3),
            "sun": make_sprite(SUN, 3),
            "moon": make_sprite(MOON, 3),
            "red_moon": make_sprite(recolour(MOON, {"V": "f"}), 3),
            "flame": make_sprite(FLAME_ICON, 3),
            "cold": make_sprite(SNOWFLAKE, 3),
            "armor": make_sprite(SHIELD, 3),
            "speed": make_sprite(BOOT, 3),
        }
        self.ground = {}
        for name, biome in biomes.items():
            flowers = biome["flowers"]
            self.ground[name] = [self._speckled(sum(map(ord, name)) + i, biome["ground"],
                                                [(c, 18) for c in biome["speckles"]],
                                                [(236, 236, 240), (240, 120, 160)][i % 2:i % 2 + 1]
                                                if flowers and i < 2 else ())
                                 for i in range(4)]
        self.dirt = [self._speckled(20 + i, (176, 138, 96), [((154, 118, 80), 22), ((196, 160, 116), 10)])
                     for i in range(3)]
        self.water = [self._water_tile(i, (64, 132, 190), (116, 178, 224)) for i in range(4)]
        self.bog = [self._water_tile(i, (70, 86, 58), (104, 120, 76)) for i in range(4)]
        self.ice = [self._ice_tile(i) for i in range(2)]
        self.mist = [self._mist_tile(i) for i in range(3)]

    def ash(self, facing, frame, equipment):
        """Ash's picture, wearing whatever is equipped (made once, then remembered)."""
        key = (facing, frame, equipment.get("head"), equipment.get("body"), equipment.get("feet"))
        if key not in self._ash_cache:
            palette = dict(PALETTE)
            for slot in ("head", "body", "feet"):
                palette.update(OUTFITS.get(equipment.get(slot), {}))
            head, body, legs = {
                "down": (ASH_HEAD_DOWN, ASH_BODY, ASH_LEGS),
                "up": (ASH_HEAD_UP, ASH_BODY, ASH_LEGS),
                "left": (ASH_HEAD_SIDE, ASH_BODY_SIDE, ASH_LEGS_SIDE),
                "right": (ASH_HEAD_SIDE, ASH_BODY_SIDE, ASH_LEGS_SIDE),
            }[facing]
            img = make_sprite(head + body + legs[frame], palette=palette)
            if facing == "right":
                img = pygame.transform.flip(img, True, False)
            self._ash_cache[key] = img
        return self._ash_cache[key]

    # Ground tiles are painted with random speckles instead of strings,
    # so every patch of grass looks a little different.
    def _speckled(self, seed, base, dots, extras=()):
        rng = random.Random(seed)
        tile = pygame.Surface((TILE, TILE))
        tile.fill(base)
        for colour, count in dots:
            for _ in range(count):
                x = rng.randrange(0, TILE, PIXEL)
                y = rng.randrange(0, TILE, PIXEL)
                tile.fill(colour, (x, y, PIXEL, PIXEL * rng.choice((1, 2))))
        for colour in extras:
            x = rng.randrange(4, TILE - 6, PIXEL)
            y = rng.randrange(4, TILE - 6, PIXEL)
            tile.fill(colour, (x, y, PIXEL, PIXEL))
            tile.fill((255, 240, 120), (x, y + PIXEL, PIXEL, PIXEL))
        return tile

    def _water_tile(self, i, base, shine):
        tile = pygame.Surface((TILE, TILE))
        tile.fill(base)
        for row in range(4):
            y = (row * 8 + i * 2) % TILE
            x = (row * 11 + i * 4) % TILE
            tile.fill(shine, (x, y, 8, PIXEL))
        return tile

    def _ice_tile(self, i):
        tile = pygame.Surface((TILE, TILE))
        tile.fill((178, 214, 236))
        rng = random.Random(40 + i)
        for _ in range(3):
            x, y = rng.randrange(0, TILE - 10, 2), rng.randrange(0, TILE, 2)
            tile.fill((230, 244, 252), (x, y, 10, PIXEL))
        return tile

    def _mist_tile(self, i):
        tile = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        tile.fill((214, 218, 230, 225))
        rng = random.Random(60 + i)
        for _ in range(14):
            x, y = rng.randrange(0, TILE, 4), rng.randrange(0, TILE, 4)
            shade = rng.choice(((236, 238, 246, 240), (190, 196, 212, 220)))
            tile.fill(shade, (x, y, 8, 4))
        return tile
