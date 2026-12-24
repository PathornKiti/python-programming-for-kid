"""
scenery.py -- the pretty details: soft edges, waves, swaying grass, butterflies,
sunsets, and the pictures for the farm. Nothing here changes the game.
"""
import math

import pygame

from lands import LANDS
from settings import SCREEN_HEIGHT, SCREEN_WIDTH, TILE

SIDES = ((0, -1), (1, 0), (0, 1), (-1, 0))         # up, right, down, left
FLOWERS = ((250, 240, 120), (250, 150, 180), (245, 245, 255), (170, 160, 250))


def _strip(colour, side, depth, solid=False):
    """A ragged edge of one colour along one side of a tile."""
    s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    for along in range(0, TILE, 2):
        deep = depth if solid else 2 + (along * 7 + side * 3) % depth
        rect = [(along, 0, 2, deep), (TILE - deep, along, deep, 2),
                (along, TILE - deep, 2, deep), (0, along, deep, 2)][side]
        s.fill(colour, rect)
    return s


class Scenery:
    def __init__(self):
        self.edges = {(land, side): _strip(info["ground"], side, 8)
                      for land, info in LANDS.items() for side in range(4)}
        self.sand = [_strip((214, 192, 138), side, 6, solid=True) for side in range(4)]
        self.foam = [[_strip((225, 244, 252, 170), side, d, solid=True) for d in (2, 4)] for side in range(4)]
        self.shadow = pygame.Surface((34, 14), pygame.SRCALPHA)
        pygame.draw.ellipse(self.shadow, (0, 0, 0, 60), self.shadow.get_rect())
        self.tint = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)

    def ground_detail(self, screen, world, tx, ty, x, y, time):
        """Soft borders between lands, a shore around water, and little plants."""
        ground = world.ground[ty][tx]
        land = world.land[ty][tx]
        for side, (dx, dy) in enumerate(SIDES):
            if not world.in_bounds(tx + dx, ty + dy):
                continue
            other = world.ground[ty + dy][tx + dx]
            if ground == "water" and other in ("land", "path"):
                screen.blit(self.sand[side], (x, y))
                screen.blit(self.foam[side][int(time * 2 + tx + ty) % 2], (x, y))
            elif ground == "land" and other == "land":
                near = world.land[ty + dy][tx + dx]
                if near != land and near in LANDS and land < near:     # only one side fades
                    screen.blit(self.edges[near, side], (x, y))
        spot = (tx * 73856093 ^ ty * 19349663) % 97
        if ground == "water":
            if spot < 9 and math.sin(time * 3 + spot) > 0.6:
                screen.fill((235, 250, 255), (x + spot * 3 % 24 + 3, y + spot * 5 % 24 + 3, 6, 2))
        elif ground == "land" and land in ("meadow", "forest") and spot < 26 and (tx, ty) not in world.objects:
            px, py = x + 6 + spot % 19, y + 12 + spot * 3 % 17
            sway = int(math.sin(time * 2 + tx * 0.6 + ty * 0.3) * 2)
            if spot < 8:                                                # a flower
                pygame.draw.line(screen, (60, 130, 60), (px, py), (px + sway, py - 6))
                pygame.draw.circle(screen, FLOWERS[spot % 4], (px + sway, py - 7), 3)
                screen.fill((255, 190, 60), (px + sway - 1, py - 8, 2, 2))
            else:                                                       # a tuft of grass
                for lean in (-4, 0, 4):
                    pygame.draw.line(screen, (80, 150, 66), (px + lean // 2, py), (px + lean + sway, py - 7), 2)

    def air(self, screen, game, cam_x, cam_y):
        """Butterflies by day, fireflies by night, and a warm sky at dawn and dusk."""
        if game.world.kind != "island":
            return
        t = game.time
        for i in range(10):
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


def farm_things():
    """Soil (dry and wet) and three growing steps for every crop."""
    def soil(base, line):
        s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        pygame.draw.rect(s, base, (1, 1, 30, 30), border_radius=5)
        for y in (7, 15, 23):
            pygame.draw.line(s, line, (4, y), (27, y), 2)
        return s

    def crop(name, step):
        s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        for cx in (16,) if step == 2 else (10, 22):
            height = (5, 10, 13)[step]
            for lean in (-5, 0, 5):
                pygame.draw.line(s, (72, 160, 62), (cx, 26), (cx + lean, 26 - height), 3)
            if step == 2:                                               # ripe!
                if name == "turnip":
                    pygame.draw.circle(s, (240, 236, 248), (16, 23), 7)
                    pygame.draw.circle(s, (170, 100, 180), (16, 20), 5)
                elif name == "carrot":
                    pygame.draw.polygon(s, (240, 140, 50), [(10, 18), (22, 18), (16, 31)])
                else:
                    pygame.draw.ellipse(s, (230, 120, 30), (5, 14, 22, 17))
                    pygame.draw.ellipse(s, (250, 160, 50), (11, 14, 10, 17))
                    pygame.draw.line(s, (90, 110, 50), (16, 15), (18, 10), 3)
        return s

    pictures = {"soil": soil((146, 104, 70), (112, 76, 52)), "wet_soil": soil((96, 68, 52), (70, 48, 40))}
    for name in ("turnip", "carrot", "pumpkin"):
        for step in range(3):
            pictures[name, step] = crop(name, step)
    return pictures


def farm_icons(pictures):
    icons = {}
    for name in ("turnip", "carrot", "pumpkin"):
        icons[name] = pygame.transform.scale(pictures[name, 2], (24, 24))
        bag = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.rect(bag, (214, 180, 120), (4, 3, 16, 19), border_radius=4)
        bag.blit(pygame.transform.scale(pictures[name, 2], (16, 16)), (4, 6))
        icons[name + "_seed"] = bag
    hoe = pygame.Surface((24, 24), pygame.SRCALPHA)
    pygame.draw.line(hoe, (150, 100, 60), (5, 21), (17, 6), 3)
    pygame.draw.line(hoe, (180, 186, 196), (13, 3), (21, 10), 5)
    can = pygame.Surface((24, 24), pygame.SRCALPHA)
    pygame.draw.rect(can, (90, 150, 210), (7, 9, 12, 12), border_radius=3)
    pygame.draw.arc(can, (60, 110, 170), (8, 3, 11, 12), 0, math.pi, 2)
    pygame.draw.line(can, (90, 150, 210), (8, 16), (2, 8), 3)
    icons["hoe"], icons["watering_can"] = hoe, can
    return icons
