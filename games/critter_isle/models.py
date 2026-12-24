"""
models.py -- every 3D model in Critter Isle, built from simple shapes.
======================================================================

🧒 KID ZONE: you are ALLOWED to change anything in this file!

A model is a LIST of shapes, like building with clay:

    ball(colour, (x, y, z), size)               a ball, or an egg: size (4, 4, 7)
    tube(colour, start, end, thick, thick2)     a round stick. thick2 = 0 makes a spike
    drum(colour, (x, y, z), r, top_r, height)   a cylinder. top_r = 0 makes a cone
    box(colour, (x, y, z), (wide, deep, tall))  a box
    flat(colour, point, point, point...)        a flat piece, like a leaf or a roof
    glow(colour, (x, y, z), size)               a shining ball

x goes right, y comes TOWARDS you, and z goes up. The ground is z = 0.
Colours are (red, green, blue), from 0 to 255.
Try it: give the oak pink leaves, or make the trainer's head twice as big!
"""
import math
import random

from solid import ball, box, drum, eye, flat, glow, tube

WOOD, WOOD_DARK, WOOD_LIGHT = (162, 110, 66), (118, 78, 50), (204, 156, 100)
STONE, STONE_DARK = (160, 156, 160), (116, 112, 122)
GOLD, WHITE, DARK = (255, 208, 84), (250, 248, 244), (52, 42, 62)
LEAF, LEAF_DARK = (104, 180, 78), (66, 136, 74)
RED, BLUE, IRON = (226, 78, 76), (84, 146, 216), (196, 204, 218)
PICK_COLOURS = [WOOD_LIGHT, WOOD_LIGHT, STONE, IRON, (120, 220, 246)]      # hands, wood, stone, iron, crystal


def moved(shapes, change):
    """Copy every shape, and send all of its points through change((x, y, z))."""
    copies = []
    for s in shapes:
        if s[0] == "flat":
            copies.append((*s[:2], tuple(change(p) for p in s[2]), *s[3:]))
        else:
            last = 4 if s[0] == "tube" else 3               # a tube has two points, the others have one
            copies.append((*s[:2], *(change(p) for p in s[2:last]), *s[last:]))
    return copies


def mirrored(shapes):
    """Every shape on the right also appears on the left."""
    return [s for pair in zip(shapes, moved(shapes, lambda p: (-p[0], p[1], p[2]))) for s in pair]


def windy(shapes, push):
    """Bend a plant sideways: the top moves most, the bottom stays in the ground."""
    return moved(shapes, lambda p: (p[0] + push * (p[2] / 40) ** 1.5, p[1], p[2]))


# ================================================================ 🧍 people
TRAINER = {"cap": (52, 168, 156), "shirt": (84, 146, 216), "trousers": (76, 72, 106), "boots": (112, 74, 56),
           "skin": (248, 204, 164), "hair": (112, 72, 50)}
PEOPLE = {
    "shop": dict(TRAINER, cap=(70, 130, 200), shirt=(240, 200, 90)),
    "clinic": dict(TRAINER, cap=(226, 190, 90), shirt=(90, 150, 90)),
    "elder": dict(TRAINER, cap=(190, 190, 196), shirt=(110, 140, 84), hair=(236, 236, 240)),
    "arena": dict(TRAINER, cap=(150, 100, 190), shirt=(70, 66, 86)),
}


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def swing_angle(t):
    """Where the tool points while you swing (90 = straight up, 0 = straight ahead).
    t goes from 0 to 1. The tool lands exactly in the middle, when t = 0.5."""
    if t < 0.36:
        return 62 + 78 * ease(t / 0.36)             # lift it up, behind your head...
    if t < 0.5:
        return 140 - 168 * ((t - 0.36) / 0.14) ** 2     # ...slam it down, faster and faster...
    if t < 0.66:
        return -28 + 6 * math.sin((t - 0.5) / 0.16 * math.pi)      # ...a little bounce...
    return -28 + 90 * ease((t - 0.66) / 0.34)       # ...and ready for the next one


