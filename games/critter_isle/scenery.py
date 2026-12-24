"""
scenery.py -- the pretty details: soft edges, waves, swaying grass, butterflies,
sunsets, weather, and the show when an attack lands. Nothing here changes the game.
"""
import math

import pygame

from lands import LANDS
from settings import SCREEN_HEIGHT, SCREEN_WIDTH, TILE

SIDES = ((0, -1), (1, 0), (0, 1), (-1, 0))         # up, right, down, left
FLOWERS = ((250, 240, 120), (250, 150, 180), (245, 245, 255), (170, 160, 250))


def _strip(colour, side, depth, wavy=True):
    """A soft, wavy edge of one colour along one side of a tile."""
    s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    s.fill((*colour[:3], 0))
    for along in range(-4, TILE + 5, 4):
        # the wave fits the tile exactly, so the next tile goes on where this one stops
        r = depth + (2 * math.sin(along / TILE * math.tau * 2 + side) if wavy else 0)
        pygame.draw.circle(s, colour, [(along, 0), (TILE, along), (along, TILE), (0, along)][side], r)
    return pygame.transform.box_blur(s, 1)


class Scenery:
    def __init__(self):
        self.edges = {(land, side): _strip(info["ground"], side, 5) for land, info in LANDS.items() for side in range(4)}
        self.sand = [_strip((226, 204, 150), side, 7) for side in range(4)]
        self.foam = [[_strip((232, 248, 255, 150), side, d) for d in (9, 10, 11, 10)] for side in range(4)]
        self.bank = pygame.Surface((TILE, 14), pygame.SRCALPHA)           # the shore is higher than the water
        for y in range(14):
            self.bank.fill((168, 132, 92, 255) if y < 6 else (30, 60, 110, 90 - (y - 6) * 11), (0, y, TILE, 1))
        self.falling = {"rain": 0.0, "snow": 0.0, "embers": 0.0}       # 0 = nothing, 1 = a lot
        self.tint = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)

    def ground_detail(self, screen, world, tx, ty, x, y, time):
        """Soft borders between lands, a shore around water, and little plants."""
        ground = world.ground[ty][tx]
        land = world.land[ty][tx]
        around = []
        for side, (dx, dy) in enumerate(SIDES):
            if world.in_bounds(tx + dx, ty + dy):
                around.append((side, world.ground[ty + dy][tx + dx], world.land[ty + dy][tx + dx]))
        if ground in ("water", "lava"):
            shore = [side for side, other, _ in around if other in ("land", "path")]
            if ground == "water":
                for side in shore:
                    screen.blit(self.foam[side][int(time * 3 + tx + ty) % 4], (x, y))
                for side in shore:
                    screen.blit(self.sand[side], (x, y))
            if 0 in shore:
                screen.blit(self.bank, (x, y))
        elif ground == "path":
            for side, other, near in around:
                if other == "land":
                    screen.blit(self.edges[near, side], (x, y))
        elif ground == "land":
            for side, other, near in around:
                if other == "land" and near != land and near in LANDS and land < near:     # only one side fades
                    screen.blit(self.edges[near, side], (x, y))
        spot = (tx * 73856093 ^ ty * 19349663) % 97
        if ground == "land" and land in ("meadow", "forest") and spot < 26 and (tx, ty) not in world.objects:
            px, py = x + 6 + spot % 19, y + 12 + spot * 3 % 17
            sway = math.sin(time * 2 + tx * 0.6 + ty * 0.3) * 2
            if spot < 8:                                                # a flower
                pygame.draw.line(screen, (60, 130, 60), (px, py), (px + sway, py - 7), 2)
                for i in range(5):
                    a = i * math.tau / 5
                    pygame.draw.circle(screen, FLOWERS[spot % 4], (px + sway + math.cos(a) * 2.6, py - 8 + math.sin(a) * 2.2), 2)
                pygame.draw.circle(screen, (255, 190, 60), (px + sway, py - 8), 1.6)
            else:                                                       # a tuft of grass
                for lean in (-4, 0, 4):
                    pygame.draw.polygon(screen, (84, 156, 70) if lean else (126, 194, 92),
                                        [(px + lean / 2 - 1.5, py), (px + lean / 2 + 1.5, py), (px + lean + sway, py - 9)])

    def weather(self, screen, game, cam_x, cam_y, dt):
        """Rain, snow and embers. They start and stop softly."""
        now, t = game.weather(), game.time
        for kind in self.falling:
            goal = 1.0 if kind == now else 0.0
            self.falling[kind] += (goal - self.falling[kind]) * min(1, dt * (0.9 if game.world.kind == "island" else 99))
        rain, snow, embers = self.falling.values()
        if rain > 0.02:
            self.tint.fill((40, 60, 110, int(42 * rain)))
            screen.blit(self.tint, (0, 0))
            for i in range(int(150 * rain)):
                x = (i * 173 - t * 130 - cam_x) % (SCREEN_WIDTH + 40) - 20
                y = (i * 97 + t * (620 + i % 5 * 60) - cam_y) % (SCREEN_HEIGHT + 40) - 20
                pygame.draw.line(screen, (190, 214, 240), (x, y), (x - 3, y + 13))
            for i in range(int(40 * rain)):                         # splashes on the ground
                beat = t * 2.6 + i * 0.37
                part, turn = beat % 1, int(beat)
                x = (i * 211 + turn * 389 - cam_x) % SCREEN_WIDTH
                y = (i * 157 + turn * 263 - cam_y) % SCREEN_HEIGHT
                r = 2 + 6 * part
                pygame.draw.ellipse(screen, (200, 224, 244), (x - r, y - r / 2, r * 2, r), 1)
        for i in range(int(110 * snow)):
            x = (i * 151 + math.sin(t * 0.9 + i) * 26 - t * 22 - cam_x) % SCREEN_WIDTH
            y = (i * 89 + t * (38 + i % 4 * 16) - cam_y) % SCREEN_HEIGHT
            pygame.draw.circle(screen, (170, 188, 214), (x + 1, y + 1), 1.5 + i % 3)
            pygame.draw.circle(screen, (255, 255, 255), (x, y), 1.5 + i % 3)
        for i in range(int(45 * embers)):
            x = (i * 167 + math.sin(t * 1.4 + i) * 30 - cam_x) % SCREEN_WIDTH
            y = (i * 113 - t * (30 + i % 4 * 14) - cam_y) % SCREEN_HEIGHT
            pygame.draw.circle(screen, ((255, 120, 40), (255, 190, 80), (120, 100, 104))[i % 3], (x, y), 1.4 + i % 2)

    def air(self, screen, game, cam_x, cam_y):
        """Butterflies by day, fireflies by night, and a warm sky at dawn and dusk."""
        if game.world.kind != "island":
            return
        t = game.time
        for i in range(10 if self.falling["rain"] < 0.3 else 0):          # they hide from the rain
            # ponytail: they live on a repeating screen-sized grid, not in the world
            x = (i * 197 + math.sin(t * 0.7 + i) * 60 + t * (8 + i % 3 * 5) - cam_x) % SCREEN_WIDTH
            y = (i * 131 + math.cos(t * 1.1 + i * 2) * 34 - cam_y) % SCREEN_HEIGHT
            if game.night:
                if math.sin(t * 3 + i * 1.7) > 0:
                    pygame.draw.circle(screen, (250, 255, 150), (int(x), int(y)), 2)
            else:
                flap = 2 + int(abs(math.sin(t * 12 + i)) * 3)
                for side in (-flap, 1):
                    pygame.draw.ellipse(screen, FLOWERS[i % 4], (x + side, y, flap, 4))
        length = 120 if game.night else 240
        if not game.night and game.phase > length - 45:
            self.tint.fill((255, 130, 60, int(55 * (game.phase - length + 45) / 45)))
        elif not game.night and game.phase < 30:
            self.tint.fill((255, 190, 140, int(45 * (1 - game.phase / 30))))
        else:
            return
        screen.blit(self.tint, (0, 0))


