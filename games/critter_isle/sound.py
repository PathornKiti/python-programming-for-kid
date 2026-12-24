"""
sound.py -- every sound and every song in Critter Isle, made with maths.
========================================================================

🧒 KID ZONE: change EFFECTS and LAND_SONGS as much as you like!

There are NO sound files here and nothing is copied from anybody. The computer
makes each sound by itself, 22050 tiny numbers for every second. The songs are
made up by the computer too: it takes a walk up and down a scale, and the "seed"
decides the walk. A new seed is a brand new song that nobody has ever heard!

Something stole the songs of the island, so most notes of a land's song are
MISSING at first. Win its gem, and the whole song comes back.
"""
import functools
import math
import random
from array import array

import pygame

import settings
from critters import CRITTERS

RATE = 22050                # numbers per second
TABLE = 1024                # one wave is stored in this many steps

# ---------------------------------------------------------------- 🔊 effects
# Every effect is a list of layers:
#     (start, seconds, from pitch, to pitch, loudness, wave)
# A pitch is in Hertz (200 = low, 2000 = high). A wave is "sine" (soft),
# "triangle", "square" (like an old computer) or "noise" (wind, hits, splashes).
EFFECTS = {
    "swing":    [(0, 0.14, 900, 2600, 0.10, "noise")],
    "chop":     [(0, 0.09, 260, 120, 0.55, "triangle"), (0, 0.05, 2400, 900, 0.35, "noise")],
    "clink":    [(0, 0.16, 1710, 1650, 0.22, "sine"), (0, 0.10, 2890, 2800, 0.12, "sine"), (0, 0.05, 5000, 1800, 0.35, "noise")],
    "rustle":   [(0, 0.10, 5200, 3000, 0.22, "noise"), (0.07, 0.10, 4200, 6000, 0.16, "noise")],
    "break":    [(0, 0.22, 1500, 300, 0.45, "noise"), (0, 0.16, 190, 70, 0.6, "triangle")],
    "bonk":     [(0, 0.12, 420, 150, 0.6, "triangle"), (0, 0.04, 2600, 1200, 0.3, "noise")],
    "nope":     [(0, 0.09, 196, 190, 0.22, "square"), (0.11, 0.13, 156, 150, 0.22, "square")],
    "pickup":   [(0, 0.06, 660, 700, 0.22, "triangle"), (0.05, 0.12, 990, 1010, 0.22, "triangle")],
    "craft":    [(0, 0.07, 300, 240, 0.4, "triangle"), (0.10, 0.07, 340, 270, 0.4, "triangle"), (0.22, 0.30, 880, 884, 0.25, "sine"), (0.22, 0.30, 1320, 1324, 0.12, "sine")],
    "dig":      [(0, 0.16, 900, 350, 0.42, "noise"), (0, 0.10, 150, 90, 0.4, "sine")],
    "pour":     [(i * 0.05, 0.09, 700 + i * 90 % 400, 1100 + i * 130 % 500, 0.13, "sine") for i in range(9)] + [(0, 0.5, 3600, 4200, 0.07, "noise")],
    "plant":    [(0, 0.08, 240, 330, 0.35, "sine"), (0.08, 0.10, 330, 520, 0.25, "sine")],
    "place":    [(0, 0.08, 210, 130, 0.6, "triangle"), (0, 0.03, 1800, 900, 0.25, "noise")],
    "eat":      [(0, 0.06, 1500, 700, 0.32, "noise"), (0.13, 0.06, 1300, 600, 0.32, "noise"), (0.26, 0.07, 1500, 500, 0.32, "noise")],
    "heal":     [(i * 0.07, 0.35, f, f * 1.01, 0.16, "sine") for i, f in enumerate((523, 698, 880, 1175))],
    "shield":   [(0, 0.30, 300, 620, 0.25, "triangle"), (0.05, 0.40, 930, 940, 0.12, "sine")],
    "boost":    [(0, 0.35, 140, 420, 0.24, "square"), (0, 0.35, 280, 850, 0.18, "triangle")],
    "throw":    [(0, 0.20, 500, 1300, 0.18, "sine"), (0, 0.12, 1500, 3500, 0.10, "noise")],
    "wobble":   [(0, 0.10, 500, 380, 0.3, "triangle"), (0.5, 0.10, 520, 390, 0.3, "triangle"), (1.0, 0.10, 540, 400, 0.3, "triangle")],
    "pop":      [(0, 0.07, 300, 1100, 0.4, "sine"), (0, 0.05, 3000, 2000, 0.2, "noise")],
    "shoot":    [(0, 0.13, 1100, 480, 0.16, "triangle")],
    "ouch":     [(0, 0.16, 300, 140, 0.4, "square"), (0, 0.08, 1200, 500, 0.3, "noise")],
    "faint":    [(0, 0.55, 520, 110, 0.35, "triangle")],
    "alert":    [(0, 0.08, 700, 720, 0.25, "square"), (0.10, 0.14, 1040, 1060, 0.25, "square")],
    "door":     [(0, 0.10, 170, 120, 0.5, "triangle"), (0.09, 0.20, 700, 380, 0.16, "noise")],
    "tick":     [(0, 0.03, 900, 880, 0.12, "triangle")],
    "select":   [(0, 0.05, 620, 640, 0.18, "triangle"), (0.04, 0.09, 830, 840, 0.18, "triangle")],
    "treasure": [(i * 0.06, 0.4, f, f, 0.15, "sine") for i, f in enumerate((587, 740, 988, 1109, 1480))],
    # little tunes
    "level":    [(i * 0.09, 0.28, f, f, 0.2, "triangle") for i, f in enumerate((440, 587, 554, 740, 880))],
    "quest":    [(i * 0.12, 0.36, f, f, 0.2, "triangle") for i, f in enumerate((392, 494, 440, 587, 740))] + [(0.48, 0.6, 294, 294, 0.16, "sine")],
    "caught":   [(i * 0.11, 0.34, f, f, 0.2, "triangle") for i, f in enumerate((466, 622, 698, 622, 932))] + [(0.44, 0.7, 311, 311, 0.18, "sine")],
    "morning":  [(i * 0.16, 0.6, f, f, 0.15, "sine") for i, f in enumerate((440, 659, 587, 988))],
    "night":    [(i * 0.24, 0.8, f, f, 0.15, "sine") for i, f in enumerate((659, 494, 554, 330))],
    "boss":     [(0, 0.8, 90, 60, 0.6, "triangle"), (0.0, 0.5, 700, 150, 0.3, "noise"), (0.35, 0.7, 104, 98, 0.3, "square")],
    "fanfare":  [(t, 0.42, f * k, f * k, v, "triangle") for t, f in ((0, 349), (0.16, 440), (0.32, 392), (0.48, 523), (0.80, 587), (1.0, 698)) for k, v in ((1, 0.18), (0.5, 0.12), (1.5, 0.07))],
    "evolve":   [(i * 0.15, 0.22, 330 * 1.045 ** i, 340 * 1.045 ** i, 0.08 + i * 0.006, "triangle") for i in range(20)] + [(3.0 + i * 0.09, 1.3, f, f, 0.15, "sine") for i, f in enumerate((440, 554, 740, 880, 1109))],
    # one for each element, when a hit lands
    "leaf":     [(0, 0.12, 4500, 2200, 0.3, "noise"), (0.05, 0.10, 520, 300, 0.25, "triangle")],
    "fire":     [(0, 0.34, 600, 1800, 0.45, "noise"), (0, 0.2, 170, 80, 0.4, "triangle")],
    "water":    [(0, 0.22, 2600, 900, 0.3, "noise"), (0.02, 0.12, 320, 900, 0.3, "sine"), (0.12, 0.10, 500, 1200, 0.2, "sine")],
    "rock":     [(0, 0.24, 500, 180, 0.42, "noise"), (0, 0.2, 120, 55, 0.5, "triangle")],
    "spark":    [(i * 0.035, 0.05, 2200 - i * 230, 700, 0.17, "square") for i in range(6)] + [(0, 0.2, 7000, 4000, 0.16, "noise")],
    "ice":      [(i * 0.03, 0.25, f, f * 0.99, 0.13, "sine") for i, f in enumerate((2093, 2637, 3136, 2349))] + [(0, 0.06, 7000, 5000, 0.2, "noise")],
    "shadow":   [(0, 0.34, 420, 90, 0.28, "square"), (0, 0.30, 433, 84, 0.2, "triangle")],
    "star":     [(i * 0.04, 0.3, f, f, 0.13, "sine") for i, f in enumerate((1175, 1480, 1760, 2217))],
    "wild":     [(0, 0.11, 360, 140, 0.55, "triangle"), (0, 0.05, 1800, 900, 0.3, "noise")],
}
JINGLES = {"level": 0.7, "quest": 1.1, "caught": 1.2, "morning": 1.1, "night": 1.6, "fanfare": 1.6, "evolve": 4.8}     # the music gets quiet for these