def tool_parts(kind, colour, grip, angle, side=0.0):
    """A tool in somebody's hand. angle: where it points."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))

    def at(along, across, x=0.0):                   # along the handle, and across it
        return grip[0] + side * along + x, grip[1] + c * along + s * across, grip[2] + s * along - c * across
    if kind == "can":
        x, y, z = grip
        tip = -7 if angle < 0 else 0
        return [drum(colour, (x, y + 1, z - 8), 4.2, 3.6, 7, near=3), tube(colour, (x, y + 4, z - 5), (x, y + 11, z - 1 + tip), 1.2, 0.9, near=4),
                ball(colour, (x, y + 11, z - 1 + tip), 1.9, near=4)]
    handle = [tube(WOOD, at(-5, 0), at(15, 0), 1.35, near=2)]
    if kind == "pick":
        return handle + [tube(colour, at(15, 0), at(13.5, 5), 2.1, 1.7, near=3), tube(colour, at(13.5, 5), at(10, 9), 1.7, 0.5, near=3),
                         tube(colour, at(15, 0), at(13.5, -5), 2.1, 1.7, near=3), tube(colour, at(13.5, -5), at(10, -9), 1.7, 0.5, near=3),
                         ball(WOOD_DARK, at(15, 0), 1.9, near=3.5)]
    if kind == "axe":
        return handle + [flat(colour, at(16, 1), at(18, 8), at(8, 8), at(11, 1), near=3), tube(WHITE, at(18, 8), at(8, 8), 0.8, near=3.2),
                         ball(STONE_DARK, at(13.5, 0), 2.1, near=3)]
    return handle + [tube(colour, at(15, 0), at(14, 7), 1.6, near=3), box(colour, at(14, 8), (6, 1.5, 2.5), near=3)]    # a hoe


def trainer(look=TRAINER, step=None, action=None, t=0.0, tool=None, colour=WOOD_LIGHT, on_back=None):
    """step: 0 to 1, one whole walk (two steps).   action: "swing", "throw", "water",
    "reach" or "eat".   t: 0 to 1, how far into the action."""
    stride = math.sin(step * math.tau) if step is not None else 0.0
    bob = abs(math.cos(step * math.tau)) * 1.3 if step is not None else 0.0
    lean, twist = 0.0, 0.0                          # how far the body moves forward, and how low it goes
    right, left = (-8, 1 - 4 * stride, 11 + bob), (8, 1 + 4 * stride, 11 + bob)
    held = []
    if action == "swing":
        angle = swing_angle(t)
        power = (140 - angle) / 168                 # 0 = up high, 1 = it lands
        lean, bob = 5 * power - 2, 1.5 - 4 * power
        a = math.radians(angle * 0.85 + 4)
        side = -4.5 * (1 - power)                   # swing from the right shoulder to the middle
        grip = (side, lean + 1 + 10 * math.cos(a), 17 + bob + 9 * math.sin(a))
        if tool:
            held = tool_parts(tool, colour, grip, angle, side=-0.16 * (1 - power))
            right = grip
            c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
            left = (grip[0] + 1, grip[1] - 4 * c, grip[2] - 4 * s)
        else:                                       # no tool yet: a karate chop!
            right, left = (grip[0], grip[1] + 2, grip[2]), (6, lean - 2, 13)
    elif action == "throw":
        a = math.radians(150 - 170 * ease(t * 1.6))
        lean = 3 * ease(t * 2) - 1
        right, left = (-6, lean + 10 * math.cos(a), 18 + 10 * math.sin(a)), (8, lean + 4, 14)
    elif action == "water":
        lean, bob = 1.5, -1
        right, left = (-5, 9, 15), (3, 8, 14)
        held = tool_parts("can", colour, (-3, 9, 16 + math.sin(t * 12)), -10)
    elif action == "reach":
        lean, bob = 5 * math.sin(t * math.pi), -4 * math.sin(t * math.pi)
        right, left = (-5, lean + 8, 13 - 8 * math.sin(t * math.pi)), (5, lean + 8, 13 - 8 * math.sin(t * math.pi))
    elif action == "eat":
        right, left = (-3, 9, 20 + math.sin(t * 25)), (3, 9, 20 + math.sin(t * 25))

    skin, shirt = look["skin"], look["shirt"]
    parts = list(held)
    feet = (4 if action == "swing" else 0)      # one foot in front, to stand firmly
    for x, y in ((-3.6, 5 * stride - feet * 0.6), (3.6, -5 * stride + feet)):
        up = max(0, y * 0.35) if step is not None else 0
        parts += [tube(look["trousers"], (x, lean * 0.3, 10 + bob), (x, y, 3 + up), 3, 2.6),
                  ball(look["boots"], (x, y + 1.2, 2.2 + up), (3.1, 4, 2.4), near=0.5)]
    chest = lean * 0.7
    parts += [tube(shirt, (0, lean * 0.3, 11 + bob), (0, chest, 16.5 + bob), 6.4, 5.4),
              tube(look["trousers"], (0, lean * 0.3 + 0.2, 10 + bob), (0, lean * 0.3 + 0.2, 10.5 + bob), 6.2, near=-1)]
    for x, hand in ((-6, right), (6, left)):
        shoulder = (x, chest, 17.5 + bob)
        elbow = tuple((p + q) / 2 + d for p, q, d in zip(shoulder, hand, (x * 0.22, -1, -1)))
        parts += [tube(shirt, shoulder, elbow, 2.7, 2.4, near=1), tube(skin, elbow, hand, 2.0, 1.8, near=1), ball(skin, hand, 2.5, near=2.5)]
    parts.append(ball((196, 128, 76), (0, chest - 6, 15 + bob), (5, 3.4, 5.4)))            # the backpack
    if on_back:
        grip = (4, chest - 9.5, 12 + bob)
        parts += [tube(WOOD, grip, (-5, chest - 9.5, 24 + bob), 1.2), tube(on_back, (-9, chest - 9.5, 20 + bob), (-5, chest - 9.5, 24 + bob), 0.6, 1.8),
                  tube(on_back, (-5, chest - 9.5, 24 + bob), (0, chest - 9.5, 26 + bob), 1.8, 0.6)]

    hx, hy, hz = 0, chest + lean * 0.35, 27.5 + bob         # the head
    cap = look["cap"]
    parts += [ball(skin, (hx, hy, hz), (8.8, 8.3, 8.2)), ball(look["hair"], (hx, hy - 1.8, hz + 0.6), (9.3, 8, 8.4), near=-1),
              ball(cap, (hx, hy - 2.4, hz + 5.4), (9.2, 8, 5), near=1.5), ball(tuple(int(n * 0.8) for n in cap), (hx, hy + 5, hz + 4.8), (6.4, 4.4, 1.3), near=2),
              ball(WHITE, (hx, hy + 3.6, hz + 7.6), (2.2, 1.4, 1.8), near=4)]
    parts += mirrored([eye((hx + 3.4, hy + 7.8, hz - 1.4), 1.8), ball((246, 160, 140), (hx + 5.8, hy + 6, hz - 4), (1.7, 1, 1.1), near=1.5),
                       ball(skin, (hx + 8.6, hy - 0.5, hz - 1), 2), ball(look["hair"], (hx + 7.8, hy + 2, hz + 1), (1.8, 2.6, 3))])
    parts.append(tube((176, 92, 84), (hx - 1.2, hy + 8, hz - 4.8), (hx + 1.2, hy + 8, hz - 4.8), 0.55, near=2))
    return parts


# ================================================================ 🐾 critters
# Every critter has a body, something on its head, something on its sides, a
# pattern and a tail (from its type). families.py and art.py choose which.
BODIES = {      # body size, body height, head size, head (forward, up)
    "round":  ((8.4, 7.6, 7.2), 8, (10, 9, 8.8), (2, 20)),
    "tall":   ((7.2, 6.8, 9.6), 11, (8.8, 8.2, 7.8), (1.5, 26)),
    "wide":   ((11.5, 10, 7.2), 8, (10.2, 8.4, 7.4), (5, 15)),
    "drop":   ((10, 9, 8.4), 9, (8.2, 7.6, 7.4), (2, 21)),
    "square": ((8.4, 6.8, 6.4), 8, (9.4, 8, 7.8), (1.5, 21)),
    "ghost":  ((8, 7, 7.4), 12, (10.2, 9, 9.2), (1, 21)),
}


def star_shape(colour, at, r, near=0):
    x, y, z = at
    points = [(x + math.sin(i * math.pi / 5) * r * (1 if i % 2 == 0 else 0.45), y, z + math.cos(i * math.pi / 5) * r * (1 if i % 2 == 0 else 0.45))
              for i in range(10)]
    return flat(colour, *points, near=near)


def spike(colour, at, r, h, tilt=0.0, near=0):
    """A shiny crystal with flat sides."""
    x, y, z = at
    top = (x + tilt * h, y, z + h)
    ring = [(x + r * math.sin(a) + tilt * h * 0.62, y + r * math.cos(a), z + h * 0.62) for a in (-2.6, -1.57, -0.5, 0.5, 1.57, 2.6)]
    foot = [(x + r * 0.7 * math.sin(a), y + r * 0.7 * math.cos(a), z) for a in (-2.6, -1.57, -0.5, 0.5, 1.57, 2.6)]
    sides = []
    for i in range(5):
        sides += [flat(colour, foot[i], foot[i + 1], ring[i + 1], ring[i], near=near), flat(colour, ring[i], ring[i + 1], top, near=near)]
    return sides


def tops(name, c, x, y, z, r):
    """Ears, horns and hats. (x, y, z) is the top of the head, r how wide it is."""
    main, dark, light, special, detail = c
    if name == "cat":
        return mirrored([tube(main, (r * 0.62, y, z - 3), (r * 0.86, y, z + 6), 3.6, 0.6), tube(special, (r * 0.62, y + 1.6, z - 2), (r * 0.83, y + 1.2, z + 3.6), 2, 0.4, near=1)])
    if name == "bunny":
        return mirrored([tube(main, (r * 0.4, y - 1, z - 2), (r * 0.62, y - 2, z + 13), 2.4, 3), tube(special, (r * 0.42, y + 0.8, z + 1), (r * 0.6, y, z + 12), 1.2, 1.7, near=1)])
    if name == "bear":
        return mirrored([ball(main, (r * 0.72, y, z - 0.5), 3.8), ball(special, (r * 0.72, y + 2.2, z - 0.5), 2.2, near=1)])
    if name == "horns":
        return mirrored([tube(special, (r * 0.55, y, z - 2), (r * 0.95, y, z + 3), 2.4, 1.8), tube(special, (r * 0.95, y, z + 3), (r * 0.85, y + 1, z + 9), 1.8, 0.3)])
    if name == "antler":
        return mirrored([tube(special, (r * 0.4, y, z - 2), (r * 0.8, y, z + 6), 1.5, 1.2), tube(special, (r * 0.8, y, z + 6), (r * 0.65, y, z + 13), 1.2, 0.5),
                         tube(special, (r * 0.62, y, z + 3), (r * 1.25, y, z + 6), 1.1, 0.5), tube(special, (r * 0.8, y, z + 6), (r * 1.3, y, z + 11), 1.1, 0.4)])
    if name == "leaf":
        return [tube(special, (0, y, z - 2), (0, y, z + 4), 1.2)] + mirrored([
            ball(special, (4.6, y, z + 5.5), (5, 2.6, 2.4)), ball(special, (8.4, y, z + 6.8), (2.6, 1.4, 1.2))])
    if name == "flame":
        return [tube(special, (0, y, z - 2), (0, y - 1, z + 11), 4.6, 0.3), tube(detail, (0, y + 2.4, z - 1), (0, y + 1.6, z + 6), 2.6, 0.3, near=2)] + mirrored([
            tube(special, (3.6, y, z - 2), (5.8, y - 1, z + 6), 3, 0.3)])
    if name == "fin":
        return [flat(special, (0, y + 6, z - 3), (0, y + 1, z + 7), (0, y - 6, z + 10), (0, y - 5, z + 3), (0, y - 9, z - 1), near=1),
                tube(special, (0, y + 5, z - 2), (0, y - 5, z + 9), 1.8, 0.6), tube(special, (0, y - 1, z - 1), (0, y - 8, z + 3), 1.8, 0.6)]
    if name == "crown":
        ring = [(math.sin(a) * r * 0.6, y + math.cos(a) * r * 0.5) for a in (i * math.tau / 6 for i in range(6))]
        return [drum(GOLD, (0, y, z - 2.4), r * 0.62, r * 0.66, 3)] + [tube(GOLD, (px, py, z), (px * 1.15, py, z + 5.5), 1.5, 0.3) for px, py in ring] + [
            ball(RED, (0, y + r * 0.56, z), 1.3, near=3)]
    if name == "antenna":
        return mirrored([tube(special, (r * 0.3, y, z - 1), (r * 0.62, y + 1, z + 8), 0.9), ball(detail, (r * 0.62, y + 1, z + 9), 2.3)])
    if name == "shroom":
        return [ball(special, (0, y, z + 1), (r * 1.3, r * 1.2, 6.6), near=3)] + [
            ball(detail, (px, y + py, z + pz), (2.2, 1.6, 1.8), near=8) for px, py, pz in ((-6, 6.5, 2.6), (3, 9, 2), (7.6, 4, 3), (0, 1, 7), (-9, -1, 2))]
    if name == "tuft":
        return [tube(special, (px * 0.4, y, z - 2), (px, y + 1, z + h), 2.2, 0.4) for px, h in ((-5, 4), (0, 7), (5, 4))]
    if name == "star":
        return [star_shape(GOLD, (0, y + 1, z + 6), 6.4, near=2), star_shape(WHITE, (0, y + 1.3, z + 6), 2.8, near=3)]
    if name == "crystal":
        return spike(special, (0, y, z - 2), 3, 12) + spike(detail, (-5, y, z - 3), 2.4, 9, -0.35) + spike(detail, (5, y, z - 3), 2.4, 9, 0.35)
    if name == "feather":
        return [tube(special, (0, y, z - 2), (3, y - 2, z + 8), 2.6, 0.6), tube(detail, (-1, y, z - 2), (-3, y - 3, z + 6), 2, 0.5)]
    if name == "bow":
        return mirrored([tube(special, (1, y + 2, z + 1.5), (6, y + 2, z + 3), 1, 3.4, near=2)]) + [ball(detail, (0, y + 3, z + 1.5), 2, near=4)]
    if name == "halo":
        ring = [(math.sin(a) * 7, y + math.cos(a) * 5.4, z + 6) for a in (i * math.tau / 14 for i in range(15))]
        return [tube(GOLD, a, b, 1.1) for a, b in zip(ring, ring[1:])]
    if name == "curl":
        ring = [(math.sin(i * 0.75) * (4.4 - i * 0.32), y, z + 5 - math.cos(i * 0.75) * (4.4 - i * 0.32)) for i in range(9)]
        return [tube(special, a, b, 1.7) for a, b in zip([(0, y, z - 2)] + ring, ring)]
    if name == "horn":
        return [tube(special, (0, y + 4, z - 2), (0, y + 8, z + 9), 2.4, 0.3), ball(detail, (0, y + 4.4, z - 0.6), 2.5)]
    return []


TOPS = ("none", "cat", "bunny", "bear", "horns", "antler", "leaf", "flame", "fin", "crown", "antenna", "shroom", "tuft", "star",
        "crystal", "feather", "bow", "halo", "curl", "horn")
SIDES = ("none", "wings", "bat", "fins", "arms", "leaves", "spikes", "legs")
MARKS = ("none", "belly", "stripes", "spots", "mask", "plates")


def sides(name, c, w, z, flap):
    """Wings, fins, arms... on both sides of the body. flap: -1 to 1."""
    main, dark, light, special, detail = c
    up = flap * 4
    if name == "wings":
        return mirrored([tube(special, (w * 0.8, -3, z + 2), (w + 8, -5, z + 7 + up), 2.6, 2.2), tube(detail, (w * 0.8, -3, z), (w + 9, -5, z + 2 + up), 2.2, 1.4),
                         tube(special, (w * 0.8, -3, z - 2), (w + 6, -5, z - 2 + up), 2.2, 1)])
    if name == "bat":
        a, b, d = (w + 13, -5, z + 10 + up), (w + 11, -5, z - 1 + up), (w + 5, -5, z - 4)
        return mirrored([flat(special, (w * 0.7, -4, z + 5), a, (w + 9, -5, z + 3 + up), b, (w + 6, -5, z + up * 0.5), d, (w * 0.7, -4, z - 2)),
                         tube(main, (w * 0.7, -4, z + 5), a, 1.3, 0.6), tube(main, a, b, 0.8, 0.4)])
    if name == "fins":
        return mirrored([tube(special, (w * 0.8, 1, z), (w + 6, 2, z - 3 + up), 2.8, 1), tube(special, (w * 0.8, 1, z - 2), (w + 3, 3, z - 5 + up), 2.2, 0.8)])
    if name == "arms":
        return mirrored([tube(main, (w * 0.8, 1, z + 2), (w + 3.6, 5 + up * 0.6, z - 2), 3, 2.8), ball(detail, (w + 3.8, 6.4 + up * 0.6, z - 2.6), 3.2, near=1)])
    if name == "leaves":
        return mirrored([ball(special, (w + 3, 0, z + 1 + up * 0.5), (5.6, 2.4, 2.6)), ball(special, (w + 1.5, 1, z - 4), (4.4, 2.2, 2))])
    if name == "spikes":
        return [tube(special, (x * 0.7, -4, z + 1 + h), (x * 1.35, -9, z + 5 + h * 1.4), 2.6, 0.3) for x in (-w * 0.8, 0, w * 0.8) for h in (-3, 4)]
    if name == "legs":
        return mirrored([tube(main, (w * 0.8, dy, z - 2), (w + 5, dy * 1.4, z + 1), 1.9, 1.6) for dy in (4, -3)]
                        + [tube(dark, (w + 5, dy * 1.4, z + 1), (w + 7, dy * 1.7, 1.5), 1.6, 0.9) for dy in (4, -3)])
    return []


def tail(kind, c, y, z, wag):
    """The tail shows a critter's type. y is negative: tails are at the back."""
    main, dark, light, special, detail = c
    x = wag * 3
    if kind == "fire":
        return [tube(main, (0, y + 2, z), (x, y - 6, z + 3), 2.2, 1.8), tube(special, (x, y - 6, z + 3), (x, y - 8, z + 13), 3.6, 0.3), tube(detail, (x, y - 5.4, z + 3), (x, y - 6.6, z + 9), 2, 0.3, near=1)]
    if kind == "water":
        return [tube(main, (0, y + 2, z), (x, y - 6, z + 2), 2.8, 1.6)] + [tube(special, (x, y - 6, z + 2), (x + s * 5, y - 10, z + 6), 1.8, 0.8) for s in (-1, 1)]
    if kind == "leaf":
        return [tube(dark, (0, y + 2, z), (x, y - 5, z + 3), 1.3), ball(special, (x, y - 8, z + 5), (3.4, 5, 1.8))]
    if kind == "spark":
        a, b, d = (x + 4, y - 5, z + 3), (x - 1, y - 6, z + 6), (x + 6, y - 9, z + 13)
        return [tube(special, (0, y + 2, z), a, 1.6), tube(special, a, b, 1.6), tube(special, b, d, 1.8, 2.8)]
    if kind == "ice":
        return spike(special, (x * 0.5, y - 2, z - 2), 2.6, 9)
    if kind == "star":
        return [tube(main, (0, y + 2, z), (x, y - 6, z + 5), 1.6, 1), star_shape(GOLD, (x, y - 7, z + 8), 5)]
    if kind == "wild":
        return [ball(light, (x, y - 2, z), 4)]
    return [tube(main, (0, y + 2, z), (x, y - 7, z + 1), 3, 0.6)]