def element(screen, kind, x, y, t):
    """The little show when a hit lands. Every element has its own. t goes from 0 to 1."""
    y -= 14
    out, left = 1 - (1 - t) ** 2, 1 - t                             # fast at first, then slow
    circle = pygame.draw.circle
    if kind == "fire":                                              # flames that rise
        for i in range(7):
            px, py = x + math.sin(i * 2.4) * 18 * out, y + 8 - (14 + i * 5) * out
            circle(screen, (240, 96, 40), (px, py), 8 * left + 1)
            circle(screen, (255, 204, 88), (px, py + 2), 5 * left)
    elif kind == "water":                                           # a splash
        pygame.draw.ellipse(screen, (170, 220, 250), (x - 26 * out, y + 8 - 9 * out, 52 * out + 1, 18 * out + 1), 2)
        for i in range(8):
            px, py = x + (i - 3.5) * 8 * out, y + 8 - math.sin(math.pi * min(1, t * 1.1)) * (30 - abs(i - 3.5) * 5)
            circle(screen, (84, 160, 232), (px, py), 4.5 * left + 1)
            circle(screen, (226, 244, 255), (px - 1, py - 1), 1.6)
    elif kind == "leaf":                                            # leaves in a whirl
        for i in range(8):
            a = i * math.tau / 8 + t * 5
            px, py = x + math.cos(a) * 28 * out, y + math.sin(a) * 18 * out
            dx, dy = math.cos(a * 2) * 7 * left, math.sin(a * 2) * 7 * left
            pygame.draw.polygon(screen, ((96, 180, 74), (150, 214, 100))[i % 2],
                                [(px - dx, py - dy), (px + dy * 0.5, py - dx * 0.5), (px + dx, py + dy), (px - dy * 0.5, py + dx * 0.5)])
    elif kind == "rock":                                            # chunks and dust
        for i in range(5):
            circle(screen, (206, 190, 168), (x + (i - 2) * 13 * out, y + 12), 8 * left)
        for i in range(7):
            px, py = x + (i - 3) * 9 * out, y + 8 - math.sin(math.pi * t) * (16 + i * 7 % 22)
            pygame.draw.rect(screen, (92, 86, 96), (px - 4, py - 4, 8, 8), border_radius=2)
            pygame.draw.rect(screen, (170, 164, 168), (px - 4, py - 4, 6, 6), border_radius=2)
    elif kind == "spark":                                           # lightning, new every moment
        for i in range(5):
            a, points = i * math.tau / 5 + int(t * 8), [(x, y)]
            for step in range(1, 5):
                bend = a + (0.5 if (step + i + int(t * 12)) % 2 else -0.5)
                points.append((x + math.cos(bend) * step * 9, y + math.sin(bend) * step * 7))
            if left > 0.25:
                pygame.draw.lines(screen, (250, 196, 40), False, points, 5)
                pygame.draw.lines(screen, (255, 252, 214), False, points, 2)
    elif kind == "ice":                                             # crystals shoot up from the ground
        for i in range(5):
            px, h = x + (i - 2) * 10, (30 - abs(i - 2) * 7) * math.sin(math.pi * min(1, t * 1.4 + 0.1))
            if h > 1:
                pygame.draw.polygon(screen, (120, 200, 240), [(px - 5, y + 14), (px + (i - 2) * 3, y + 14 - h), (px + 5, y + 14)])
                pygame.draw.polygon(screen, (226, 246, 255), [(px - 5, y + 14), (px + (i - 2) * 3, y + 14 - h), (px, y + 14)])
    elif kind == "shadow":                                          # three claws
        for i in range(3):
            length = 34 * min(1, t * 3)
            sx, sy = x - 22 + i * 13, y - 18
            tip = (sx + length * 0.7, sy + length)
            wide = 5 * left
            pygame.draw.polygon(screen, (66, 40, 110), [(sx, sy), (sx + length * 0.35 + wide, sy + length * 0.5 - wide), tip, (sx + length * 0.35 - wide, sy + length * 0.5 + wide)])
            pygame.draw.line(screen, (206, 160, 250), (sx, sy), tip, 1)
    elif kind == "star":                                            # twinkles
        for i in range(7):
            a, r = i * math.tau / 7 + t, 9 * abs(math.sin(t * 6 + i)) * left + 1
            px, py = x + math.cos(a) * 30 * out, y + math.sin(a) * 22 * out
            pygame.draw.polygon(screen, ((255, 214, 92), (255, 170, 214))[i % 2],
                                [(px, py - r * 1.6), (px + r * 0.4, py - r * 0.4), (px + r * 1.6, py), (px + r * 0.4, py + r * 0.4),
                                 (px, py + r * 1.6), (px - r * 0.4, py + r * 0.4), (px - r * 1.6, py), (px - r * 0.4, py - r * 0.4)])
    else:                                                           # bonk!
        points = [(x + math.cos(i * math.pi / 8) * (24 if i % 2 else 11) * (0.5 + out / 2) * (left * 0.7 + 0.3),
                   y + math.sin(i * math.pi / 8) * (20 if i % 2 else 9) * (0.5 + out / 2) * (left * 0.7 + 0.3)) for i in range(16)]
        pygame.draw.polygon(screen, (255, 244, 214), points)
        pygame.draw.polygon(screen, (240, 170, 80), points, 2)