# ---------------------------------------------------------------- 🎵 songs
# "scale": which notes may be used (0 to 11, counted up from "root").
# "speed": beats per minute.    "lead": who plays the tune.    "seed": WHICH tune!
HAPPY, SAD, MISTY, DUSTY, BRIGHT = (0, 2, 4, 7, 9), (0, 3, 5, 7, 10), (0, 2, 3, 7, 9), (0, 1, 5, 7, 8), (0, 2, 4, 6, 7, 9, 11)
LAND_SONGS = {
    "title":    {"root": 60, "scale": HAPPY, "speed": 104, "lead": "flute", "seed": 2026, "drums": True},
    "meadow":   {"root": 60, "scale": HAPPY, "speed": 96, "lead": "flute", "seed": 11},
    "beach":    {"root": 65, "scale": HAPPY, "speed": 88, "lead": "pluck", "seed": 23},
    "forest":   {"root": 57, "scale": MISTY, "speed": 80, "lead": "flute", "seed": 37},
    "desert":   {"root": 62, "scale": DUSTY, "speed": 92, "lead": "pluck", "seed": 41},
    "mountain": {"root": 55, "scale": SAD, "speed": 76, "lead": "horn", "seed": 53},
    "snow":     {"root": 64, "scale": BRIGHT, "speed": 72, "lead": "bell", "seed": 67},
    "volcano":  {"root": 52, "scale": SAD, "speed": 100, "lead": "horn", "seed": 71, "drums": True},
    "cave":     {"root": 50, "scale": MISTY, "speed": 60, "lead": "bell", "seed": 83},
    "indoors":  {"root": 65, "scale": HAPPY, "speed": 92, "lead": "pluck", "seed": 97},
    "arena":    {"root": 57, "scale": SAD, "speed": 116, "lead": "pluck", "seed": 101, "drums": True},
    "fight":    {"root": 57, "scale": SAD, "speed": 138, "lead": "pluck", "seed": 113, "drums": True},
    "guardian": {"root": 53, "scale": DUSTY, "speed": 150, "lead": "horn", "seed": 127, "drums": True},
}
QUIET = 0.35                # how many notes of a song are left before you win it back
ENDING_SPEED = {"A brave song": 1.1, "A funny song": 1.3, "A gentle song": 0.8}       # the song you teach at the end