def critter(body, top, side, mark, kind, c, age=0, step=0.0, happy=0.0, closed=False):
    """Build one critter. c: its five colours. age: 0, 1 or 2. step: 0 to 1, one
    whole hop. happy: 0 to 1, how much it jumps forward (when it attacks)."""
    main, dark, light, special, detail = c
    (bw, bd, bh), bz, (hw, hd, hh), (hy, hz) = BODIES[body]
    wave = math.sin(step * math.tau)
    if age == 0:                                                # babies: a big head and a small body
        bw, bd, bh, bz, hz = bw * 0.86, bd * 0.86, bh * 0.8, bz * 0.82, hz * 0.88
    lift = 5 + wave if body == "ghost" else 0
    bz, hz, hy = bz + lift, hz + lift + wave * 0.7 - happy * 2, hy + happy * 5
    parts = []

    # the body
    if body == "square":
        parts += [box(main, (0, 0, bz - bh), (bw * 2, bd * 2, bh * 2)), box(dark, (0, 0, bz - bh - 0.4), (bw * 2 + 1, bd * 2 + 1, 2.4), near=-2)]
    elif body == "ghost":
        parts += [tube(main, (0, 0, bz), (0, -6 + wave * 2, lift - 1), bw, 1.6), tube(main, (5, 1, bz - 3), (7, 0, lift + 1), 3, 0.8), tube(main, (-5, 1, bz - 3), (-7, 0, lift + 1), 3, 0.8)]
    else:
        parts.append(ball(main, (0, 0, bz), (bw, bd, bh)))
    if mark in ("belly", "mask") or body == "drop":
        parts.append(ball(light, (0, bd * 0.32, bz - 0.5), (bw * 0.7, bd * 0.76, bh * 0.8), near=1))
    if mark == "stripes":
        for i in (-1, 0, 1):
            parts.append(tube(special, (-bw * 0.62, -bd * 0.66, bz + bh * 0.3 + i * 3), (bw * 0.62, -bd * 0.66, bz + bh * 0.3 + i * 3), 1.3, near=2))
        parts += mirrored([tube(special, (bw * 0.86, 3, bz + i * 3.4), (bw * 0.9, -2, bz + 1 + i * 3.4), 1.1, 0.7, near=3) for i in (-1, 1)])
    if mark == "spots":
        for a, h in ((0.7, 0.3), (1.6, -0.1), (2.5, 0.4), (3.6, 0.0), (4.6, 0.35), (5.5, -0.15)):
            parts.append(ball(special, (math.sin(a) * bw * 0.86, math.cos(a) * bd * 0.86, bz + bh * h), 2, near=1))
    if mark == "plates":
        for i in range(3):
            parts.append(ball(special, (0, -bd * (0.45 + 0.2 * i), bz + bh * (0.85 - 0.5 * i)), (bw * (0.62 + 0.12 * i), 3.4, 3.2), near=1))

    # feet that take turns
    if body != "ghost" and side != "legs":
        for x in (-1, 1):
            y = 2.5 + wave * x * 3.4
            parts.append(ball(dark, (x * bw * 0.56, y, 2 + max(0, wave * x) * 2), (3.2, 4, 2.3), near=1))
            if body in ("wide", "round") and age:
                parts.append(ball(dark, (x * bw * 0.66, -4 - wave * x * 3, 2), (3, 3.6, 2.2)))
    if side == "none" and body not in ("ghost", "wide"):
        parts += mirrored([ball(main, (bw * 0.92, 3.4, bz + 1), (2.2, 2.8, 2.4), near=0.5)])            # little paws
    parts += sides(side, c, bw, bz + 1, wave)
    if body != "ghost":
        parts += tail(kind, c, -bd, bz, wave)

    # the head
    if body == "square":
        parts += [box(main, (0, hy, hz - hh), (hw * 2, hd * 2, hh * 2 - 1)), box(light, (0, hy + 1, hz - hh), (hw * 1.5, hd * 2 - 1, 5.4), near=1)]
    else:
        parts.append(ball(main, (0, hy, hz), (hw, hd, hh), near=1))
    face = hy + hd * (1.0 if body == "square" else 0.86)
    if mark == "mask":
        parts.append(ball(light, (0, hy + hd * 0.4, hz - 0.6), (hw * 0.84, hd * 0.68, hh * 0.62), near=2.2))
        face += 0.6
    elif body != "square":
        parts.append(ball(light, (0, hy + hd * 0.52, hz - hh * 0.42), (hw * 0.5, hd * 0.52, hh * 0.42), near=2.2))   # the snout
    r = (2.5, 2.1, 1.9)[age]
    parts += mirrored([eye((hw * 0.46, face, hz + 0.6), r, closed), ball(detail if age == 0 else dark, (hw * 0.72, face - 1.6, hz - 2.8), (1.8, 1, 1.1), near=3)])
    if age == 2 and not closed:                                 # serious eyebrows for grown-ups
        parts += mirrored([tube(dark, (hw * 0.24, face + 0.6, hz + 2.6), (hw * 0.7, face - 0.4, hz + 4.4), 0.9, near=4)])
        parts += mirrored([tube(WHITE, (2.4, face + 1, hz - 3.2), (2.6, face + 1.2, hz - 5.4), 1, 0.2, near=4)])
    if side == "wings":
        parts.append(tube((250, 170, 70), (0, face - 1, hz - 2), (0, face + 4.4, hz - 3), 2.3, 0.6, near=4))           # a beak
    else:
        parts += [ball(DARK, (0, face + 1.2, hz - 1.6), (1.3, 0.9, 0.9), near=4)]                                   # a nose
    for name in top.split("+"):
        parts += tops(name, c, 0, hy, hz + hh * 0.94, hw)
    return parts


