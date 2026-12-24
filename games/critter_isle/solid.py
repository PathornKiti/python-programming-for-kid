"""
solid.py -- a tiny 3D machine. It turns balls, tubes, boxes... into pictures.

You don't need to edit this file. The shapes themselves are in models.py.

Every point has three numbers:   x = right    y = towards you    z = up
A model is just a LIST of shapes. render() turns the model around, squashes
3D into 2D, and paints the far shapes first, so near shapes cover them.
The light comes from the top left.
"""
import functools
import math
from collections import namedtuple

import pygame

LEAN, LIFT = 0.6, 0.85          # how much y and z we see: the camera looks down at an angle
LIGHT = (-0.42, 0.38, 0.82)
OUTLINE = (44, 34, 58)
STEPS = 8                       # how many shades from dark to light

Picture = namedtuple("Picture", "img x y")      # x, y: where the model's (0, 0, 0) is in the image


# ---------------------------------------------------------------- the shapes
def ball(colour, at, size, near=0):
    """size: one number, or three numbers (x, y, z) for an egg. near: paint it a bit later."""
    return "ball", colour, at, size if isinstance(size, tuple) else (size,) * 3, near


def tube(colour, a, b, ra, rb=None, near=0):
    """A round stick from a to b. ra and rb: how thick the two ends are."""
    return "tube", colour, a, b, ra, ra if rb is None else rb, near


def drum(colour, at, r, top_r, h, near=0):
    """A standing cylinder, or a cone when top_r is 0."""
    return "drum", colour, at, r, top_r, h, near


def box(colour, at, size, top=None, near=0):
    """at: the middle of the bottom.  size: (width, depth, height)."""
    return "box", colour, at, size, top, near


def flat(colour, *points, near=0):
    """A flat piece with 3 or more corners."""
    return "flat", colour, points, near


def glow(colour, at, r, near=0):
    """A ball that shines by itself."""
    return "glow", colour, at, r, near


def eye(at, r, closed=False):
    return "eye", (34, 26, 44), at, r, closed


# ---------------------------------------------------------------- colours
def mix(a, b, part):
    return tuple(int(p + (q - p) * part) for p, q in zip(a, b))


def shade(colour, light):
    """light: 1 = as it is, less = in the shadow, more = in the sun."""
    if light < 1:
        return mix(colour, (38, 28, 74), min(1, (1 - light) * 0.85))
    return mix(colour, (255, 250, 222), min(1, (light - 1) * 0.9))


@functools.lru_cache(maxsize=None)
def ramp(colour):
    return [shade(colour, 0.52 + 0.88 * i / (STEPS - 1)) for i in range(STEPS)]


