"""
settings.py -- the GAME RULES of Critter Isle, as plain Python variables.
=========================================================================

🧒 KID ZONE: you are ALLOWED to change anything in this file!

Change a number, save the file, and run the game again. If something
breaks, don't worry: change it back.

More KID ZONE files:
    critters.py  -- every critter, move and type
    items.py     -- items, crafting recipes and blocks
    families.py  -- the critter factory: invent your own!
    lands.py     -- the lands of the island, guardians and dungeons
    story.py     -- the story, the quests and the ending
    art.py       -- what every critter looks like
    models.py    -- the 3D shapes of everything
    sound.py     -- every sound and every song
"""

# ---------------------------------------------------------------- 🧍 you
PLAYER_SPEED = 150          # pixels per second
MAX_HEALTH = 100
MAX_HUNGER = 100
HUNGER_PER_SECOND = 0.18    # how fast your tummy empties
STARVING_DAMAGE = 1.5       # health lost per second when hunger is 0
WEATHER_DAMAGE = 2.0        # health lost per second when too cold or too hot
REGEN_PER_SECOND = 1.0      # health gained per second when your tummy is full
REACH = 2.6                 # how many tiles away you can mine and build (mouse)

START_ITEMS = {"charm": 5, "potion": 2, "berry": 3, "hoe": 1, "watering_can": 1, "turnip_seed": 6}

# ---------------------------------------------------------------- ⏰ time
DAY_LENGTH = 240            # seconds of daylight
NIGHT_LENGTH = 120          # seconds of night
REGROW_SECONDS = 200        # trees and bushes grow back after this long
PLANTER_SECONDS = 80        # how long berries take in a planter

# ---------------------------------------------------------------- 🐾 critters
STARTER_LEVEL = 5
SQUAD_SIZE = 1              # how many critters are out with you (press R to swap). Try 3!
AUTO_SKILLS = False         # True = your critter picks its own skills, so you can just watch
RUN_AWAY = 0.25             # below 25% health it runs away, until you help it
TEAM_SIZE = 6               # how many you carry. More critters than this wait at the ranch
XP_PER_LEVEL = 25           # XP to level up = this x level x level.
                            # THE BIG KNOB: 25 is a huge adventure, 2 is a short one!
                            # (python how_long.py tells you how long)
WAKE_UP_SECONDS = 45        # a fainted critter wakes up after this long
REST_HEAL = 0.03            # out of a fight, critters heal 3% every second
WILD_CRITTERS = 9           # how many wild critters roam near you
GUARDIAN_HEALTH = 3         # guardians have this many times more health...
GUARDIAN_POWER = 0.6        # ...but hit this much softer (1.0 = super hard!)
TORCH_SAFE_TILES = 6        # wild critters stay this far from torches

# ---------------------------------------------------------------- 🌍 world
WORLD_SIZE = 150            # the island is this many tiles wide

# ---------------------------------------------------------------- 🔊 sound
MUSIC_VOLUME = 0.45         # 0 = no music, 1 = very loud
SOUND_VOLUME = 0.6          # 0 = no sounds. (You can also turn both off in the pause menu.)

# ---------------------------------------------------------------- 🖥️ screen
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
FPS = 60
SHAKE = 1.0                 # how much big hits shake the screen (0 = not at all)
RAINY_DAYS = 0.35           # how many days have rain (0 = never, 1 = every day)
TILE = 32