# ================================================================ 🌳 things in the world
# For these, the shapes are painted in the order of the list (back to front!).
# y = 0 is the front edge of the tile, and y = -32 is its back edge.
def leaves(colour, blobs):
    return [ball(colour, at, r) for *at, r in blobs]


def oak(leaf=(98, 176, 80)):
    dark = tuple(int(n * 0.82) for n in leaf)
    return [tube(WOOD_DARK, (0, -10, 0), (0, -10, 22), 4.4, 3.4), tube(WOOD_DARK, (-3, -9, 2), (-7, -8, 0), 2.4, 1), tube(WOOD_DARK, (3, -9, 2), (7, -8, 0), 2.4, 1)] + leaves(
        dark, [(-11, -14, 28, 9), (11, -14, 28, 9), (0, -18, 30, 11)]) + leaves(
        leaf, [(-8, -9, 34, 10), (9, -9, 33, 9.5), (0, -8, 27, 9.5), (0, -12, 42, 10.5)])


def pine(leaf=(58, 134, 88), snow=False):
    parts = [tube(WOOD_DARK, (0, -10, 0), (0, -10, 14), 3.8, 3.2)]
    for z, r, h in ((9, 14.5, 20), (20, 11.8, 18), (31, 8.8, 18)):
        parts.append(drum(leaf, (0, -10, z), r, 0.5, h))
        if snow:
            parts.append(drum((244, 249, 255), (0, -10, z + h * 0.42), r * 0.6, 0.5, h * 0.62))
    return parts


def rock(colour=STONE, big=1.0):
    return [ball(tuple(int(n * 0.86) for n in colour), (6 * big, -12, 5 * big), (9 * big, 8, 7 * big)), ball(colour, (-3 * big, -9, 7 * big), (11 * big, 9, 10 * big)),
            ball(tuple(int(n * 0.92) for n in colour), (8 * big, -5, 3 * big), (5 * big, 4, 4 * big))]


def blades(colour, spots, h):
    parts = []
    for x, y in spots:
        for tilt in (-5, 0, 5):
            parts.append(tube(colour, (x + tilt * 0.3, y, 0), (x + tilt, y, h - abs(tilt)), 1.7, 0.3))
    return parts


def block(colour, front=None, ore=None, bricks=False, seed=0):
    """A whole tile of rock or wall. Put many together to make mountains and houses."""
    rng = random.Random(seed * 7 + sum(colour))
    front = front or tuple(int(n * 0.84) for n in colour)
    parts = [box(front, (0, -16, 0), (32, 32, 14), top=colour)]
    if bricks:
        for z in (0, 4.7, 9.4):
            for x in ((-10.6, 0, 10.6) if z != 4.7 else (-16, -5.3, 5.3)):
                left, right = max(-15.6, x - 4.9), min(15.6, x + 4.9)
                parts.append(flat(colour, (left, 0.1, z + 0.8), (right, 0.1, z + 0.8), (right, 0.1, z + 4.3), (left, 0.1, z + 4.3)))
    else:
        for _ in range(5):                                      # bumps on top, cracks in front
            x, y, r = rng.uniform(-10, 10), rng.uniform(-26, -6), rng.uniform(3, 6)
            parts.append(flat(tuple(min(255, int(n * rng.uniform(0.95, 1.1))) for n in colour), (x - r, y, 14.1), (x, y + r * 0.7, 14.1), (x + r, y, 14.1), (x + 1, y - r * 0.8, 14.1)))
        for x in (-9, 2, 10):
            z = rng.uniform(2, 9)
            parts.append(flat(tuple(int(n * 1.08) for n in front), (x - 4, 0.1, z), (x + 3, 0.1, z - 1), (x + 4, 0.1, z + 3), (x - 2, 0.1, z + 4)))
    if ore:
        for x, y, z in ((-8, -22, 13), (6, -14, 13), (-5, -7, 13), (10, -26, 13), (-9, -1, 6), (3, -1, 3), (10, -1, 7)):
            parts += spike(ore, (x, y, z), 3.2, 5.5, rng.uniform(-0.3, 0.3))
    return parts