# instrument -> (how loud each overtone is, how fast it starts, how fast it fades, seconds)
INSTRUMENTS = {
    "flute": ((1, 0.22, 0.07), 0.05, 2.2, 0.9),
    "bell":  ((1, 0, 0.35, 0, 0, 0.16), 0.004, 5.0, 1.4),
    "pluck": ((1, 0.55, 0.32, 0.2, 0.12, 0.08), 0.004, 6.0, 0.8),
    "horn":  ((1, 0.6, 0.45, 0.22, 0.1), 0.06, 2.4, 0.9),
    "pad":   ((1, 0.12, 0.05), 0.3, 1.4, 1.9),
    "bass":  ((1, 0.3, 0.1), 0.01, 3.4, 0.8),
}


# ================================================================ the maths
def wave_table(overtones):
    total = sum(overtones)
    return [sum(v * math.sin(math.tau * (n + 1) * i / TABLE) for n, v in enumerate(overtones)) / total for i in range(TABLE)]


WAVES = {
    "sine": wave_table((1,)),
    "triangle": [1 - 4 * abs((i / TABLE + 0.25) % 1 - 0.5) for i in range(TABLE)],
    "square": wave_table([1 / n if n % 2 else 0 for n in range(1, 10)]),        # a square with soft corners
}


def make_effect(layers, pitch=1.0):
    """Add all the layers together into one list of numbers."""
    rng = random.Random(7)
    mix = [0.0] * int(RATE * max(start + seconds for start, seconds, *_ in layers) + 1)
    for start, seconds, low, high, loud, wave in layers:
        n, first, spot = int(seconds * RATE), int(start * RATE), 0.0
        step, bend = low * pitch / RATE, (high - low) * pitch / RATE / n
        table, value = WAVES.get(wave), rng.uniform(-1, 1)
        for i in range(n):
            if table:
                value = table[int(spot * TABLE) % TABLE]
            elif spot >= 1:                             # noise: a new random number, `pitch` times a second
                spot, value = spot % 1, rng.uniform(-1, 1)
            fade = 1 - i / n
            mix[first + i] += value * loud * fade * min(1, i / 60)
            spot += step
            step += bend
    return to_sound(mix)


def make_note(instrument, note):
    overtones, attack, fade, seconds = INSTRUMENTS[instrument]
    table, n = instrument_wave(instrument), int(seconds * RATE)
    step = 440 * 2 ** ((note - 69) / 12) * TABLE / RATE
    rise = attack * RATE
    return to_sound([table[int(i * step) % TABLE] * min(1, i / rise) * math.exp(-fade * i / RATE) * min(1, (n - i) / 900) * 0.5
                     for i in range(n)])


