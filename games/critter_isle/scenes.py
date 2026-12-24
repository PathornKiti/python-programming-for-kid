"""
scenes.py -- all the places you can walk INTO: shops, houses and dungeons.
==========================================================================

A scene is just a small World with its own _generate(). Scenes have names:

    "island"        the big open world
    "shop", "clinic", "elder", "arena"      buildings in the village
    "cabin 70 81"   the inside of the cabin you built at tile (70, 81)
    "cave forest 2" floor 2 of the forest dungeon

make_scene(name, seed) builds any of them. Like the island, a scene always
looks the same for the same seed, so only your changes get saved.
"""
import random

from lands import DUNGEONS
from world import World


class Room(World):
    """The inside of a building: four walls, a door mat, and maybe a counter."""
    kind = "room"

    def pick_size(self):
        return 23 if self.name == "arena" else 17

    def _generate(self):
        n = self.size
        inside = "arena" if self.name == "arena" else "indoors"
        self.ground = [["void"] * n for _ in range(n)]
        self.land = [[inside] * n for _ in range(n)]
        self.editable = self.name.startswith("cabin")       # only your OWN house!
        left, right = 3, n - 4
        top, bottom = (5, n - 6)
        for y in range(top - 1, bottom + 2):
            for x in range(left - 1, right + 2):
                self.ground[y][x] = "land"
                if x in (left - 1, right + 1) or y in (top - 1, bottom + 1):
                    self.objects[(x, y)] = {"kind": "house_wall"}
        middle = n // 2
        self.objects[(middle, bottom)] = {"kind": "door_mat"}
        self.start = (middle, bottom - 1)
        if self.editable:
            return
        self.objects[(middle, top)] = {"kind": "person", "who": self.name}
        for x in (middle - 1, middle, middle + 1):
            self.objects[(x, top + 1)] = {"kind": "counter", "who": self.name}
        self.objects[(left, top)] = self.objects[(right, top)] = {"kind": "star_lamp"}
        if self.name != "arena":
            for x in (left + 1, left + 2, right - 2, right - 1):
                self.objects[(x, top)] = {"kind": "shelf"}


class Dungeon(World):
    """Random rooms joined by tunnels, full of critters and treasure."""
    kind = "dungeon"
    dark = 0.8

    def pick_size(self):
        return 48

    def _generate(self):
        _, land, floor = self.name.split()[:3]              # (a 4th word means: explored before)
        self.cave, self.floor = land, int(floor)
        info = DUNGEONS[land]
        self.species = info["critters"]
        self.levels = [level + self.floor - 1 for level in info["levels"]]
        rng = random.Random("{} {}".format(self.seed, self.name))
        n = self.size
        self.ground = [["land"] * n for _ in range(n)]
        self.land = [["cave"] * n for _ in range(n)]
        self.objects = {(x, y): {"kind": "cave_wall"} for x in range(n) for y in range(n)}

        rooms = []
        for _ in range(200):
            w, h = rng.randint(5, 9), rng.randint(5, 8)
            x, y = rng.randint(2, n - w - 2), rng.randint(2, n - h - 2)
            if all(x + w < rx or rx + rw < x or y + h < ry or ry + rh < y for rx, ry, rw, rh in rooms):
                rooms.append((x, y, w, h))
            if len(rooms) == 9:
                break
        for x, y, w, h in rooms:
            self._dig(x, y, w, h)
        centers = [(x + w // 2, y + h // 2) for x, y, w, h in rooms]
        for (ax, ay), (bx, by) in zip(centers, centers[1:]):        # tunnels, 2 tiles wide
            self._dig(min(ax, bx), ay, abs(ax - bx) + 2, 2)
            self._dig(bx, min(ay, by), 2, abs(ay - by) + 2)

        sx, sy = centers[0]
        self.objects[(sx, sy - 1)] = {"kind": "stairs_up"}
        self.start = (sx, sy + 1)
        self.end = centers[-1]
        last = self.floor == info["floors"]
        self.objects[self.end] = {"kind": "totem", "land": land} if last else {"kind": "stairs_down"}
        self.back_spot = (self.end[0], self.end[1] + 1)

        for x, y, w, h in rooms[1:]:
            self.objects[(x, y)] = {"kind": "glow_crystal"}
            if rng.random() < 0.6:
                item, low, high = rng.choice(info["loot"])
                loot = {item: rng.randint(low, high), "coin": rng.randint(5, 12) + 2 * info["levels"][0]}
                self.objects[(x + w - 1, y)] = {"kind": "chest", "loot": loot}
        edges = [pos for pos, obj in self.objects.items() if obj["kind"] == "cave_wall"
                 and any((pos[0] + dx, pos[1] + dy) not in self.objects and 1 < pos[0] < n - 2 and 1 < pos[1] < n - 2
                         for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        for pos in rng.sample(sorted(edges), 22):
            self.objects[pos] = {"kind": rng.choice(info["ores"])}

    def _dig(self, x, y, w, h):
        for ty in range(y, y + h):
            for tx in range(x, x + w):
                if 1 <= tx < self.size - 1 and 1 <= ty < self.size - 1:
                    self.objects.pop((tx, ty), None)


def make_scene(name, seed):
    if name == "island":
        return World(seed)
    return (Dungeon if name.startswith("cave ") else Room)(seed, name)