def house(roof, wall, sign=None):
    parts = [box(tuple(int(n * 0.75) for n in STONE), (0, -26, 0), (88, 50, 4)), box(wall, (0, -26, 4), (82, 44, 30))]
    for x in (-40, 40):
        parts.append(box(WOOD, (x, -4, 4), (4, 3, 30)))
    # the roof: a back half (hidden), a front half, and a fat edge
    a, b, c, d = (-48, 4, 31), (48, 4, 31), (36, -26, 62), (-36, -26, 62)
    parts += [flat(roof, (48, 4, 31), (48, -54, 31), c), flat(roof, (-48, 4, 31), (-48, -54, 31), d), flat(roof, a, b, c, d)]
    for i in range(1, 5):                                       # rows of tiles
        s = i / 5
        parts.append(tube(tuple(int(n * 0.86) for n in roof), (-48 + 12 * s, 4 - 30 * s, 31 + 31 * s), (48 - 12 * s, 4 - 30 * s, 31 + 31 * s), 0.8))
    parts += [tube(roof, a, b, 2.2), tube(roof, d, c, 2.6)]
    parts += [box(WOOD_DARK, (0, -2.5, 0), (22, 2, 26)), box((150, 96, 58), (0, -1.6, 0), (17, 2, 23)), ball(GOLD, (5, 0, 11), 1.4), box(STONE, (0, 2, 0), (24, 5, 2))]
    for x in (-27, 27):
        parts += [box(WHITE, (x, -3.4, 11), (17, 2, 15)), box((255, 226, 140), (x, -2.4, 13), (13, 1, 11)), tube(WHITE, (x, -1.5, 13), (x, -1.5, 23), 0.7), tube(WHITE, (x - 6, -1.5, 18), (x + 6, -1.5, 18), 0.7),
                  box(WOOD, (x, -1, 7), (18, 4, 3.5))] + [ball(col, (x + dx, 0, 11), 2.1) for dx, col in ((-6, RED), (-2, LEAF), (2, GOLD), (6, (240, 140, 190)))]
    if sign:
        parts += [ball(WOOD, (0, -7, 47), (13, 2, 13)), ball((250, 240, 216), (0, -5, 47), (10.6, 2, 10.6))]
        if sign == "coin":
            parts += [ball(GOLD, (0, -3, 47), (6.4, 1.4, 6.4)), ball((226, 164, 50), (0, -2, 47), (3, 1, 3.6))]
        elif sign == "star":
            parts.append(star_shape((226, 84, 110), (0, -2, 47), 8))
        else:
            parts += [ball((240, 236, 248), (0, -3, 45), 5), ball((186, 110, 190), (0, -3, 47.5), (4.6, 2, 3)), ball(LEAF, (-2.4, -3, 53), (1.6, 1, 3.4)), ball(LEAF, (2.4, -3, 53), (1.6, 1, 3.4))]
    return parts


def cave():
    dark = (22, 16, 32)
    mouth = [(math.sin(a) * 16, -2, 17 + math.cos(a) * 16) for a in (i * math.tau / 24 - math.pi / 2 for i in range(13))] + [(16, -2, 0), (-16, -2, 0)]
    return [ball((104, 98, 108), (-28, -20, 14), (18, 16, 18)), ball((104, 98, 108), (28, -20, 14), (18, 16, 18)), ball((124, 118, 126), (0, -26, 26), (30, 20, 28)),
            ball((116, 110, 118), (-20, -12, 28), (16, 12, 16)), ball((116, 110, 118), (20, -12, 28), (16, 12, 16)), flat((74, 66, 84), *[(x * 1.16, y, z * 1.08) for x, y, z in mouth]), flat(dark, *mouth),
            ball(STONE, (-21, -3, 6), (8, 6, 9)), ball(STONE, (22, -3, 5), (7, 6, 8)), ball(STONE_DARK, (-15, -1, 3), 4), ball(LEAF_DARK, (-12, -14, 47), (10, 6, 4)), ball(LEAF, (10, -14, 49), (8, 5, 3.4))]


def chest(is_open):
    base = [box(WOOD, (0, -11, 0), (25, 15, 10)), box(GOLD, (-9, -11, 0), (3, 16, 10.4)), box(GOLD, (9, -11, 0), (3, 16, 10.4))]
    if is_open:
        return [box(WOOD_DARK, (0, -20, 9), (25, 3, 13))] + base + [box((40, 28, 40), (0, -11, 9.6), (21, 11, 0.8))]
    return base + [tube(WOOD_LIGHT, (-9, -11, 10), (9, -11, 10), 7), tube(GOLD, (-9, -11, 10), (-8, -11, 10), 7.4), tube(GOLD, (8, -11, 10), (9, -11, 10), 7.4), box(GOLD, (0, -3, 6), (5, 2, 6)), box(DARK, (0, -1.8, 7), (1.6, 1, 3))]


def star_gate():
    violet, parts = (150, 122, 214), [box((106, 96, 142), (0, -14, 0), (76, 26, 5)), box((126, 114, 166), (0, -14, 5), (64, 20, 4))]
    ring = [(math.sin(a) * 27, -14, 42 - math.cos(a) * 32) for a in (i * math.tau / 20 for i in range(21))]
    parts += [ball((70, 58, 120), (0, -15, 42), (24, 1, 29)), ball((96, 82, 160), (0, -14.6, 42), (17, 1, 22)), ball((140, 124, 206), (0, -14.4, 42), (9, 1, 13))]
    parts += [tube(violet, a, b, 5) for a, b in zip(ring, ring[1:])]
    for i in range(5):
        a = math.pi + (i - 2) * 0.62
        parts.append(ball(GOLD, (math.sin(a) * 27, -9, 42 - math.cos(a) * 32), 3.6))
    return parts + [star_shape(GOLD, (0, -7, 77), 9)]


def shelf():
    parts = [box(WOOD_DARK, (0, -9, 0), (31, 12, 34)), box((74, 50, 44), (0, -2.6, 2), (27, 1, 30))]
    rng = random.Random(4)
    for z in (3, 18):
        x = -12.0
        while x < 11:
            w, h = rng.uniform(2.6, 4.4), rng.uniform(8, 12)
            parts.append(box(rng.choice([RED, BLUE, GOLD, LEAF, (170, 120, 210), (236, 150, 90)]), (x + w / 2, -1.6, z), (w, 2, h)))
            x += w + 0.5
        parts.append(box(WOOD, (0, -1.5, z - 1.6), (30, 3, 2)))
    return parts


def stairs(down):
    parts = [box(STONE_DARK, (0, -16, 0), (32, 32, 1))]
    for i in range(4):
        light = (0.95 - i * 0.24) if down else (0.5 + i * 0.16)
        parts.append(box(tuple(int(n * light) for n in STONE), (0, -28 + i * 8 if down else -4 - i * 8, 0 if down else 1), (28, 8, 1.2 if down else 3 + i * 5)))
    return parts if down else parts[:1] + parts[:0:-1]


def gate():
    return [box(WOOD, (-14, -14, 0), (5, 5, 25)), box(WOOD, (14, -14, 0), (5, 5, 25)), box(WOOD_LIGHT, (0, -14, 16), (26, 2.4, 4)), box(WOOD_LIGHT, (0, -14, 6), (26, 2.4, 4))] + [
        box(WOOD_LIGHT, (x, -12.6, 2), (4, 2, 21)) for x in (-8, 0, 8)] + [ball(GOLD, (-14, -14, 26), 2.8), ball(GOLD, (14, -14, 26), 2.8)]