@functools.lru_cache(maxsize=None)
def instrument_wave(instrument):
    return wave_table(INSTRUMENTS[instrument][0])


def to_sound(numbers):
    return pygame.mixer.Sound(buffer=array("h", [int(max(-1, min(1, v)) * 32000) for v in numbers]))


def make_rain():
    """Soft noise that can repeat for ever."""
    rng = random.Random(5)
    noise = [rng.uniform(-1, 1) for _ in range(RATE * 2)]
    value, smooth = 0.0, []
    for _ in range(2):                                  # twice round, so the end fits the start
        smooth = []
        for n in noise:
            value += (n - value) * 0.22
            smooth.append(value * 0.7)
    return to_sound(smooth)


def cry(species):
    """Every critter has its own voice. Big ones are lower. The name decides the rest."""
    rng = random.Random("voice of " + species)
    base = 1500 - 11 * min(90, CRITTERS[species]["hp"]) + rng.uniform(-160, 160)
    wave, layers, start = rng.choice(("triangle", "triangle", "square", "sine")), [], 0.0
    for _ in range(rng.choice((1, 2, 2, 3))):
        length = rng.uniform(0.07, 0.17)
        layers.append((start, length, base * rng.uniform(0.75, 1.3), base * rng.uniform(0.7, 1.5), 0.16 if wave == "square" else 0.28, wave))
        start += length * rng.uniform(0.7, 1.2)
    return layers


