"""
settings.py -- the GAME RULES, written as plain Python variables.
=================================================================

🧒 KID ZONE: you are ALLOWED to change anything in this file!

Every line here is a *variable*: a name, an equals sign, and a value.
Change a number, save the file, and run the game again to see what
happens. (Lesson 2 taught you variables -- this is them doing real work!)

If the game breaks, don't worry: change the number back.

More rules live in other KID ZONE files:
    recipes.py   -- items, gear and crafting
    biomes.py    -- the different lands of the forest
    bestiary.py  -- every animal and monster
"""

# ---------------------------------------------------------------
# 🏆 How do you win?
# ---------------------------------------------------------------
NIGHTS_TO_WIN = 20          # survive this many nights to win the game

# ---------------------------------------------------------------
# ⏰ Time  (in seconds of real time)
# ---------------------------------------------------------------
DAY_LENGTH = 150            # how long the sunny part lasts
NIGHT_LENGTH = 100          # how long the scary dark part lasts
HOWLING_MOON_EVERY = 5      # every 5th night is a Howling Moon: twice the hunters!
NIGHT_SHORTER_PER_SCOUT = 0.15  # each rescued scout makes nights 15% shorter

# ---------------------------------------------------------------
# 🧍 The player
# ---------------------------------------------------------------
PLAYER_NAME = "Ash"
PLAYER_SPEED = 150          # pixels per second
PLAYER_MAX_HEALTH = 100
PLAYER_MAX_HUNGER = 100
HUNGER_PER_SECOND = 0.45    # how fast your tummy empties
STARVING_DAMAGE = 2         # health lost per second when hunger is 0
COLD_DAMAGE = 3             # health lost per second when you're freezing
REGEN_PER_SECOND = 0.6      # health you heal per second when your tummy is full
INVENTORY_SLOTS = 12        # bag slots before you craft a sack or pack
ARMOR_PER_POINT = 0.08      # each armor point blocks 8% of damage
WARMTH_PER_POINT = 0.25     # each warmth point blocks 25% of the cold
MUD_SLOW = 0.65             # swamp mud makes you this fast (0.65 = 65% speed)

# ---------------------------------------------------------------
# 🔥 The campfire
# ---------------------------------------------------------------
FIRE_START_FUEL = 60        # seconds of fuel you start with
FIRE_BURN_PER_SECOND = 1.0  # fuel used every second
FIRE_MAX_FUEL = 240         # (how much fuel each item gives lives in recipes.py)
FIRE_LIGHT_BASE = 170       # light radius (pixels) at fire level 1
FIRE_LIGHT_PER_LEVEL = 45   # extra radius every time you upgrade

# ---------------------------------------------------------------
# 🌲 The forest
# ---------------------------------------------------------------
WORLD_SIZE = 132            # the world is WORLD_SIZE x WORLD_SIZE tiles
REGROW_SECONDS = 240        # chopped trees grow back after this long

# ---------------------------------------------------------------
# 🐺 How many creatures are around you
# ---------------------------------------------------------------
DAY_ANIMALS = 10            # rabbits, boars, frogs... near you in the daytime
NIGHT_HUNTERS_FIRST = 3     # hunters (wolves etc.) on night 1
NIGHT_HUNTERS_PER_NIGHT = 0.5   # each night adds this many more
NIGHT_HUNTERS_MAX = 14
WISP_FIRST_NIGHT = 3        # gloom wisps appear from this night on

# ---------------------------------------------------------------
# 💾 Saving
# ---------------------------------------------------------------
AUTOSAVE_AT_DAWN = True     # save automatically every morning

# ---------------------------------------------------------------
# 🖥️ Screen  (you probably don't need to change these)
# ---------------------------------------------------------------
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
FPS = 60
TILE = 32                   # one tile on screen is 32x32 pixels
PIXEL = 2                   # each sprite pixel is drawn 2x2 big (chunky pixel art!)