def planter(ripe):
    parts = [box(WOOD, (0, -13, 0), (30, 20, 9)), box((92, 64, 50), (0, -13, 9), (26, 16, 0.6))]
    parts += leaves(LEAF, [(-8, -15, 13, 6), (8, -15, 13, 6), (0, -12, 14, 6.6)])
    return parts + [ball(RED, (x, y, z), 2.2) for x, y, z in ((-10, -10, 13), (-4, -7, 15), (4, -7, 12), (10, -10, 15), (0, -9, 19)) if ripe]


def crop(name, step):
    y = -14
    if step == 0:
        return blades(LEAF, [(-8, y), (8, y)], 7)
    if step == 1:
        return blades(LEAF, [(-8, y), (8, y)], 13) + [ball(LEAF, (-8, y, 5), 3.4), ball(LEAF, (8, y, 5), 3.4)]
    if name == "turnip":
        return [ball((244, 240, 250), (0, y, 6), (9, 8.4, 8)), ball((190, 112, 196), (0, y, 10), (8, 7.4, 5))] + [tube(LEAF, (0, y, 14), (x, y, 27 - abs(x)), 2, 0.6) for x in (-7, -2, 3, 7)]
    if name == "carrot":
        return [tube((244, 142, 54), (0, y + 3, 9), (0, y + 7, 0), 6.4, 1.4)] + [tube(LEAF, (0, y + 3, 12), (x, y, 25 - abs(x)), 2, 0.6) for x in (-8, -3, 3, 8)]
    return [ball((226, 116, 34), (s * 7, y, 7), (6.4, 8, 7.4)) for s in (-1, 1)] + [ball((250, 150, 56), (0, y + 2, 7.4), (6.6, 8, 8)), tube(LEAF_DARK, (0, y, 14), (3, y, 19), 2, 1.4),
                                                                                  ball(LEAF, (7, y, 14), (4.6, 3, 1.6))]


def soil(wet):
    base = (108, 76, 62) if wet else (166, 120, 82)
    return [box(base, (0, -16, 0), (30, 30, 1.5))] + [tube(tuple(int(n * 1.06) for n in base), (-12, y, 1.6), (12, y, 1.6), 2.6) for y in (-26, -18, -10, -4)]


def cactus():
    green = (92, 166, 92)
    return [tube(green, (-4, -10, 13), (-11, -10, 14), 3), tube(green, (-11, -10, 14), (-11, -10, 23), 3.2), tube(green, (4, -10, 9), (12, -10, 10), 3), tube(green, (12, -10, 10), (12, -10, 19), 3.2),
            tube(green, (0, -10, 4), (0, -10, 30), 6)] + [tube((150, 206, 126), (x, -4, 5), (x, -4, 30), 0.6) for x in (-3, 1)] + [ball((250, 130, 170), (0, -9, 37), 3), ball(GOLD, (0, -7, 38), 1.2)]


def palm():
    parts, trunk = [], [(0, -8, 0), (3, -9, 12), (4, -10, 24), (2, -10, 36)]
    parts += [tube((178, 132, 84), a, b, 3.6 - i * 0.4, 3.4 - i * 0.4) for i, (a, b) in enumerate(zip(trunk, trunk[1:]))]
    for i in range(8):
        a = i * math.tau / 8 + 0.2
        x, y = math.sin(a), math.cos(a)
        mid, end = (2 + x * 11, -10 + y * 9, 41), (2 + x * 20, -10 + y * 16, 32)
        parts += [tube((86, 172, 88), (2, -10, 37), mid, 2.4, 3.2), tube((86, 172, 88), mid, end, 3.2, 0.5)]
    return parts + [ball(WOOD, (-1, -5, 35), 2.8), ball(WOOD, (5, -5, 34), 2.8)]


def burnt():
    c = (84, 66, 70)
    return [tube(c, (0, -10, 0), (1, -10, 24), 5, 3.4), tube(c, (0, -10, 16), (-11, -10, 30), 2.8, 1.2), tube(c, (1, -10, 22), (9, -10, 40), 3, 1), tube(c, (-6, -10, 24), (-5, -10, 36), 1.8, 0.6),
            tube(c, (5, -10, 31), (15, -10, 34), 1.8, 0.6), glow((255, 130, 50), (-1, -5, 9), 1.6), glow((255, 130, 50), (2, -6, 16), 1.3)]


def shrine(gem=(186, 150, 255)):
    return [drum(STONE_DARK, (0, -13, 0), 21, 21, 4), drum(STONE, (0, -13, 4), 16, 15, 4), drum((190, 186, 198), (0, -13, 8), 8, 6, 18), drum(STONE, (0, -13, 26), 11, 12, 4)] + spike(gem, (0, -13, 32), 6.5, 20) + [
        ball(gem, (0, -4, 16), (2.4, 1, 4))] + mirrored([drum(STONE, (17, -5, 0), 3.4, 3, 9), glow(gem, (17, -5, 12), 2.6)])


def totem():
    c, d = (150, 138, 150), (112, 102, 118)
    return [box(d, (0, -13, 0), (34, 22, 6)), box(c, (0, -13, 6), (26, 18, 17)), box(d, (0, -13, 23), (30, 20, 4)), box(c, (0, -13, 27), (26, 18, 17)), tube(c, (-10, -13, 44), (-17, -13, 54), 4, 0.6), tube(c, (10, -13, 44), (17, -13, 54), 4, 0.6),
            glow((255, 130, 60), (-6, -3, 37), 3), glow((255, 130, 60), (6, -3, 37), 3), box(DARK, (0, -3.6, 29), (14, 1, 4))] + [tube(WHITE, (x, -2.6, 33), (x, -2.6, 30), 1.3, 0.3) for x in (-5, 0, 5)] + [
        ball((160, 230, 220), (0, -4, 15), (4, 1, 4)), ball((160, 230, 220), (-9, -4, 13), (2, 1, 2)), ball((160, 230, 220), (9, -4, 13), (2, 1, 2))]


def flame(x, y, z, big=1.0):
    return [tube((255, 130, 48), (x, y, z), (x, y, z + 11 * big), 4.4 * big, 0.4), tube((255, 214, 96), (x, y + 1, z), (x, y + 1, z + 6 * big), 2.6 * big, 0.4)]


