"""
world.py -- builds the forest and remembers what's on every tile.
==================================================================

The world is a grid of tiles. Each tile has:
  * a GROUND  ("grass", "dirt", "water", "bog" or "ice")
  * a BIOME   ("meadow", "pine", "swamp", ... -- see biomes.py)
  * a RING    (0 in the middle, bigger further out)
  * maybe an OBJECT on top (a tree, a rock, a bush...)

Objects live in a dictionary whose keys are (column, row) pairs:

    world.objects[(45, 40)]  -->  {"kind": "tree", "look": "oak", "hp": 6}

The forest is made with random numbers, but from a SEED. The same seed
always makes the exact same forest -- that's how the save file can
rebuild your world without storing every blade of grass.
"""
import math
import random

import settings
from biomes import BIOMES, RING_EDGES
from scouts import SCOUTS
from settings import TILE

BLOCKING = {"tree", "rock", "ore", "crystal", "campfire", "workbench", "cage"}
START_HP = {"rock": 8, "ore": 12, "crystal": 10, "scrap": 3}
TREE_HP = {"oak": 6, "pine": 6, "willow": 5, "snow_pine": 8, "elder": 14}
# Some things are too hard for weak tools: you need at least this much "chop".
NEEDS_CHOP = {"ore": 3, "crystal": 6}
# What each thing turns into when you use it up (it grows back later).
USED_UP = {"tree": "stump", "rock": "rubble", "ore": "rubble", "crystal": "rubble",
           "bush": "bush_empty", "mushroom": "spot"}
WALKABLE_GROUND = {"grass", "dirt", "ice"}
CHUNK = 4      # the map remembers where you've explored in 4x4-tile chunks