# ---------------------------------------------------------------- the machine
def render(parts, yaw=0.0, scale=1.0, sort=True, lean=LEAN, outline=0.8, sharp=2):
    """Paint a model. yaw: which way it looks (0 = at you, pi/2 = right).
    sort=False: paint the shapes in the order of the list."""
    k = scale * sharp
    cos, sin = math.cos(yaw), math.sin(yaw)

    def spin(p):
        return p[0] * cos + p[1] * sin, p[1] * cos - p[0] * sin, p[2]

    def see(p):
        x, y, z = spin(p)
        return x * k, (y * lean - z * LIFT) * k

    def depth(p):
        x, y, z = spin(p)
        return y * LIFT + z * lean

    # 1. Work out where everything goes, and how big the picture must be.
    jobs, low_x, low_y, high_x, high_y = [], 0, 0, 0, 0
    for part in parts:
        kind = part[0]
        if kind == "ball":
            rx, ry, rz = part[3]
            spots = [(see(part[2]), k * math.hypot(rx * cos, ry * sin),
                      k * math.hypot(math.hypot(rx * sin, ry * cos) * lean, rz * LIFT))]
            far = depth(part[2]) + part[4]
        elif kind == "tube":
            spots = [(see(part[2]), k * part[4], k * part[4]), (see(part[3]), k * part[5], k * part[5])]
            far = (depth(part[2]) + depth(part[3])) / 2 + part[6]
        elif kind == "drum":
            x, y, z = part[2]
            spots = [(see((x, y, z)), k * part[3], k * part[3] * lean),
                     (see((x, y, z + part[5])), k * part[4], k * part[4] * lean)]
            far = depth((x, y, z + part[5] / 2)) + part[6]
        elif kind == "box":
            (x, y, z), (w, d, h) = part[2], part[3]
            around = [(x - w / 2, y + d / 2), (x + w / 2, y + d / 2), (x + w / 2, y - d / 2), (x - w / 2, y - d / 2)]
            spots = [(see((cx, cy, cz)), 0, 0) for cz in (z, z + h) for cx, cy in around]
            far = depth((x, y, z + h / 2)) + part[5]
        elif kind == "flat":
            spots = [(see(p), 0, 0) for p in part[2]]
            far = sum(depth(p) for p in part[2]) / len(part[2]) + part[3]
        else:                                                   # glow and eye
            spots = [(see(part[2]), k * part[3], k * part[3])]
            far = depth(part[2]) + (part[4] if kind == "glow" else 2.5)
        for (x, y), rx, ry in spots:
            low_x, high_x = min(low_x, x - rx), max(high_x, x + rx)
            low_y, high_y = min(low_y, y - ry), max(high_y, y + ry)
        jobs.append((far, part, spots))
    if sort:
        jobs.sort(key=lambda job: job[0])

    edge = 3 * sharp
    ox, oy = math.ceil(-low_x) + edge, math.ceil(-low_y) + edge
    ox, oy = ox + -ox % sharp, oy + -oy % sharp
    w, h = int(ox + high_x) + edge, int(oy + high_y) + edge
    w, h = w + -w % sharp, h + -h % sharp
    pic = pygame.Surface((w, h), pygame.SRCALPHA)
    pic.fill((*OUTLINE, 0))

    # 2. Paint, far to near.
    for _, part, spots in jobs:
        spots = [(x + ox, y + oy, rx, ry) for (x, y), rx, ry in spots]
        kind, colour = part[0], part[1]
        if kind == "ball":
            _ball(pic, ramp(colour), *spots[0])
        elif kind == "glow":
            x, y, r, _ = spots[0]
            for i in range(4):
                pygame.draw.circle(pic, mix(colour, (255, 255, 245), i / 3), (x, y), max(1, r * (1 - i * 0.24)))
        elif kind == "tube":
            _tube(pic, ramp(colour), *spots)
        elif kind == "drum":
            _drum(pic, ramp(colour), shade(colour, 1.18), *spots)
        elif kind == "eye":
            x, y, r, _ = spots[0]
            if part[4]:                                         # closed: a little line
                pygame.draw.line(pic, colour, (x - r, y), (x + r, y), max(1, int(r * 0.7)))
            else:
                pygame.draw.ellipse(pic, colour, (x - r * 0.85, y - r * 1.15, r * 1.7, r * 2.3))
                pygame.draw.circle(pic, (255, 255, 255), (x - r * 0.25, y - r * 0.45), max(1, r * 0.42))
        elif kind == "flat":
            pygame.draw.polygon(pic, shade(colour, _sun([spin(p) for p in part[2]], lean)), [s[:2] for s in spots])
        else:
            _box(pic, part, [s[:2] for s in spots], cos, sin)

    # 3. A soft dark line around everything, then shrink it: that makes smooth edges.
    if outline:
        shape = pygame.mask.from_surface(pic, 100).to_surface(setcolor=(*OUTLINE, 215), unsetcolor=(*OUTLINE, 0))
        o = max(1, round(outline * sharp))
        whole = pygame.Surface((w, h), pygame.SRCALPHA)
        whole.fill((*OUTLINE, 0))
        for dx, dy in ((o, 0), (-o, 0), (0, o), (0, -o)):
            whole.blit(shape, (dx, dy))
        whole.blit(pic, (0, 0))
        pic = whole
    if sharp > 1:
        pic = pygame.transform.smoothscale(pic, (w // sharp, h // sharp))
    if pygame.display.get_surface():
        pic = pic.convert_alpha()
    return Picture(pic, ox // sharp, oy // sharp)


def _ball(pic, colours, x, y, rx, ry):
    for i, colour in enumerate(colours):
        part = 1 - i / len(colours)                             # smaller and smaller, towards the light
        off = (1 - part) * 0.42
        w, h = max(1, rx * part), max(1, ry * part)
        pygame.draw.ellipse(pic, colour, (x - rx * off - w, y - ry * off - h, w * 2 + 1, h * 2 + 1))


def _tube(pic, colours, a, b):
    (ax, ay, ra, _), (bx, by, rb, _) = a, b
    length = math.hypot(bx - ax, by - ay)
    if length < 1:
        return _ball(pic, colours, bx, by, max(ra, rb), max(ra, rb))
    nx, ny = (by - ay) / length, (ax - bx) / length             # sideways...
    if nx * -0.6 + ny * -0.8 < 0:
        nx, ny = -nx, -ny                                       # ...on the sunny side
    for i, colour in enumerate(colours[1:]):
        part = 1 - i / (len(colours) - 1)
        off = (1 - part) * 0.5
        ends = [(ax + nx * ra * off, ay + ny * ra * off, ra * part), (bx + nx * rb * off, by + ny * rb * off, rb * part)]
        (px, py, pr), (qx, qy, qr) = ends
        pygame.draw.polygon(pic, colour, [(px + nx * pr, py + ny * pr), (qx + nx * qr, qy + ny * qr),
                                          (qx - nx * qr, qy - ny * qr), (px - nx * pr, py - ny * pr)])
        for x, y, r in ends:
            if r >= 1:
                pygame.draw.circle(pic, colour, (x, y), r)


def _drum(pic, colours, cap, bottom, top):
    (ax, ay, arx, ary), (bx, by, brx, bry) = bottom, top
    for i, colour in enumerate(colours):
        part = 1 - i / len(colours)
        off = (1 - part) * 0.5
        x, y = ax - arx * off, bx - brx * off
        pygame.draw.ellipse(pic, colour, (x - arx * part, ay - ary, arx * part * 2, ary * 2))
        pygame.draw.polygon(pic, colour, [(x - arx * part, ay), (x + arx * part, ay), (y + brx * part, by), (y - brx * part, by)])
    if brx > 1:
        pygame.draw.ellipse(pic, cap, (bx - brx, by - bry, brx * 2, bry * 2))


def _sun(points, lean):
    """How much light falls on a flat piece?"""
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = points[:3]
    ux, uy, uz, vx, vy, vz = bx - ax, by - ay, bz - az, cx - ax, cy - ay, cz - az
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    size = math.sqrt(nx * nx + ny * ny + nz * nz) or 1
    if ny * LIFT + nz * lean < 0:
        size = -size                                            # always the side we can see
    return 0.62 + 0.55 * max(0, (nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]) / size)


def _box(pic, part, corners, cos, sin):
    colour, top = part[1], part[4] or part[1]
    low, high = corners[:4], corners[4:]
    for i, (nx, ny) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
        x, y = nx * cos + ny * sin, ny * cos - nx * sin
        if y <= 0.01:
            continue                                            # this side looks away from us
        a, b, c, d = low[i], low[(i + 1) % 4], high[(i + 1) % 4], high[i]
        light = 0.84 - 0.24 * x
        for step in range(4):                                   # a little darker near the ground
            s = step / 4
            p, q = mix_point(a, d, s), mix_point(b, c, s)
            pygame.draw.polygon(pic, shade(colour, light - 0.14 + 0.07 * step), [p, q, c, d])
    pygame.draw.polygon(pic, shade(top, 1.1), high)
    for i in range(4):                                          # shiny edges
        pygame.draw.line(pic, shade(top, 1.35), high[i], high[(i + 1) % 4])


def mix_point(a, b, part):
    return a[0] + (b[0] - a[0]) * part, a[1] + (b[1] - a[1]) * part