THINGS_3D = {
    "oak": oak(), "pine": pine(), "snow_pine": pine((92, 150, 142), snow=True), "palm": palm(), "burnt_tree": burnt(), "cactus": cactus(),
    "bush": leaves((84, 160, 78), [(-7, -13, 7, 8), (7, -13, 7, 8), (0, -9, 9, 9)]) + [ball(RED, at, 2) for at in ((-9, -6, 9), (-2, -1, 8), (6, -4, 12), (10, -7, 6), (0, -3, 15))],
    "bush_empty": leaves((84, 160, 78), [(-7, -13, 5, 6), (7, -13, 5, 6), (0, -9, 6, 7)]),
    "tall_grass": blades(LEAF_DARK, [(-8, -18), (4, -19), (11, -16)], 17) + blades((122, 194, 88), [(-11, -9), (0, -8), (9, -7)], 16),
    "rock": rock(), "rubble": rock(STONE_DARK, 0.45), "stump": [drum(WOOD_DARK, (0, -10, 0), 6.5, 5.5, 6), drum(WOOD_LIGHT, (0, -10, 6), 4.4, 4.4, 0.3)],
    "workbench": [box(WOOD_DARK, (x, y, 0), (4, 4, 13)) for x, y in ((-12, -22), (12, -22), (-12, -5), (12, -5))] + [box(WOOD_LIGHT, (0, -13, 13), (31, 23, 4)), box(WOOD, (-8, -17, 17), (9, 6, 3)), tube(WOOD, (2, -8, 18), (11, -14, 18), 1.2),
                 ball(IRON, (11, -14, 18.6), (2.4, 4, 2.2)), flat(IRON, (-11, -9, 17.3), (0, -6, 17.3), (0, -9, 17.3), (-11, -11, 17.3))],
    "furnace": [box(STONE_DARK, (0, -13, 0), (30, 24, 24)), box(STONE, (0, -13, 24), (24, 19, 5)), drum(STONE_DARK, (0, -16, 29), 6, 5, 7), ball(DARK, (0, -1.4, 10), (9, 1.4, 9))] + flame(0, 0, 4, 1.0),
    "nest": [tube((206, 160, 96), (math.sin(a) * 12, -14 + math.cos(a) * 10, 3), (math.sin(a + 0.5) * 12, -14 + math.cos(a + 0.5) * 10, 3), 3.2) for a in (2.6, 3.1, 3.6, 4.1, 2.1, 4.6, 1.6)] + [ball(WHITE, (0, -14, 2), (9.6, 8, 3)), ball((250, 170, 180), (0, -13, 5), (3, 2.6, 2))] + [
        tube((206, 160, 96), (math.sin(a) * 12, -14 + math.cos(a) * 10, 3), (math.sin(a + 0.5) * 12, -14 + math.cos(a + 0.5) * 10, 3), 3.2) for a in (5.1, 1.1, 5.6, 0.6, 6.1, 0.1)],
    "bed": [box(WOOD, (0, -30, 0), (30, 3, 19)), box(WOOD_DARK, (0, -16, 0), (28, 28, 6)), box(WHITE, (0, -16, 6), (26, 26, 4)), ball(WHITE, (0, -25, 12), (9, 4, 3.4)), box((88, 138, 220), (0, -11, 7), (28, 18, 4.4)), box((236, 226, 190), (0, -21, 7.4), (28, 3, 4.4)), box(WOOD, (0, -1.4, 0), (30, 3, 10))],
    "planter": planter(True), "planter_empty": planter(False),
    "torch": [drum(STONE_DARK, (0, -12, 0), 4.6, 3.6, 3), tube(WOOD, (0, -12, 2), (0, -12, 16), 2), drum(IRON, (0, -12, 15), 2.6, 4, 4)] + flame(0, -12, 21),
    "star_lamp": [drum(STONE_DARK, (0, -13, 0), 8, 6, 4), drum(IRON, (0, -13, 4), 2.4, 2.4, 16), glow((255, 226, 130), (0, -13, 27), 8), star_shape(GOLD, (0, -6, 27), 10), star_shape(WHITE, (0, -5, 27), 5)],
    "gate": gate(), "shrine": shrine(), "star_gate": star_gate(),
    "shop_door": house((78, 142, 214), (244, 224, 188), "coin"), "clinic_door": house((232, 168, 70), (246, 232, 200), "turnip"), "elder_door": house((112, 172, 92), (222, 188, 142)),
    "arena_door": house((164, 112, 206), (218, 210, 214), "star"), "cabin": house((212, 108, 76), (196, 146, 96)), "cave": cave(),
    "shelf": shelf(), "chest": chest(False), "chest_open": chest(True), "totem": totem(),
    "glow_crystal": rock(STONE_DARK, 0.8) + spike((120, 226, 240), (-7, -10, 5), 4, 18, -0.25) + spike((150, 240, 246), (7, -10, 5), 3.6, 15, 0.3) + spike((172, 246, 255), (0, -7, 6), 5, 26),
    "stairs_up": stairs(False),
}

# These fill the whole tile, so they are drawn straight from above and fit together.
BLOCKS_3D = {
    "stone_block": [block(STONE, seed=i) for i in range(3)], "coal_block": [block(STONE, ore=(58, 54, 70))], "iron_block": [block(STONE, ore=(236, 160, 104))],
    "crystal_block": [block(STONE, ore=(120, 222, 248))], "star_block": [block((112, 98, 112), ore=(255, 150, 206))],
    "wood_wall": [block(WOOD_LIGHT, WOOD_DARK, bricks=True)], "stone_wall": [block((190, 186, 186), (128, 122, 132), bricks=True)],
    "house_wall": [block((226, 192, 148), (164, 122, 88), bricks=True)], "cave_wall": [block((92, 84, 108), (62, 54, 78), seed=i) for i in range(3)],
    "counter": [block((224, 176, 116), (166, 118, 74))],
    "wood_floor": [[box(WOOD_LIGHT, (0, -28 + i * 8, 0), (32, 8, 1)) for i in range(4)]],
    "stairs_down": [stairs(True)],
    "soil": [soil(False)], "wet_soil": [soil(True)],
    "door_mat": [[box((178, 74, 74), (0, -22, 0), (28, 18, 1)), box((236, 196, 126), (0, -22, 1), (22, 12, 0.4)), box((178, 74, 74), (0, -22, 1.4), (17, 7, 0.4))]],
    "portal": [[glow((110, 76, 190), (0, -16, 0), 15), glow((160, 124, 240), (0, -16, 0), 11), glow((214, 196, 255), (0, -16, 0), 6)]],
}


# What flies through the air when a critter shoots. They all fly to the right.
SHOTS_3D = {
    "leaf": [ball(LEAF, (0, 0, 0), (9, 3, 4)), tube(LEAF_DARK, (-11, 0, 0), (8, 3, 0), 0.8), ball((160, 220, 110), (3, 2, 2), (4, 1, 1.4))],
    "fire": [tube((255, 120, 44), (4, 0, 0), (-15, 0, 3), 7, 0.5), tube((255, 206, 90), (5, 3, 0), (-6, 3, 1), 4.4, 0.5), glow((255, 236, 160), (6, 5, 0), 3)],
    "water": [ball((92, 170, 236), (0, 0, 0), 8), ball((220, 242, 255), (-2.6, 5, 3), 2.2), ball((92, 170, 236), (-11, 0, 2), 3.4)],
    "rock": [ball(STONE, (0, 0, 0), (8, 7, 7)), ball(STONE_DARK, (4, 4, -2), 3), ball(STONE_DARK, (-10, 0, 1), 2.6)],
    "spark": [flat((255, 224, 80), (-14, 0, 2), (0, 0, 8), (-1, 0, 2), (13, 0, 3), (0, 0, -8), (1, 0, -2)), flat((255, 250, 200), (-6, 1, 2), (0, 1, 4), (6, 1, 2), (0, 1, -3))],
    "ice": spike((160, 230, 252), (0, 0, -8), 5, 16) + [glow(WHITE, (-10, 0, 2), 2), glow(WHITE, (-8, 0, -4), 1.6)],
    "shadow": [ball((92, 66, 140), (0, 0, 0), 8), tube((92, 66, 140), (0, 0, 0), (-15, 0, 3), 6, 0.5), glow((200, 255, 220), (3, 6, 2), 1.8), glow((200, 255, 220), (-2, 6, 2), 1.8)],
    "star": [star_shape(GOLD, (0, 0, 0), 11), star_shape(WHITE, (0, 1, 0), 5)],
    "wild": [ball((236, 214, 184), (0, 0, 0), 7)],
}


# ================================================================ 🎒 little pictures of items
def bottle(colour, big=1.0):
    return [ball(colour, (0, 0, 7 * big), (8 * big, 7, 7.4 * big)), ball(WHITE, (-3 * big, 5, 9 * big), (1.6, 1, 2.4)), tube((220, 236, 244), (0, 0, 13 * big), (0, 0, 17 * big), 3), tube(WOOD, (0, 0, 18 * big), (0, 0, 20 * big), 2.8)]


def charm_ball(colour, trim, star=GOLD):
    """A round lucky charm on a loop, with a star on it."""
    loop = [(math.sin(a) * 3.4, 0, 21 + math.cos(a) * 3.4) for a in (i * math.tau / 10 for i in range(11))]
    return [tube(trim, a, b, 1.1) for a, b in zip(loop, loop[1:])] + [ball(colour, (0, 0, 9), 9.4), drum(trim, (0, 0, 16), 3.6, 2.6, 2.4), star_shape(star, (0, 9, 13), 6)]


def fold(colour, trim, shine=None):
    """A coat, or a suit of armour."""
    return [tube(colour, (-6, 0, 15), (-11, 1, 6), 3.4, 3), tube(colour, (6, 0, 15), (11, 1, 6), 3.4, 3), box(colour, (0, 0, 1), (14, 7, 16)), ball(colour, (0, 1, 15), (8, 4, 4)), tube(trim, (0, 4, 16), (0, 4, 2), 1.4),
            tube(trim, (-6.4, 3.6, 1.6), (6.4, 3.6, 1.6), 1.8), tube(trim, (-4, 3, 17), (4, 3, 17), 2.2), ball(shine or trim, (-3.6, 4.6, 10), 1.5)]


