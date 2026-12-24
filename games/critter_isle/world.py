"""
world.py -- builds the island and remembers what stands on every tile.
======================================================================

The island is made with random numbers from a SEED: the same seed always
makes the same island. So a save file only needs the seed, plus the tiles
YOU changed (chopped, mined or built).
"""
import math
import random

import settings
from items import THINGS
from lands import AROUND, LANDS
from settings import TILE

MEADOW_EDGE = 21
CHUNK = 5               # the map remembers where you've been in 5x5 chunks


def distance(ax, ay, bx, by):
    return math.hypot(ax - bx, ay - by)


class World:
    kind = "island"         # or "room" or "dungeon" (see scenes.py)
    dark = 0.0              # dungeons are always dark
    levels = None           # dungeons choose their own critters and levels
    species = None

    def __init__(self, seed, name="island"):
        self.seed = seed
        self.name = name
        self.editable = True        # can you dig and build here?
        self.size = self.pick_size()
        self.center = (self.size // 2, self.size // 2)
        self.ground = []            # "land", "water" or "lava"
        self.land = []
        self.objects = {}           # (column, row) -> {"kind": "oak", ...}
        self.shrines = {}           # land -> (column, row)
        self.caves = {}             # land -> (column, row) of its dungeon
        self.explored = set()
        self.changed = set()        # tiles that are different from the seed
        self.growing = set()        # tiles waiting to regrow or ripen
        self.lights = set()
        self._generate()
        self.lights = {pos for pos, obj in self.objects.items() if "light" in THINGS[obj["kind"]]}

    def pick_size(self):
        return settings.WORLD_SIZE

    # ------------------------------------------------------------ making the island
    def _smooth_noise(self, rng, step):
        """Random hills: random numbers on a coarse grid, blended in between."""
        n = self.size // step + 2
        grid = [[rng.random() for _ in range(n)] for _ in range(n)]

        def height(x, y):
            gx, fx = divmod(x / step, 1)
            gy, fy = divmod(y / step, 1)
            gx, gy = int(gx), int(gy)
            top = grid[gy][gx] * (1 - fx) + grid[gy][gx + 1] * fx
            low = grid[gy + 1][gx] * (1 - fx) + grid[gy + 1][gx + 1] * fx
            return top * (1 - fy) + low * fy
        return height

    def _generate(self):
        rng = random.Random(self.seed)
        n = self.size
        cx, cy = self.center
        shore = n / 2 - 5
        lakes = self._smooth_noise(rng, 9)
        hills = self._smooth_noise(rng, 6)
        wobble = self._smooth_noise(rng, 12)
        turn = rng.uniform(0, math.tau)
        way = rng.choice((-1, 1))
        slice_size = math.tau / len(AROUND)

        for y in range(n):
            ground_row, land_row = [], []
            for x in range(n):
                angle = math.atan2(y - cy, x - cx)
                d = math.hypot(x - cx, y - cy) + (wobble(x, y) - 0.5) * 10
                bent = (way * (angle - turn) + (wobble(y, x) - 0.5) * 0.5) % math.tau
                if d < MEADOW_EDGE:
                    land = "meadow"
                elif d > shore - 8:
                    land = "beach"
                else:
                    land = AROUND[int(bent / slice_size) % len(AROUND)]
                ground = "land"
                if d > shore:
                    ground = "water"
                elif lakes(x, y) > 0.74 and math.hypot(x - cx, y - cy) > 9:
                    ground = {"volcano": "lava", "desert": "land"}.get(land, "water")
                ground_row.append(ground)
                land_row.append(land)
            self.ground.append(ground_row)
            self.land.append(land_row)

        for y in range(1, n - 1):
            for x in range(1, n - 1):
                if self.ground[y][x] != "land" or math.hypot(x - cx, y - cy) < 4:
                    continue
                name = self.land[y][x]
                land = LANDS[name]
                high = hills(x, y)
                roll = rng.random()
                # The mountains (and bits of the volcano) are solid rock: dig in!
                if (name == "mountain" and high > 0.46) or (name == "volcano" and high > 0.68):
                    kind = "stone_block"
                    if roll < 0.07:
                        kind = "coal_block"
                    elif roll < 0.13:
                        kind = "iron_block"
                    elif roll < 0.16 and high > 0.6:
                        kind = "crystal_block"
                    self.objects[(x, y)] = {"kind": kind}
                    continue
                if roll < land["tree_chance"]:
                    self.objects[(x, y)] = {"kind": rng.choice(land["trees"])}
                    continue
                roll -= land["tree_chance"]
                for kind, chance in land["things"].items():
                    if roll < chance:
                        self.objects[(x, y)] = {"kind": kind}
                        break
                    roll -= chance

        # A shrine in the middle of every slice, in a little clearing.
        middle = (MEADOW_EDGE + shore - 8) / 2 + 2
        for i, name in enumerate(AROUND):
            angle = turn + way * (i + 0.5) * slice_size
            sx = int(cx + math.cos(angle) * middle)
            sy = int(cy + math.sin(angle) * middle)
            self._clearing(sx, sy, 4, name)
            self._causeway(cx, cy, sx, sy)
            self.shrines[name] = (sx, sy)
            self.objects[(sx, sy)] = {"kind": "shrine", "land": name}
            # The dungeon entrance is a short walk away from the shrine.
            angle += 0.27 * slice_size
            ex, ey = int(cx + math.cos(angle) * (middle - 4)), int(cy + math.sin(angle) * (middle - 4))
            self._clearing(ex, ey, 3, name)
            self._causeway(sx, sy, ex, ey)
            self.caves[name] = (ex, ey)
            self._put_building(ex, ey, {"kind": "cave", "to": "cave {} 1".format(name)})
        self._clearing(cx, cy - 12, 4, "meadow")
        self.objects[(cx, cy - 12)] = {"kind": "star_gate"}
        self.star_gate = (cx, cy - 12)

        # The village around the place where you start.
        self.doors = {}
        for name, dx, dy in (("shop", -8, -2), ("clinic", 8, -2), ("elder", -8, 7), ("arena", 8, 7)):
            x, y = cx + dx, cy + dy
            self._clearing(x, y, 4, "meadow")
            self._put_building(x, y, {"kind": name + "_door", "to": name})
            self.doors[name] = (x, y)
            for px in range(min(cx, x), max(cx, x) + 1):
                self._path(px, y + 1)
        for py in range(cy - 10, cy + 9):
            self._path(cx, py)

    def _path(self, x, y):
        self.ground[y][x] = "path"
        self.objects.pop((x, y), None)

    def _put_building(self, x, y, door):
        """Buildings are 3 tiles wide and 2 tall, with the door at the bottom."""
        for pos in self.building_tiles(x, y):
            self.objects[pos] = {"kind": "wall_part"}
        self.objects[(x, y)] = door

    @staticmethod
    def building_tiles(x, y):
        return [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0)]

    def _causeway(self, ax, ay, bx, by):
        """Fill in lakes and lava along the way, so you can always walk there."""
        for step in range(101):
            x, y = int(ax + (bx - ax) * step / 100), int(ay + (by - ay) * step / 100)
            for pos in ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)):
                self.ground[pos[1]][pos[0]] = "land"

    def _clearing(self, cx, cy, radius, land):
        for y in range(cy - radius, cy + radius + 1):
            for x in range(cx - radius, cx + radius + 1):
                if math.hypot(x - cx, y - cy) <= radius + 0.3:
                    self.objects.pop((x, y), None)
                    self.ground[y][x] = "land"
                    self.land[y][x] = land

    # ------------------------------------------------------------ questions about tiles
    def in_bounds(self, tx, ty):
        return 0 <= tx < self.size and 0 <= ty < self.size

    def is_blocked(self, tx, ty, swim=False, wild=False):
        """Can't walk here?  swim: water is fine.  wild: gates are closed."""
        if not self.in_bounds(tx, ty):
            return True
        obj = self.objects.get((tx, ty))
        if obj and obj["kind"] == "wood_floor":
            return False                                # a bridge!
        ground = self.ground[ty][tx]
        if ground in ("lava", "void") or (ground == "water" and not swim):
            return True
        if obj is None or "regrow" in obj:
            return False
        return THINGS[obj["kind"]]["solid"] or (wild and obj["kind"] == "gate")

    def blocked_at(self, px, py, swim=False, wild=False):
        return self.is_blocked(int(px // TILE), int(py // TILE), swim, wild)

    def land_at(self, px, py):
        tx = min(self.size - 1, max(0, int(px // TILE)))
        ty = min(self.size - 1, max(0, int(py // TILE)))
        return self.land[ty][tx]

    @staticmethod
    def tile_center(tx, ty):
        return tx * TILE + TILE / 2, ty * TILE + TILE / 2

    def thing_at(self, pos):
        """The thing standing on a tile, or None (waiting-to-regrow counts as None)."""
        obj = self.objects.get(pos)
        return None if obj is None or "regrow" in obj else obj

    def near_thing(self, x, y, kind, tiles=2.5):
        tx, ty = int(x // TILE), int(y // TILE)
        r = int(tiles) + 1
        for oy in range(ty - r, ty + r + 1):
            for ox in range(tx - r, tx + r + 1):
                obj = self.thing_at((ox, oy))
                if obj and obj["kind"] == kind and distance(*self.tile_center(ox, oy), x, y) < tiles * TILE:
                    return True
        return False

    def clear_line(self, ax, ay, bx, by):
        """Can you see from one spot to the other, or is something in the way?"""
        steps = int(distance(ax, ay, bx, by) // 14) + 1
        return not any(self.blocked_at(ax + (bx - ax) * i / steps, ay + (by - ay) * i / steps, swim=True, wild=True)
                       for i in range(1, steps))

    def near_light(self, x, y):
        reach = settings.TORCH_SAFE_TILES * TILE
        return any(distance(*self.tile_center(*pos), x, y) < reach for pos in self.lights
                   if self.objects[pos]["kind"] in ("torch", "star_lamp"))

    def random_open_tile(self, rng, near, min_dist, max_dist):
        for _ in range(60):
            angle, dist = rng.uniform(0, math.tau), rng.uniform(min_dist, max_dist)
            tx, ty = int(near[0] + math.cos(angle) * dist), int(near[1] + math.sin(angle) * dist)
            if self.in_bounds(tx, ty) and not self.is_blocked(tx, ty, wild=True):
                return tx, ty
        return None

    def explore_around(self, tx, ty, radius=9):
        for cy in range((ty - radius) // CHUNK, (ty + radius) // CHUNK + 1):
            for cx in range((tx - radius) // CHUNK, (tx + radius) // CHUNK + 1):
                self.explored.add((cx, cy))

    def is_explored(self, tx, ty):
        return (tx // CHUNK, ty // CHUNK) in self.explored

    # ------------------------------------------------------------ changing the world
    def put(self, pos, obj):
        """Put a thing on a tile (or None to empty it) and remember the change."""
        if obj is None:
            self.objects.pop(pos, None)
        else:
            self.objects[pos] = obj
        self.changed.add(pos)
        self._watch(pos)

    def _watch(self, pos):
        obj = self.objects.get(pos)
        for places, test in ((self.growing, obj and ("regrow" in obj or obj.get("ripe_in", 0) > 0)),
                             (self.lights, obj and "light" in THINGS[obj["kind"]] and "regrow" not in obj)):
            if test:
                places.add(pos)
            else:
                places.discard(pos)

    def break_thing(self, pos):
        kind = self.objects[pos]["kind"]
        if THINGS[kind].get("regrow"):
            self.put(pos, {"kind": kind, "regrow": settings.REGROW_SECONDS})
        else:
            self.put(pos, None)

    def update(self, dt, busy_tiles):
        for pos in list(self.growing):
            obj = self.objects[pos]
            if "regrow" in obj:
                obj["regrow"] -= dt
                if obj["regrow"] <= 0 and pos not in busy_tiles:
                    self.put(pos, {"kind": obj["kind"]})
            else:
                obj["ripe_in"] = max(0, obj["ripe_in"] - dt)
                if obj["ripe_in"] == 0:
                    self.growing.discard(pos)

    # ------------------------------------------------------------ saving
    def to_dict(self):
        return {"changes": [[x, y, self.objects.get((x, y))] for x, y in sorted(self.changed)],
                "explored": sorted(list(c) for c in self.explored)}

    def load_dict(self, data):
        for x, y, obj in data["changes"]:
            if obj is None or obj["kind"] in THINGS:
                self.put((x, y), obj)
        self.explored = {tuple(c) for c in data["explored"]}