class World:
    def __init__(self, seed):
        self.seed = seed
        self.size = settings.WORLD_SIZE
        self.center = (self.size // 2, self.size // 2)
        self.unlocked_ring = 0          # rings bigger than this are hidden in mist
        self.ground = []
        self.biome = []
        self.ring = []
        self.objects = {}
        self.explored = set()
        self.cages = {}                 # scout name -> (column, row) of their cage
        self._generate()

    # ------------------------------------------------------------ making the map
    def _generate(self):
        rng = random.Random(self.seed)
        n = self.size
        cx, cy = self.center

        # Wobbly ring edges, so the biomes aren't perfect circles.
        waves = [(rng.uniform(1.2, 2.6), rng.randint(2, 6), rng.uniform(0, math.tau)) for _ in range(3)]
        swamp_side = rng.uniform(0, math.tau)
        self.ground = [["grass"] * n for _ in range(n)]
        self.biome = [["meadow"] * n for _ in range(n)]
        self.ring = [[0] * n for _ in range(n)]
        for y in range(n):
            for x in range(n):
                angle = math.atan2(y - cy, x - cx)
                d = math.hypot(x - cx, y - cy)
                d += sum(size * math.sin(k * angle + phase) for size, k, phase in waves)
                ring = 0
                while d >= RING_EDGES[ring]:
                    ring += 1
                self.ring[y][x] = ring
                if ring == 2:
                    side = math.sin(angle - swamp_side) + 0.3 * math.sin(3 * angle + swamp_side)
                    name = "swamp" if side > 0 else "highlands"
                else:
                    name = [b for b in BIOMES if BIOMES[b]["ring"] == ring][0]
                self.biome[y][x] = name

        # Lakes: "random walk" a blob of water around.
        for _ in range(rng.randint(6, 9)):
            x, y = rng.randrange(6, n - 6), rng.randrange(6, n - 6)
            if math.hypot(x - cx, y - cy) < 12:
                continue
            for _ in range(rng.randint(30, 90)):
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        tx, ty = x + dx, y + dy
                        if 2 < tx < n - 3 and 2 < ty < n - 3:
                            self.ground[ty][tx] = BIOMES[self.biome[ty][tx]]["water"]
                x = min(n - 4, max(3, x + rng.choice((-1, 0, 1))))
                y = min(n - 4, max(3, y + rng.choice((-1, 0, 1))))

        # A dirt clearing around the camp.
        for y in range(cy - 7, cy + 8):
            for x in range(cx - 7, cx + 8):
                d = math.hypot(x - cx, y - cy)
                if d < 4.5 or (d < 6 and rng.random() < 0.5):
                    self.ground[y][x] = "dirt"

        # Sprinkle trees and things: each tile rolls the dice using its biome's chances.
        for y in range(1, n - 1):
            for x in range(1, n - 1):
                if self.ground[y][x] not in ("grass",) or math.hypot(x - cx, y - cy) < 6:
                    continue
                biome = BIOMES[self.biome[y][x]]
                edge = x < 3 or y < 3 or x > n - 4 or y > n - 4
                roll = rng.random()
                if edge or roll < biome["tree_chance"]:
                    self.objects[(x, y)] = self.new_tree(rng.choice(biome["trees"]))
                    continue
                roll -= biome["tree_chance"]
                for kind, chance in biome["things"].items():
                    if roll < chance:
                        if kind == "bog":
                            self.ground[y][x] = "bog"
                        else:
                            self.objects[(x, y)] = self.new_thing(kind)
                        break
                    roll -= chance

        self.objects[(cx, cy)] = {"kind": "campfire"}
        self.objects[(cx + 2, cy - 1)] = {"kind": "workbench"}

        # Hide each lost scout's cage somewhere in the middle of their ring,
        # in a little clearing.
        for name, scout in SCOUTS.items():
            ring = scout["ring"]
            spots = [(x, y) for y in range(4, n - 4) for x in range(4, n - 4)
                     if self.ring[y][x] == ring and self.ground[y][x] == "grass"
                     and RING_EDGES[ring - 1] + 4 < math.hypot(x - cx, y - cy) < min(RING_EDGES[ring] - 3, 60)]
            x, y = rng.choice(spots)
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    self.objects.pop((x + dx, y + dy), None)
                    if self.ground[y + dy][x + dx] != "grass":
                        self.ground[y + dy][x + dx] = "grass"
            self.objects[(x, y)] = {"kind": "cage", "scout": name, "hp": 12}
            self.cages[name] = (x, y)

    @staticmethod
    def new_tree(look):
        return {"kind": "tree", "look": look, "hp": TREE_HP[look]}

    @staticmethod
    def new_thing(kind):
        obj = {"kind": kind}
        if kind in START_HP:
            obj["hp"] = START_HP[kind]
        return obj

    # ------------------------------------------------------------ questions about tiles
    def in_bounds(self, tx, ty):
        return 0 <= tx < self.size and 0 <= ty < self.size

    def is_misty(self, tx, ty):
        return self.ring[ty][tx] > self.unlocked_ring

    def is_blocked(self, tx, ty):
        if not self.in_bounds(tx, ty):
            return True
        if self.ground[ty][tx] not in WALKABLE_GROUND or self.is_misty(tx, ty):
            return True
        obj = self.objects.get((tx, ty))
        return obj is not None and obj["kind"] in BLOCKING

    def blocked_at_pixel(self, px, py):
        return self.is_blocked(int(px // TILE), int(py // TILE))

    def biome_at_pixel(self, px, py):
        tx = min(self.size - 1, max(0, int(px // TILE)))
        ty = min(self.size - 1, max(0, int(py // TILE)))
        return self.biome[ty][tx]

    def tile_center(self, tx, ty):
        return (tx * TILE + TILE / 2, ty * TILE + TILE / 2)

    @property
    def fire_pos(self):
        return self.tile_center(*self.center)

    def explore_around(self, tx, ty, radius=9):
        for cy in range((ty - radius) // CHUNK, (ty + radius) // CHUNK + 1):
            for cx in range((tx - radius) // CHUNK, (tx + radius) // CHUNK + 1):
                self.explored.add((cx, cy))

    def is_explored(self, tx, ty):
        return (tx // CHUNK, ty // CHUNK) in self.explored

    # ------------------------------------------------------------ things change over time
    def use_up(self, pos):
        """A tree was chopped, a rock smashed, a bush picked..."""
        obj = self.objects[pos]
        kind = obj["kind"]
        if kind not in USED_UP:     # scrap is gone for good -- go explore for more!
            del self.objects[pos]
            return
        wait = settings.REGROW_SECONDS * {"rock": 2, "ore": 2.5, "crystal": 3}.get(kind, 1)
        if kind in ("bush", "mushroom"):
            wait /= 2
        used = {"kind": USED_UP[kind], "was": kind, "regrow": wait}
        if "look" in obj:
            used["look"] = obj["look"]
        self.objects[pos] = used

    def update(self, dt, player_tile):
        for pos, obj in list(self.objects.items()):
            if "regrow" in obj:
                obj["regrow"] -= dt
                # Don't grow a tree on top of the player!
                if obj["regrow"] <= 0 and pos != player_tile:
                    if obj["was"] == "tree":
                        self.objects[pos] = self.new_tree(obj["look"])
                    else:
                        self.objects[pos] = self.new_thing(obj["was"])

    def random_open_tile(self, rng, near, min_dist, max_dist):
        """Find a walkable tile some distance from `near` (in tiles)."""
        for _ in range(200):
            angle = rng.uniform(0, math.tau)
            dist = rng.uniform(min_dist, max_dist)
            tx = int(near[0] + math.cos(angle) * dist)
            ty = int(near[1] + math.sin(angle) * dist)
            if self.in_bounds(tx, ty) and not self.is_blocked(tx, ty):
                return tx, ty
        return None

    # ------------------------------------------------------------ saving
    def to_dict(self):
        # JSON can't use (x, y) tuples as keys, so we save lists instead.
        return {"objects": [[x, y, obj] for (x, y), obj in self.objects.items()],
                "explored": [list(c) for c in self.explored]}

    def load_dict(self, data):
        self.objects = {(x, y): obj for x, y, obj in data["objects"]}
        self.explored = {tuple(c) for c in data.get("explored", [])}