def seeds(colour):
    return [box((222, 188, 128), (0, 0, 0), (18, 6, 20)), box((198, 160, 104), (0, 0.4, 18), (19, 7, 4)), ball(WHITE, (0, 3, 9), (7, 1, 7)),
            ball(colour, (0, 5, 8.4), 4.4), ball(LEAF, (-2, 5, 14), (1.4, 1, 2.6)), ball(LEAF, (2, 5, 14), (1.4, 1, 2.6))]


ITEMS_3D = {
    "coin": [ball((226, 160, 50), (0, 0, 9), (9, 3, 9.6)), ball(GOLD, (0, 2, 9), (7.4, 2, 8)), tube((226, 160, 50), (0, 4, 5), (0, 4, 13), 1.3)],
    "wood": [tube(WOOD, (-9, -4, 4), (9, -4, 4), 4), tube(WOOD, (-9, 4, 4), (9, 4, 4), 4), tube(WOOD, (-8, 0, 11), (8, 0, 11), 4)] + [ball(WOOD_LIGHT, at, (1.4, 2.8, 2.8)) for at in ((12, -4, 4), (12, 4, 4), (11, 0, 11))],
    "stone": rock(STONE), "coal": rock((72, 66, 84)), "iron_ore": rock((168, 148, 140)) + [ball((240, 164, 104), at, 2.2) for at in ((-6, -1, 10), (1, 0, 7), (-2, -2, 15), (8, -3, 8))],
    "fiber": blades(LEAF, [(-5, 0), (0, 1), (5, 0)], 22) + [tube((214, 180, 110), (-6, 3, 8), (6, 3, 8), 1.6)],
    "iron": [box((170, 178, 196), (-5, 0, 0), (12, 16, 6), top=IRON), box((170, 178, 196), (6, 2, 0), (10, 16, 6), top=IRON), box((186, 194, 210), (0, 1, 6), (11, 16, 6), top=(226, 232, 242))],
    "crystal": spike((110, 210, 240), (-5, 0, 0), 4, 15, -0.25) + spike((110, 210, 240), (5, 0, 0), 4, 13, 0.3) + spike((160, 238, 252), (0, 2, 0), 5, 22),
    "star_ore": [star_shape((255, 140, 196), (0, 0, 10), 12), star_shape((255, 206, 230), (0, 1, 10), 7), glow(WHITE, (0, 2, 10), 2)],
    "fluff": leaves((246, 244, 250), [(-6, 0, 6, 6), (6, 0, 6, 6), (0, -2, 11, 7), (0, 3, 5, 6)]),
    "spirit_dust": [glow((186, 160, 250), (-6, 0, 6), 4), glow((140, 236, 220), (6, 0, 10), 3.4), glow((214, 196, 255), (-1, 0, 16), 3), star_shape(WHITE, (3, 1, 3), 3.4)],
    "charm": charm_ball((104, 184, 80), WOOD_LIGHT), "iron_charm": charm_ball((150, 164, 190), IRON), "star_charm": charm_ball((206, 104, 214), GOLD, WHITE),
    "berry": [ball(RED, (-4, 0, 5), 5.4), ball(RED, (5, 1, 6), 5.4), ball(RED, (0, 3, 11), 5), tube(LEAF_DARK, (0, 1, 14), (3, 0, 20), 1), ball(LEAF, (6, 0, 19), (4, 2, 2))],
    "cactus_fruit": [ball((236, 88, 130), (0, 0, 9), (7.4, 7, 9)), ball(LEAF, (-3, 0, 18), (2, 1, 3)), ball(LEAF, (3, 0, 18), (2, 1, 3))] + [ball(GOLD, at, 1) for at in ((-3, 6, 8), (3, 6, 11), (0, 6, 5))],
    "berry_pie": [drum(WOOD_DARK, (0, 0, 0), 11, 12.5, 5), drum((240, 190, 116), (0, 0, 5), 13, 12, 2.5), drum(RED, (0, 0, 7), 10, 9.4, 1)] + [tube((250, 206, 134), (x, -7, 9), (x, 7, 9), 1.3) for x in (-5, 0, 5)] + [tube((250, 206, 134), (-9, y, 9.5), (9, y, 9.5), 1.3) for y in (-4, 3)],
    "potion": bottle((240, 92, 120)), "big_potion": bottle((176, 112, 238), 1.15),
    "wake_tea": [drum(WHITE, (0, 0, 0), 6, 9, 10), drum((150, 196, 96), (0, 0, 9.4), 7.4, 7.4, 0.8), tube(WHITE, (8, 0, 8), (12, 0, 5), 1.6), tube(WHITE, (12, 0, 5), (7, 0, 2), 1.6), tube((226, 236, 240), (-2, 0, 13), (-3, 0, 19), 1.2, 0.5), tube((226, 236, 240), (3, 0, 13), (3, 0, 20), 1.2, 0.5)],
    "treat": [tube((232, 176, 104), (-7, 0, 9), (7, 0, 9), 4)] + [ball((240, 188, 116), (x, 0, z), 4) for x in (-9, 9) for z in (6, 12)],
    "evo_crystal": spike((255, 170, 224), (-1, 0, 0), 7, 26) + [star_shape(WHITE, (6, 6, 20), 4)],
    "hoe": tool_parts("hoe", IRON, (0, 0, 0), 60, 0.5), "watering_can": [drum(BLUE, (0, 0, 0), 8, 7, 11), tube(BLUE, (6, 0, 5), (14, 0, 13), 1.8, 1.4), ball(BLUE, (14, 0, 14), 2.8), tube((60, 110, 170), (-7, 0, 9), (-9, 0, 17), 1.2), tube((60, 110, 170), (-9, 0, 17), (4, 0, 16), 1.2)],
    "warm_coat": fold((206, 96, 76), WHITE, GOLD), "iron_armor": fold(IRON, (120, 130, 156), GOLD),
    "lava_boots": [s for x in (-6, 6) for s in (tube((226, 104, 52), (x, 0, 14), (x, 0, 5), 4), ball((226, 104, 52), (x, 4, 4), (4.4, 7, 4)), tube(DARK, (x, 0, 0.6), (x, 7, 0.6), 3.6), tube(GOLD, (x - 2, 1, 15), (x + 2, 1, 15), 2.4))],
    "turnip": crop("turnip", 2), "carrot": [tube((244, 142, 54), (-1, 0, 14), (5, 4, 0), 5.6, 0.8)] + [tube(LEAF, (-1, 0, 17), (x - 3, 0, 27 - abs(x) * 0.6), 2, 0.7) for x in (-7, 0, 6)], "pumpkin": crop("pumpkin", 2),
    "turnip_seed": seeds((190, 112, 196)), "carrot_seed": seeds((244, 142, 54)), "pumpkin_seed": seeds((226, 116, 34)),
    "heart": [ball(RED, (-4.6, 0, 12), 5.8), ball(RED, (4.6, 0, 12), 5.8), flat(RED, (-9.6, 0.1, 9.6), (0, 0.1, 0), (9.6, 0.1, 9.6), (0, 0.1, 14)), ball((255, 190, 190), (-5, 4, 15), 1.8)],
    "food": [tube(WHITE, (4, 0, 6), (11, 0, 1), 1.8), ball(WHITE, (12, 0, 2), 2.4), ball((186, 106, 62), (-3, 0, 11), (9, 7, 7.6)), ball((226, 150, 92), (-5, 5, 13), (3, 1, 2.4))],
}
for _tier, _name in enumerate(("wood_pick", "stone_pick", "iron_pick", "crystal_pick"), 1):
    ITEMS_3D[_name] = [tube(WOOD, (-9, 0, 0), (6, 0, 15), 1.7), tube(PICK_COLOURS[_tier], (6, 0, 15), (12, 0, 10), 2.6, 2.2), tube(PICK_COLOURS[_tier], (12, 0, 10), (13, 0, 3), 2.2, 0.5),
                       tube(PICK_COLOURS[_tier], (6, 0, 15), (0, 0, 20), 2.6, 2.2), tube(PICK_COLOURS[_tier], (0, 0, 20), (-7, 0, 20), 2.2, 0.5), ball(WOOD_DARK, (6, 0, 15), 2.4)]
