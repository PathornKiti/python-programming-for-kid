"""
lighting.py -- paints the night darkness, with holes cut out for lights.

You don't need to edit this file. The idea: cover the screen with a
see-through dark-blue sheet, then "punch holes" in it wherever there's
a fire, torch or lantern.
"""
import pygame

NIGHT_COLOUR = (8, 10, 34)


class Lighting:
    def __init__(self, size):
        self.size = size
        self.dark = pygame.Surface(size, pygame.SRCALPHA)
        self._holes = {}
        self._glows = {}

    def _hole(self, radius, colour):
        """A circle that's clear in the middle and fades to dark at the edge."""
        radius = max(8, int(radius) // 4 * 4)
        key = (radius, colour)
        if key not in self._holes:
            surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            surf.fill((*colour, 255))
            steps = 32
            for i in range(steps):
                frac = 1 - i / steps                      # 1 at the edge -> 0 in the middle
                alpha = int(255 * frac * frac)
                pygame.draw.circle(surf, (*colour, alpha), (radius, radius), int(radius * frac))
            self._holes[key] = surf
        return self._holes[key]

    def _glow(self, radius):
        radius = max(8, int(radius) // 4 * 4)
        if radius not in self._glows:
            surf = pygame.Surface((radius * 2, radius * 2))
            steps = 16
            for i in range(steps):
                frac = 1 - i / steps
                warm = int(36 * (1 - frac))
                pygame.draw.circle(surf, (warm, warm // 2, 0), (radius, radius), int(radius * frac))
            self._glows[radius] = surf
        return self._glows[radius]

    def draw(self, screen, darkness, lights, colour=None):
        """darkness: 0 (noon) to 1 (midnight).  lights: list of (x, y, radius)
        in SCREEN pixels.  colour: the night's colour (red for a Howling Moon)."""
        if darkness <= 0.01:
            return
        colour = colour or NIGHT_COLOUR
        alpha = int(225 * darkness)
        self.dark.fill((*colour, alpha))
        for x, y, radius in lights:
            hole = self._hole(radius, colour)
            self.dark.blit(hole, (x - hole.get_width() // 2, y - hole.get_height() // 2),
                           special_flags=pygame.BLEND_RGBA_MIN)
        screen.blit(self.dark, (0, 0))
        for x, y, radius in lights:
            glow = self._glow(radius)
            screen.blit(glow, (x - glow.get_width() // 2, y - glow.get_height() // 2),
                        special_flags=pygame.BLEND_RGB_ADD)