# ================================================================ making up a song
@functools.lru_cache(maxsize=None)
def compose(name, verse):
    """Make up 64 steps of music (8 bars). Each step is a list of (instrument, note, loudness).
    The tune goes  A  A'  B  A'  : we like to hear things again, but not too often!"""
    song = LAND_SONGS[name]
    scale, root = song["scale"], song["root"]
    rng = random.Random("{} {}".format(song["seed"], name))             # the same tune A in every verse...
    other = random.Random("{} {} {}".format(song["seed"], name, verse))     # ...but a new B

    def pitch(degree):
        return root + 12 * (degree // len(scale)) + scale[degree % len(scale)]

    def phrase(dice):
        """16 steps: a walk up and down the scale, with holes to breathe."""
        notes, spot = [None] * 16, dice.randrange(2, 7)
        for step in range(15):
            if dice.random() < (0.9 if step % 4 == 0 else 0.6 if step % 2 == 0 else 0.22) and step not in (7, 13, 14):
                notes[step] = spot
                move = dice.choice((-2, -1, -1, 1, 1, 2, 3))
                spot += move if 0 <= spot + move <= 8 else -move        # turn round at the ends
        return notes
    a, b = phrase(rng), phrase(other)
    again = a[:12] + [rng.randrange(3) if i == 0 else None for i in range(4)]       # the same, but it lands somewhere restful
    tune = a + again + b + again
    chords = [0] + [rng.randrange(len(scale)) for _ in range(2)] + [rng.choice((2, 3))]
    steps = []
    for i in range(64):
        now, chord = [], chords[i // 8 % 4]
        if tune[i] is not None:
            now.append((song["lead"], pitch(tune[i]) + (12 if root < 58 else 0), 0.55))
        if i % 8 == 0:
            now += [("pad", pitch(chord), 0.30), ("pad", pitch(chord + 2), 0.24)]
        if i % 8 in ((0, 3, 6) if song.get("drums") else (0, 4)):
            now.append(("bass", pitch(chord) - 24 + (12 if root < 56 else 0), 0.5))
        if song.get("drums"):
            if i % 4 == 0:
                now.append(("boom", 0, 0.5))
            if i % 4 == 2:
                now.append(("clap", 0, 0.22))
            now.append(("shake", 0, 0.10 if i % 2 else 0.05))
        steps.append(now)
    return steps


DRUMS = {"boom": [(0, 0.16, 130, 45, 0.9, "sine")], "clap": [(0, 0.10, 2300, 1500, 0.6, "noise")], "shake": [(0, 0.04, 9000, 8000, 0.6, "noise")]}


class SoundBox:
    """Plays everything. If the computer has no speakers, it just stays silent."""
    MUSIC_CHANNELS = 12

    @staticmethod
    def get_ready():
        """Call this BEFORE pygame.init()."""
        pygame.mixer.pre_init(RATE, -16, 1, 512, allowedchanges=0)

    def __init__(self):
        self.works = pygame.mixer.get_init() is not None
        self.music, self.effects = settings.MUSIC_VOLUME > 0, settings.SOUND_VOLUME > 0
        self.song, self.verse, self.step, self.next_time = None, 0, 0, 0
        self.channel, self.quiet_until, self.last, self.rain = 0, 0, {}, None
        self.practice = []          # notes to make before the band can start
        if self.works:
            for name in EFFECTS:
                self.effect(name, 1.0)                  # make them all now, so nothing hiccups later
            pygame.mixer.set_num_channels(32)
            pygame.mixer.set_reserved(self.MUSIC_CHANNELS + 1)          # the last one of these is for the rain

    @functools.lru_cache(maxsize=600)
    def note(self, instrument, note):
        return make_effect(DRUMS[instrument]) if instrument in DRUMS else make_note(instrument, note)

    @functools.lru_cache(maxsize=400)
    def effect(self, name, pitch):
        return make_effect(cry(name[4:]) if name.startswith("cry ") else EFFECTS[name], pitch)

    def play(self, name, pitch=None):
        """Play an effect, or "cry bumbun" for the voice of a critter."""
        now = pygame.time.get_ticks()
        if not self.works or not self.effects or now - self.last.get(name, -99) < 50:
            return
        self.last[name] = now
        if name in JINGLES:
            self.quiet_until = max(self.quiet_until, now + JINGLES[name] * 1000)
            pitch = 1.0
        # a tiny bit higher or lower every time, so chopping doesn't sound like a machine
        sound = self.effect(name, pitch or random.choice((0.94, 1.0, 1.06)))
        sound.set_volume(settings.SOUND_VOLUME)
        sound.play()

    def stop(self, name):
        if self.works:
            self.effect(name, 1.0).fadeout(200)
            self.quiet_until = 0

    @staticmethod
    def choose_song(game):
        """Which song fits this place, and how much of it is back? (0 to 1)"""
        if game.state == "title":
            return "title", 1.0
        if game.boss_fight and game.boss_fight["land"] != "arena":
            return "guardian", 1.0
        if game.in_fight():
            return "fight", 1.0
        land = game.world.land_at(game.player.x, game.player.y)
        land = land if land in LAND_SONGS else "meadow"
        if game.won or land in ("indoors", "arena") or land in game.gems:
            return land, 1.0
        if land in ("meadow", "beach"):                 # home: a bit more comes back with every gem
            return land, QUIET + (1 - QUIET) * min(5, len(game.gems)) / 5
        return land, QUIET

    def update(self, game):
        """Call this for every picture: it plays the notes whose time has come."""
        if not self.works:
            return
        self.update_rain(game)
        now = pygame.time.get_ticks()
        song, share = self.choose_song(game)
        if song != self.song:
            for i in range(self.MUSIC_CHANNELS):
                pygame.mixer.Channel(i).fadeout(500)
            self.song, self.verse, self.step, self.next_time = song, 0, 0, now + 350
            self.practice = sorted({(who, note) for verse in range(4) for step in compose(song, verse) for who, note, _ in step})
        if self.practice and self.music:                # one note per picture, so the game stays smooth
            self.note(*self.practice.pop())
            return
        if not self.music or now < self.next_time:
            return
        info = LAND_SONGS[song]
        speed = info["speed"] * (ENDING_SPEED.get(game.song, 1) if song in ("meadow", "beach") else 1)
        self.next_time += 30000 / speed                 # two steps in a beat
        if self.next_time < now - 200:                  # the game was busy: don't hurry to catch up
            self.next_time = now
        loud = settings.MUSIC_VOLUME * (0.25 if now < self.quiet_until else 1) * (0.7 if game.menus and game.state != "title" else 1)
        for instrument, note, volume in compose(song, self.verse % 4)[self.step]:
            # The missing notes are always the same ones, so the song has real holes in it.
            if instrument == info["lead"] and share < 1 and random.Random(self.step * 31 + len(song)).random() > share:
                continue
            channel = pygame.mixer.Channel(self.channel)
            self.channel = (self.channel + 1) % self.MUSIC_CHANNELS
            channel.play(self.note(instrument, note))
            channel.set_volume(volume * loud)
        self.step += 1
        if self.step == 64:
            self.step, self.verse = 0, self.verse + 1

    def update_rain(self, game):
        channel, wet = pygame.mixer.Channel(self.MUSIC_CHANNELS), game.painter.scenery.falling["rain"]
        if game.state == "title" or wet < 0.03 or not self.effects:
            if channel.get_busy():
                channel.stop()
            return
        if not channel.get_busy():
            self.rain = self.rain or make_rain()
            channel.play(self.rain, loops=-1)
        channel.set_volume(0.5 * wet * settings.SOUND_VOLUME)
