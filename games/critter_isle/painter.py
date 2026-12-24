"""
painter.py -- draws everything you see. It never changes the game itself.
"""
import math
import weakref

import pygame

import settings
from art import FRAMES, TURNS, WIND, ArtBox
from critters import CRITTERS, MOVES, TYPE_COLOURS
from farm import CROPS, is_crop
from fighters import BURST_RANGE, STAGE, type_bonus
from items import ITEMS, THINGS
from lands import AROUND, LANDS
from lighting import Lighting
from scenery import Scenery, element
from settings import SCREEN_HEIGHT, SCREEN_WIDTH, TILE
from story import CHAPTERS, QUESTS

COLOURS = {"white": (246, 242, 232), "dim": (176, 170, 164), "good": (146, 232, 136),
           "bad": (246, 122, 108), "gold": (255, 214, 96)}
PANEL = (40, 46, 62)
PANEL_LIGHT = (66, 78, 106)
EDGE = (110, 132, 176)
INK = (20, 20, 30)
SKILL_RECTS = [pygame.Rect(SCREEN_WIDTH // 2 - 354 + i * 178, SCREEN_HEIGHT - 134, 172, 46) for i in range(4)]
FLAT = ("wood_floor", "nest", "door_mat", "stairs_up", "stairs_down", "portal")     # these lie on the ground
SEE_THROUGH = ("oak", "pine", "snow_pine", "palm", "burnt_tree")                    # when you stand behind them
SHADOWS = {"oak": (42, 18), "palm": (40, 16), "bush": (32, 12), "tall_grass": (28, 8), "torch": (14, 7), "star_gate": (84, 26),
           "cave": (100, 26), "gate": (34, 10), "shrine": (48, 20)}

HELP = [
    ("WASD / arrows", "walk"),
    ("SPACE / left mouse", "chop, mine, and bonk wild critters"),
    ("E / right mouse", "use what's in front of you, or what you hold"),
    ("Q", "throw a charm to catch a critter"),
    ("1-9 / mouse wheel", "choose what you hold"),
    ("1-4 or click", "in a fight: use one of your critter's 4 skills"),
    ("C  B  T  K  M", "craft, bag, team, critter book, map"),
    ("R", "swap: call the next critter in your team"),
    ("J", "jobs: the fastest way to grow strong"),
    ("Hoe, seeds, can", "farm: dig, plant, water, sleep, pick"),
    ("ESC / F5 / F11", "pause / save / full screen"),
    ("", ""),
    ("", "Bonk a wild critter to start a fight. Click skills! Without them your"),
    ("", "critter only tackles, dodges, or runs away. Green skills do double"),
    ("", "damage. When the wild critter gets dizzy, throw a charm!"),
]


class Painter:
    def __init__(self, game):
        self.game = game
        self.screen = game.screen
        self.font = pygame.font.Font(None, 24)
        self.small = pygame.font.Font(None, 19)
        self.big = pygame.font.Font(None, 42)
        self.huge = pygame.font.Font(None, 100)
        self.art = ArtBox()
        self.scenery = Scenery()
        self.lighting = Lighting((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        self.looks = weakref.WeakKeyDictionary()    # who -> [x, y, which way it looks]
        self.last_time = self.dt = 0.0
        self.sidestep = 0.0         # 0 to 1: a step to the side, to swing at something above or below you
        self.rows = []              # where the menu rows are, for the mouse
        self.bar_start = 0
        self.notice = ""
        self.mouse_used = False
        self.map_picture = None

    # ================================================================ little tools
    def text(self, words, x, y, colour="white", font=None, center=False, right=False, alpha=1.0):
        font = font or self.font
        colour = COLOURS.get(colour, colour) if isinstance(colour, str) else colour
        for shade, offset in ((INK, 2 if font in (self.big, self.huge) else 1), (colour, 0)):
            img = font.render(words, True, shade)
            rect = img.get_rect()
            if center:
                rect.center = (int(x), int(y))
            elif right:
                rect.topright = (int(x), int(y))
            else:
                rect.topleft = (int(x), int(y))
            if alpha < 1:
                img.set_alpha(int(255 * alpha))
            self.screen.blit(img, rect.move(offset, offset))
        return rect

    def wrap(self, words, width, font):
        lines, line = [], ""
        for word in words.split(" "):
            if line and font.size(line + " " + word)[0] > width:
                lines.append(line)
                line = word
            else:
                line = (line + " " + word) if line else word
        return lines + [line]

    def panel(self, rect, colour=PANEL):
        rect = pygame.Rect(rect)
        pygame.draw.rect(self.screen, INK, rect.inflate(6, 6), border_radius=9)
        pygame.draw.rect(self.screen, EDGE, rect.inflate(2, 2), border_radius=8)
        pygame.draw.rect(self.screen, colour, rect, border_radius=7)

    def bar(self, x, y, w, part, colour, h=8):
        pygame.draw.rect(self.screen, INK, (x - 1, y - 1, w + 2, h + 2))
        pygame.draw.rect(self.screen, (72, 66, 74), (x, y, w, h))
        pygame.draw.rect(self.screen, colour, (x, y, int(w * max(0, min(1, part))), h))

    @staticmethod
    def health_colour(part):
        return (110, 210, 96) if part > 0.5 else (240, 200, 70) if part > 0.22 else (232, 88, 76)

    def camera(self):
        world_px = self.game.world.size * TILE
        p = self.game.player

        def follow(spot, screen):
            if world_px < screen:                       # a small room: keep it in the middle
                return (world_px - screen) // 2
            return int(min(max(spot - screen / 2, 0), world_px - screen))
        return follow(p.x, SCREEN_WIDTH), follow(p.y, SCREEN_HEIGHT)

    def mouse_in_world(self):
        cam_x, cam_y = self.camera()
        mx, my = pygame.mouse.get_pos()
        return mx + cam_x, my + cam_y

    # ================================================================ the whole picture
    def draw(self):
        g = self.game
        if g.state == "title":
            self.draw_title()
        elif g.state == "map":
            self.draw_map()
        else:
            self.draw_world()
            if g.evolving and not g.menus:
                self.draw_evolving(*g.evolving[0])
            elif not g.menus:
                self.draw_hud()
        self.rows = []
        if g.menus:
            self.draw_menu(g.menus[-1])

    # ================================================================ the world
    def put(self, picture, x, y):
        self.screen.blit(picture.img, (round(x) - picture.x, round(y) - picture.y))

    def put_shadow(self, x, y, w, h):
        img = self.art.shadow(int(w), int(h))
        self.screen.blit(img, (round(x + w * 0.08) - img.get_width() // 2, round(y) - img.get_height() // 2))

    def look(self, who, at=None, speed=11):
        """Which way somebody looks (0 to 15). Everybody turns smoothly, towards where they
        walk, or towards the spot `at` when they stand still."""
        x, y, angle = self.looks.get(who, (who.x, who.y, 0.0))
        dx, dy = who.x - x, who.y - y
        walking = 0.3 < math.hypot(dx, dy) < 40
        if at and not walking:
            dx, dy = at[0] - who.x, at[1] - who.y
        if walking or at:
            turn = (math.atan2(dx, dy) - angle + math.pi) % math.tau - math.pi
            angle += turn * min(1, self.dt * speed)
        self.looks[who] = (who.x, who.y, angle)
        return round(angle / math.tau * TURNS) % TURNS, walking

    def draw_world(self):
        g, art, world, screen = self.game, self.art, self.game.world, self.screen
        self.dt, self.last_time = max(0.0, min(0.1, g.time - self.last_time)), g.time
        cam_x, cam_y = self.camera()
        if g.shake > 0 and not g.menus and not g.evolving:
            power = 9 * g.shake ** 2 * settings.SHAKE
            cam_x += round(math.sin(g.time * 71) * power)
            cam_y += round(math.cos(g.time * 59) * power * 0.8)
        first_x, first_y = max(0, cam_x // TILE), max(0, cam_y // TILE)
        screen.fill((24, 22, 32))
        last_x = min(world.size, (cam_x + SCREEN_WIDTH) // TILE + 1)
        last_y = min(world.size, (cam_y + SCREEN_HEIGHT) // TILE + 1)
        wave = int(g.time * 5) % 8
        flat, standing = [], []             # standing things get sorted by their feet
        for ty in range(first_y, last_y):
            for tx in range(first_x, last_x):
                ground = world.ground[ty][tx]
                if ground == "void":
                    continue
                picture = art.path if ground == "path" else art.ground[world.land[ty][tx]] if ground == "land" else \
                    (art.water if ground == "water" else art.lava)[wave]
                screen.blit(picture, (tx * TILE - cam_x, ty * TILE - cam_y), art.spot(tx, ty))
        for ty in range(first_y, last_y):                   # after all the tiles, so edges overlap
            for tx in range(first_x, last_x):
                if world.ground[ty][tx] != "void":
                    self.scenery.ground_detail(screen, world, tx, ty, tx * TILE - cam_x, ty * TILE - cam_y, g.time)
        for ty in range(first_y, min(world.size, last_y + 3)):
            for tx in range(max(0, first_x - 2), min(world.size, last_x + 2)):
                obj = world.objects.get((tx, ty))
                if obj is None or obj["kind"] == "wall_part":
                    continue
                kind, x, y = obj["kind"], tx * TILE - cam_x + TILE // 2, (ty + 1) * TILE - cam_y
                if kind == "soil" or is_crop(kind):
                    self.put(art.blocks["wet_soil" if obj["wet"] else "soil"][0], x, y)
                if kind in FLAT:
                    flat.append((art.blocks[kind][0] if kind in art.blocks else art.things[kind], x, y))
                elif kind != "soil":
                    standing.append(((ty + 1) * TILE - (0 if THINGS[kind]["solid"] else 8), "thing", (tx, ty), obj))
                    if kind not in art.blocks:
                        if "regrow" not in obj:
                            self.put_shadow(x, y - (10 if kind not in ("cave",) and not kind.endswith("_door") and kind != "cabin" else 2),
                                            *SHADOWS.get(kind, (100, 20) if kind.endswith("_door") or kind == "cabin" else (32, 14)))
                    elif (tx, ty + 1) not in world.objects:
                        self.put_shadow(x, y, 38, 14)
        for picture, x, y in flat:
            self.put(picture, x, y)
        if not g.menus:
            pos = g.facing_tile()
            pygame.draw.rect(screen, (255, 255, 255), (pos[0] * TILE - cam_x + 1, pos[1] * TILE - cam_y + 1, TILE - 2, TILE - 2), 1,
                             border_radius=9)
        standing += [(c.y, "critter", None, c) for c in g.wild + g.squad()]
        p, feet = g.player, g.player.y
        thing = world.thing_at(p.aim) if p.swing > 0 and p.action == "hit" else None
        if thing and (p.aim[1] == p.tile[1] or thing["kind"] not in art.blocks and thing["kind"] not in SEE_THROUGH):
            feet = max(feet, (p.aim[1] + 1) * TILE + 1)     # the tool lands ON the thing, not behind it
        standing.append((feet, "player", None, p))
        standing.sort(key=lambda s: s[0])
        self.target = g.catch_target()
        for _, what, pos, thing in standing:
            if what == "thing":
                self.draw_thing(pos, thing, cam_x, cam_y)
            elif what == "critter":
                self.draw_critter(thing, cam_x, cam_y)
            else:
                self.draw_player(cam_x, cam_y)

        for x, y, radius, colour in g.rings:
            fade = 1 - radius / BURST_RANGE
            pygame.draw.ellipse(screen, colour, (x - cam_x - radius, y - cam_y - 6 - radius * 0.65, radius * 2, radius * 1.3), 2 + int(8 * fade))
        for shot in g.shots:
            x, y = shot["x"] - cam_x, shot["y"] - cam_y
            angle = -math.degrees(math.atan2(shot["vy"], shot["vx"]))
            img = pygame.transform.rotozoom(art.shots[MOVES[shot["move"]]["type"]], angle, 1.1 + 0.1 * math.sin(g.time * 30))
            screen.blit(img, img.get_rect(center=(x, y)))
        for throw in g.throws:
            icon = pygame.transform.rotozoom(art.icon(throw["charm"]), -g.time * 900 % 360, 1)
            screen.blit(icon, icon.get_rect(center=(throw["x"] - cam_x, throw["y"] - cam_y)))
        for x, y, _, _, life, colour in g.particles:
            size = 1.5 + 4 * life
            pygame.draw.circle(screen, tuple(c * 3 // 5 for c in colour), (x - cam_x, y - cam_y + 1), size)
            pygame.draw.circle(screen, colour, (x - cam_x, y - cam_y), size * 0.8)

        for kind, x, y, seconds in g.effects:
            if seconds >= 0:
                element(screen, kind, x - cam_x, y - cam_y, min(1, seconds * 2))
        self.scenery.air(screen, g, cam_x, cam_y)
        self.scenery.weather(screen, g, cam_x, cam_y, self.dt)
        lights = []
        for tx, ty in world.lights:
            x, y = world.tile_center(tx, ty)
            radius = THINGS[world.objects[tx, ty]["kind"]]["light"]
            if -radius < x - cam_x < SCREEN_WIDTH + radius and -radius < y - cam_y < SCREEN_HEIGHT + radius:
                lights.append((x - cam_x, y - cam_y, radius + math.sin(g.time * 8 + tx) * 3))
        lights.append((p.x - cam_x, p.y - cam_y - 10, 190 if g.helper() == "fire" else 80))
        dark = g.darkness()
        self.lighting.draw(screen, dark, lights)
        if dark > 0.1 and world.kind == "island":           # somebody is home!
            for tx, ty in world.lights:
                kind = world.objects[tx, ty]["kind"]
                if not kind.endswith("_door") and kind != "cabin":
                    continue
                x, y = tx * TILE - cam_x + TILE // 2, (ty + 1) * TILE - cam_y
                if -80 < x < SCREEN_WIDTH + 80 and -60 < y < SCREEN_HEIGHT + 100:
                    level = int(dark * 5) / 5 * (0.94 if math.sin(g.time * 5 + tx * 3) > 0.7 else 1)       # like a fire
                    window = art.light(46, 42, (int(120 * level), int(76 * level), int(20 * level)))
                    floor = art.light(64, 34, (int(84 * level), int(52 * level), int(12 * level)))
                    for side in (-27, 27):
                        screen.blit(window, (x + side - 23, y - 38), special_flags=pygame.BLEND_RGB_ADD)
                        screen.blit(floor, (x + side - 32, y - 6), special_flags=pygame.BLEND_RGB_ADD)

        for words, x, y, life, colour in g.floaters:
            self.text(words, x - cam_x, y - cam_y, colour, self.small, center=True, alpha=min(1, life * 2))

    def draw_thing(self, pos, obj, cam_x, cam_y):
        g, art, kind = self.game, self.art, obj["kind"]
        tx, ty = pos
        if "regrow" in obj:
            left = {"bush": "bush_empty", "rock": "rubble"}.get(kind, "stump" if kind in SEE_THROUGH else None)
            if left is None:
                return
            picture = art.things[left]
        elif kind in art.blocks:
            looks = art.blocks[kind]
            picture = looks[(tx * 7 + ty * 13) % len(looks)]
        elif kind in art.plants:                    # the wind blows across the island in waves
            wind = math.sin(g.time * 1.7 - tx * 0.55 - ty * 0.3) * 0.65 + math.sin(g.time * 3.1 + tx * 1.9) * 0.35
            if g.world.kind == "island":
                wind = wind * (0.6 + 0.4 * self.scenery.falling["rain"]) + 0.3 * self.scenery.falling["rain"]
            picture = art.plants[kind][round((max(-1, min(1, wind)) + 1) / 2 * (WIND - 1))]
        elif is_crop(kind):
            crop = kind[:-5]
            picture = art.crops[crop, 2 if obj["age"] >= CROPS[crop]["days"] else min(obj["age"], 1)]
        elif kind == "planter" and obj["ripe_in"] > 0:
            picture = art.things["planter_empty"]
        else:
            picture = art.things["person " + obj["who"] if kind == "person" else kind]
        x, y = tx * TILE - cam_x + TILE // 2, (ty + 1) * TILE - cam_y - (10 if kind == "person" else 0)
        digging, p = g.digging.get(pos), g.player
        if digging and p.action == "hit" and p.aim == pos and 0 < p.swing < p.swing_time / 2:
            x += math.sin(g.time * 70) * 5 * p.swing / p.swing_time         # it shakes AFTER the tool lands
        hiding = kind in SEE_THROUGH and "regrow" not in obj and abs(p.x - cam_x - x) < 22 and y - 58 < p.y - cam_y < y - 8
        if hiding:
            picture.img.set_alpha(130)
        self.put(picture, x, y)
        if hiding:
            picture.img.set_alpha(255)
        if kind == "star_gate" and len(g.gems) == len(AROUND):
            glow = 40 + int(20 * math.sin(g.time * 4))
            pygame.draw.ellipse(self.screen, (170 + glow, 130 + glow, 220), (x - 20, y - 70, 40, 52))
        if kind == "shrine" and obj["land"] in g.gems:
            self.text("done", x, y - 62, "good", self.small, center=True)
        if digging:
            self.bar(x - 12, y + 2, 24, digging / THINGS[kind]["hp"], (240, 220, 140), 3)

    def in_water(self, who):
        tx, ty = who.tile
        world = self.game.world
        return world.in_bounds(tx, ty) and world.ground[ty][tx] == "water" and not world.thing_at((tx, ty))

    def put_swimmer(self, img, picture, x, y, deep):
        """Only the part above the water, with a ripple around it."""
        left, top = round(x) - picture.x, round(y) - picture.y + deep
        self.screen.blit(img, (left, top), (0, 0, img.get_width(), picture.y - deep + 2))
        wide = 24 + 3 * math.sin(self.game.time * 4)
        pygame.draw.ellipse(self.screen, (206, 236, 250), (x - wide / 2, y - 3, wide, 9), 2)

    def draw_critter(self, c, cam_x, cam_y):
        g, screen = self.game, self.screen
        if not c.wild and not c.awake:
            return
        x, y = c.x - cam_x, c.y - cam_y
        if c.trapped:                       # wobbling inside a charm
            trap = next((t for t in g.traps if t["critter"] is c), None)
            icon = self.art.icon(trap["charm"] if trap else "charm")
            icon = pygame.transform.rotozoom(icon, math.sin(g.time * 14) * 22, 1)
            self.put_shadow(x, y - 1, 22, 9)
            screen.blit(icon, icon.get_rect(center=(x, y - 10)))
            return
        size = (1.0, 1.15, 1.32)[STAGE[c.species]] * (1.7 if c.boss else 1)
        foe = None
        if c.awake and (c.angry or not c.wild):                         # look at the one you fight
            foe = min(g.enemies_of(c), key=lambda e: math.hypot(e.x - c.x, e.y - c.y), default=None)
        turn, walking = self.look(c, (foe.x, foe.y) if foe else None)
        frame = int(c.walk_time * 2.2 * FRAMES) % FRAMES if walking else 0
        if walking:
            hop = abs(math.sin(c.walk_time * 2.2 * math.tau)) * 3
        else:
            hop = 0
        blink = (g.time + id(c) % 97) % 3.7 < 0.13
        if c.lunge > 0:
            hop += 5
        if c.type == "shadow":
            hop += 5 + math.sin(g.time * 5 + c.x * 0.02) * 3
        picture = self.art.critter(c.species, size, turn if c.awake else 0, frame, c.lunge > 0, blink or not c.awake)
        img, (w, h) = picture.img, picture.img.get_size()
        swimming = self.in_water(c) and c.awake
        if not swimming:
            self.put_shadow(x, y, 26 * size, 11 * size)
        if c.flash > 0:
            img = img.copy()
            img.fill((110, 110, 110), special_flags=pygame.BLEND_RGB_ADD)
        if not c.awake:                     # dizzy: lying down with stars around
            img = pygame.transform.rotate(img, 90)
            top = y - img.get_height() + 5
            screen.blit(img, (x - img.get_width() / 2, top))
        elif swimming:
            top = y - picture.y + 7
            self.put_swimmer(img, picture, x, y, 7)
        else:
            top = y - picture.y - hop
            screen.blit(img, (round(x) - picture.x, round(top)))
        if c.shield > 0:
            pygame.draw.circle(screen, (150, 210, 255), (x, y - h * 0.4), h * 0.5 + 5, 2)
            pygame.draw.arc(screen, (240, 250, 255), (x - h * 0.42, y - h * 0.82, h * 0.84, h * 0.84), 1.7, 2.8, 3)
        if c.boost > 0:
            for i in range(3):
                at = (x - 12 + i * 12, top - 2 - (g.time * 40 + i * 9) % 14)
                pygame.draw.polygon(screen, (255, 190, 70), [(at[0] - 4, at[1] + 4), (at[0], at[1] - 3), (at[0] + 4, at[1] + 4)])
        if not c.awake:
            for i in range(3):
                a = g.time * 5 + i * 2.1
                pygame.draw.circle(screen, COLOURS["gold"], (int(x + math.cos(a) * 18), int(top - 4 + math.sin(a) * 5)), 3)
        near = math.hypot(c.x - g.player.x, c.y - g.player.y) < 7 * TILE
        if c.wild and (near or c.angry):
            boss = g.boss_fight and c in g.boss_fight["critters"]
            aimed = c is self.target
            if aimed or not g.in_fight():
                self.text("{} Lv{}".format(c.name, c.level), x, top - 20, "bad" if c.angry else "white", self.small,
                          center=True)
            self.bar(x - 20, top - 11, 40, c.hp / c.max_hp, self.health_colour(c.hp / c.max_hp), 4)
            charm = g.best_charm()
            if charm and aimed and not boss:
                chance = int(100 * c.catch_chance(ITEMS[charm]["charm"]))
                self.text("catch {}%".format(chance), x, y + 14, "gold" if chance >= 50 else "dim", self.small, center=True)
        elif not c.wild and (g.in_fight() or c.hp < c.max_hp):
            self.bar(x - 14, top - 7, 28, c.hp / c.max_hp, self.health_colour(c.hp / c.max_hp), 4)

    def draw_player(self, cam_x, cam_y):
        g, p = self.game, self.game.player
        dx, dy = {"down": (0, 1), "up": (0, -1), "left": (-1, 0), "right": (1, 0)}[p.facing]
        action, tool, t = None, None, 0.0
        if p.swing > 0:
            action, t = p.action, 1 - p.swing / p.swing_time
            tool = {"hit": p.tool, "till": "hoe", "water": "can"}.get(action)
            if p.aim and p.aim != p.tile:
                x, y = g.world.tile_center(*p.aim)
                dx, dy = x - p.x, y - p.y
        strikes = action in ("hit", "till")
        up_down = strikes and abs(dx) < abs(dy) * 0.6
        if up_down:                             # turn a bit, so you can see the tool (and don't hide it behind your head)
            dx = abs(dy) * 0.9
        self.sidestep += (up_down - self.sidestep) * min(1, self.dt * 16)
        x, y = p.x, p.y
        if action:                              # look at what you do, even while you walk
            self.looks[p] = (x, y, self.looks.get(p, (0, 0, 0.0))[2])
        turn, _ = self.look(p, (x + dx, y + dy), speed=26 if action else 14)
        if action == "till":
            t = 0.36 + t * 0.64                 # the hoe comes down right away
        coat = "iron_armor" if g.count("iron_armor") else "warm_coat" if g.count("warm_coat") else None
        picture = self.art.trainer(turn, int(p.walk_time * 2.1 * FRAMES) % FRAMES if p.moving else None,
                                   "swing" if strikes else action, int(t * 20), tool, g.tier(),
                                   g.tier() > 0 and tool not in ("pick", "axe"), coat, g.count("lava_boots") > 0)
        img = picture.img
        if p.hurt > 0:
            img = img.copy()
            img.fill((120, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
        x, y = p.x - cam_x - 12 * self.sidestep, p.y - cam_y
        if self.in_water(p):
            self.put_swimmer(img, picture, x, y, 11)
        else:
            self.put_shadow(x, y, 26, 11)
            self.screen.blit(img, (round(x) - picture.x, round(y) - picture.y))
        if strikes and tool and 0.44 < t < 0.62:                        # a quick white swoosh
            a = turn / TURNS * math.tau
            fx, fy = math.sin(a), math.cos(a) * 0.6
            arc = [(x + fx * r * math.cos(k), y - 17 + fy * r * math.cos(k) - r * 0.85 * math.sin(k))
                   for r, ks in ((29, (1.5, 1.1, 0.7, 0.3, -0.1, -0.4)), (22, (-0.4, -0.1, 0.3, 0.7, 1.1))) for k in ks]
            self.shade.fill((0, 0, 0, 0))
            pygame.draw.polygon(self.shade, (255, 255, 255, 120), arc)
            self.screen.blit(self.shade, (x - 50, y - 70), (x - 50, y - 70, 100, 110))

    # ================================================================ the information on top
    def draw_hud(self):
        g, p = self.game, self.game.player
        self.panel((12, 12, 190, 74))
        self.screen.blit(self.art.icon("heart", 22), (19, 17))
        self.bar(48, 23, 142, p.health / settings.MAX_HEALTH, (226, 84, 84), 10)
        self.screen.blit(self.art.icon("food", 24), (18, 39))
        self.bar(48, 45, 142, p.hunger / settings.MAX_HUNGER, (236, 172, 72), 10)
        self.text("{} {}".format("Night" if g.night else "Day", g.day), 48, 63, "white", self.small)
        self.text(("Voices {}/{}" if "star" in g.gems else "Gems {}/{}").format(
            sum(("echo " + a if "star" in g.gems else a) in g.gems for a in AROUND), len(AROUND)), 192, 63, "gold", self.small, right=True)
        self.screen.blit(self.art.icon("coin"), (210, 14))
        self.text(str(g.count("coin")), 238, 20, "gold")

        for i, c in enumerate(g.squad()):               # your squad, down the left side
            y = 100 + i * 50
            self.panel((12, y, 190, 42))
            self.screen.blit(self.art.portrait(c.species, 34), (16, y + 4))
            self.text("{}  Lv{}".format(c.name, c.level), 54, y + 4, "white" if c.awake else "dim", self.small)
            if c.awake:
                self.bar(54, y + 21, 140, c.hp / c.max_hp, self.health_colour(c.hp / c.max_hp), 6)
                self.bar(54, y + 32, 140, c.xp / c.xp_needed(), (110, 170, 250), 3)
            else:
                self.text("wakes up in {}s".format(int(c.faint_time) + 1), 54, y + 22, "bad", self.small)

        resting = g.team[settings.SQUAD_SIZE:]          # the others wait in your bag
        for i, c in enumerate(resting):
            x, y = 12 + i * 38, 104 + len(g.squad()) * 50
            self.panel((x, y, 34, 38), PANEL if c.awake else (30, 30, 40))
            img = self.art.portrait(c.species, 28)
            if not c.awake:
                img = pygame.transform.grayscale(img)
            self.screen.blit(img, (x + 3, y + 2))
            self.bar(x + 4, y + 32, 26, c.hp / c.max_hp, self.health_colour(c.hp / c.max_hp), 3)
        if resting:
            self.text("R: swap", 14, 146 + len(g.squad()) * 50, "dim", self.small)

        if g.quest < len(QUESTS):
            quest = QUESTS[g.quest]
            words, need = quest["text"], quest["need"]
            if need[2] > 1:
                words += "  ({}/{})".format(g.quest_count(need), need[2])
            lines = self.wrap(words, 250, self.small)
            if g.job:
                lines += self.wrap("Job: {}  ({}/{})".format(g.job["text"], g.job_count(), g.job["amount"]), 250, self.small)
            self.panel((SCREEN_WIDTH - 282, 12, 270, 30 + 17 * len(lines)))
            self.text(CHAPTERS[max(0, g.chapter)]["title"], SCREEN_WIDTH - 272, 18, "gold", self.small)
            for i, line in enumerate(lines):
                self.text(line, SCREEN_WIDTH - 272, 36 + 17 * i, font=self.small)
            verb, what, _ = quest["need"]
            island = g.scenes["island"]
            goal = {"gem": island.star_gate if what == "star" else island.shrines.get(what.split()[-1]), "won": island.star_gate, "cleared": island.caves.get(what),
                    "visited": island.doors.get(what)}.get(verb) or (island.doors["arena"] if what == "arena" else None)
            if goal and g.world is island:
                self.draw_arrow(goal)

        boss = next((c for c in g.wild if c.boss), None)
        if boss:
            self.panel((SCREEN_WIDTH / 2 - 180, 14, 360, 40))
            self.text("{}  Lv{}".format(boss.name, boss.level), SCREEN_WIDTH / 2, 26, "gold", self.small, center=True)
            self.bar(SCREEN_WIDTH / 2 - 166, 38, 332, boss.hp / boss.max_hp, (226, 84, 84), 9)
        if g.banner[1] > 0:
            self.text(g.banner[0], SCREEN_WIDTH / 2, 120, "gold", self.big, center=True, alpha=min(1, g.banner[1]))
        for i, (words, colour, life) in enumerate(reversed(g.messages)):
            self.text(words, 16, SCREEN_HEIGHT - (152 if g.in_fight() else 92) - i * 19, colour, self.small, alpha=min(1, life))
        self.draw_hotbar()
        if g.in_fight():
            self.draw_skills()

    def skill_at(self, pos):
        """Which skill button is under the mouse? (0 to 3, or None)"""
        if not self.game.in_fight():
            return None
        return next((i for i, rect in enumerate(SKILL_RECTS) if rect.collidepoint(pos)), None)

    def draw_skills(self):
        """Four big buttons: click one (or press 1 to 4) and your critter does it."""
        g, c = self.game, self.game.team[0]
        foe = min(g.enemies_of(c), key=lambda e: math.hypot(e.x - c.x, e.y - c.y), default=None)
        skills = c.skills()
        later = sorted((level, move) for level, move in c.info["moves"].items() if level > c.level)
        over = self.skill_at(pygame.mouse.get_pos()) if self.mouse_used else None
        for i, rect in enumerate(SKILL_RECTS):
            if i >= len(skills):                            # not learned yet
                self.panel(rect, (30, 32, 44))
                if i - len(skills) < len(later):
                    level, move = later[i - len(skills)]
                    self.text(MOVES[move]["name"], rect.x + 32, rect.y + 6, "dim")
                    self.text("at level {}".format(level), rect.x + 32, rect.y + 27, "dim", self.small)
                continue
            move, info = skills[i], MOVES[skills[i]]
            wait, ready = c.rests.get(move, 0), move not in c.rests and c.awake
            colour = TYPE_COLOURS[info["type"]]
            self.panel(rect, tuple((p * 2 + q) // 3 for p, q in zip(PANEL, colour)) if ready else PANEL)
            if wait:                                        # it fills up again
                part = 1 - wait / info["rest"]
                pygame.draw.rect(self.screen, PANEL_LIGHT, (rect.x, rect.y, int(rect.w * part), rect.h), border_radius=7)
            pygame.draw.circle(self.screen, INK, (rect.x + 17, rect.centery), 12)
            pygame.draw.circle(self.screen, colour, (rect.x + 17, rect.centery), 10)
            self.text(str(i + 1), rect.x + 17, rect.centery, font=self.small, center=True)
            self.text(info["name"], rect.x + 34, rect.y + 6, "white" if ready else "dim")
            words, how = {"heal": "heals", "shield": "blocks", "boost": "hits harder"}.get(info.get("does")), "dim"
            if words is None:
                bonus = type_bonus(info["type"], foe.type) if foe else 1
                words, how = ("super strong!", "good") if bonus > 1 else ("weak here", "bad") if bonus < 1 else ("power {}".format(info["power"]), "dim")
            self.text("{:.0f}s".format(wait + 0.5) if wait else words, rect.x + 34, rect.y + 27, "white" if wait else how, self.small)
            if move == c.order or (i == over and ready):
                pygame.draw.rect(self.screen, COLOURS["gold"], rect, 3, border_radius=7)

    def draw_evolving(self, old, new, t):
        """The big moment: your critter glows, changes shape again and again, and then..."""
        screen, art, cx, cy = self.screen, self.art, SCREEN_WIDTH // 2, 290
        colour = TYPE_COLOURS[CRITTERS[new]["type"]]
        self.shade.fill((12, 12, 30, int(225 * min(1, t * 3))))
        screen.blit(self.shade, (0, 0))
        done = t > 3.0
        for i in range(12):                                             # rays of light
            a, size = i * math.tau / 12 + t * 0.7, 420 * min(1, t / 3) if not done else 420
            points = [(cx, cy)] + [(cx + math.cos(a + d) * size, cy + math.sin(a + d) * size) for d in (-0.09, 0.09)]
            pygame.draw.polygon(screen, tuple(int(c * (0.55 if done else 0.3)) for c in colour), points)
        for r in (150, 128, 106):
            pygame.draw.circle(screen, tuple(int(c * (1.5 - r / 150)) for c in colour), (cx, cy), r * min(1, t * 2))
        if done:
            species, white = new, max(0.0, 1 - (t - 3.0) * 1.6)
        else:
            species = new if t > 0.9 and math.sin(1.6 * t ** 3) > 0 else old           # faster and faster
            white = min(1.0, t / 0.9)
        img = art.portrait(species, 190).copy()
        img.fill((int(255 * white),) * 3 + (0,), special_flags=pygame.BLEND_RGBA_ADD)
        grow = 1 + 0.12 * math.sin(t * 9) * (not done) + (0.25 * max(0, 1 - (t - 3) * 4) if done else 0)
        img = pygame.transform.rotozoom(img, 0, grow)
        screen.blit(img, img.get_rect(center=(cx, cy)))
        for i in range(26 if done else 10):                             # sparkles: in at first, then out
            part = (t * 0.9 + i * 0.137) % 1
            r = 60 + 260 * (part if done else 1 - part)
            a = i * 2.4 + t * 0.4
            pygame.draw.circle(screen, (255, 244, 190) if i % 2 else (255, 255, 255), (cx + math.cos(a) * r, cy + math.sin(a) * r), 1 + 3 * (1 - part))
        if done:
            self.text("{} evolved into {}!".format(CRITTERS[old]["name"], CRITTERS[new]["name"]), cx, 490, "gold", self.big, center=True)
        else:
            self.text("What? {} is changing!".format(CRITTERS[old]["name"]), cx, 490, "white", self.big, center=True)

    def draw_arrow(self, tile):
        """An arrow around the trainer that points to the next goal."""
        p = self.game.player
        cam_x, cam_y = self.camera()
        x, y = self.game.world.tile_center(*tile)
        gap = math.hypot(x - p.x, y - p.y)
        if gap < 9 * TILE:
            return
        angle = math.atan2(y - p.y, x - p.x)
        cx = p.x - cam_x + math.cos(angle) * 90
        cy = p.y - cam_y - 14 + math.sin(angle) * 90
        points = [(cx + math.cos(angle + a) * r, cy + math.sin(angle + a) * r) for a, r in ((0, 14), (2.5, 11), (-2.5, 11))]
        pygame.draw.polygon(self.screen, COLOURS["gold"], points)
        pygame.draw.polygon(self.screen, INK, points, 2)

    def draw_hotbar(self):
        g = self.game
        items = g.hotbar()
        holding = g.holding()
        self.bar_start = max(0, min(g.selected - 4, len(items) - 9))
        shown = items[self.bar_start:self.bar_start + 9]
        left = SCREEN_WIDTH / 2 - 9 * 22
        for i in range(9):
            rect = pygame.Rect(left + i * 44, SCREEN_HEIGHT - 52, 40, 40)
            chosen = i < len(shown) and shown[i] == holding
            self.panel(rect, PANEL_LIGHT if chosen else PANEL)
            if i < len(shown):
                self.screen.blit(self.art.icon(shown[i]), (rect.x + 7, rect.y + 5))
                self.text(str(g.items[shown[i]]), rect.right - 3, rect.bottom - 14, font=self.small, right=True)
            if chosen:
                pygame.draw.rect(self.screen, COLOURS["gold"], rect, 2, border_radius=7)
        hint = self.hint()
        self.text(hint, SCREEN_WIDTH / 2, SCREEN_HEIGHT - 66, "gold", self.small, center=True)

    def hint(self):
        g = self.game
        if any(not c.awake for c in g.wild) and g.best_charm():
            return "It's dizzy! Press Q to throw a charm!"
        thing = g.world.thing_at(g.facing_tile())
        if thing and is_crop(thing["kind"]):
            return "E: pick it!" if g.ripe(thing) else "E: water" if not thing["wet"] else "Watered. Sleep to grow."
        if thing and thing["kind"] != "soil":
            kind = thing["kind"]
            special = {"workbench": "E: craft", "furnace": "E: craft", "nest": "E: heal everyone", "bed": "E: sleep",
                       "planter": "E: pick berries", "shrine": "E: wake the guardian!", "star_gate": "E: enter the Star Gate",
                       "shop_door": "E: enter the Shop", "clinic_door": "E: enter the Seed House",
                       "elder_door": "E: visit the Elder", "arena_door": "E: enter the Battle Arena",
                       "cabin": "E: go home", "cave": "E: explore the dungeon", "chest": "E: open!",
                       "totem": "E: wake the dungeon boss!", "counter": "E: talk"}
            if kind not in special and ("hp" not in THINGS[kind] or not g.world.editable):
                return ""
            return special.get(kind, "SPACE: " + kind.replace("_", " "))
        holding = g.holding()
        if holding:
            info = ITEMS[holding]
            verb = "use" if "tool" in info else "plant" if "seed" in info else "place" if "place" in info else "eat" if "food" in info else "throw" if "charm" in info else "use"
            return "E: {} {}".format(verb, info["name"])
        return ""

    # ================================================================ menus
    def draw_menu(self, menu):
        g = self.game
        choices = menu["choices"]()
        index = menu["index"] = min(menu["index"], len(choices) - 1)
        if g.state == "play":
            self.shade.fill((10, 12, 24, 150))
            self.screen.blit(self.shade, (0, 0))
        side = menu["side"]
        if side == "story":
            self.draw_story(menu["title"], choices[0])
            return
        title_page = g.state == "title" and len(g.menus) == 1
        width = 360 if side is True else 520 if side == "help" else 480
        left = 80 if side is True else (SCREEN_WIDTH - width) // 2
        shown = 11
        rows = min(shown, len(choices))
        top = 330 if title_page else 110
        extra = 24 * len(HELP) + 10 if side == "help" else 0
        self.panel((left, top - 60 if menu["title"] else top - 12, width, extra + rows * 38 + (76 if menu["title"] else 22)))
        if menu["title"]:
            self.text(menu["title"], left + 18, top - 46, "gold", self.big)
        if side == "help":
            for i, (keys, what) in enumerate(HELP):
                self.text(keys, left + 18, top + 24 * i, "gold", self.small)
                self.text(what, left + (170 if keys else 18), top + 24 * i, font=self.small)
        start = max(0, min(index - shown // 2, len(choices) - shown))
        for row, i in enumerate(range(start, start + rows)):
            choice = choices[i]
            rect = pygame.Rect(left + 10, top + extra + row * 38, width - 20, 34)
            self.rows.append((i, rect))
            on = choice.get("on", True)
            if i == index:
                pygame.draw.rect(self.screen, PANEL_LIGHT, rect, border_radius=6)
                pygame.draw.rect(self.screen, COLOURS["gold"], rect, 2, border_radius=6)
            x = rect.x + 10
            if "icon" in choice:
                self.screen.blit(self.art.icon(choice["icon"]), (x, rect.y + 4))
                x += 34
            self.text(choice["label"], x, rect.y + 9, "white" if on else "dim")
            if choice.get("note"):
                self.text(choice["note"], rect.right - 10, rect.y + 11, "dim", self.small, right=True)
            if "bar" in choice:
                self.bar(x, rect.bottom - 7, 120, choice["bar"], self.health_colour(choice["bar"]), 3)
        if len(choices) > shown:
            self.text("{} / {}".format(index + 1, len(choices)), left + width - 18, top - 30, "dim", self.small, right=True)
        if side is True:
            self.draw_side(choices[index])
        if self.notice:
            self.text(self.notice, SCREEN_WIDTH / 2, SCREEN_HEIGHT - 28, "good", center=True)
        elif not title_page:
            self.text("Up / Down to choose, SPACE to pick, ESC to go back", SCREEN_WIDTH / 2, SCREEN_HEIGHT - 28, "dim",
                      self.small, center=True)

    def draw_story(self, title, page):
        """One page of the story, like a picture book."""
        self.panel((160, 90, 640, 450))
        self.text(title, SCREEN_WIDTH / 2, 125, "gold", self.big, center=True)
        y = 180
        if "species" in page:
            pic = self.art.portrait(page["species"], 140)
            pygame.draw.circle(self.screen, TYPE_COLOURS[CRITTERS[page["species"]]["type"]], (SCREEN_WIDTH // 2, y + 66), 84)
            self.screen.blit(pic, (SCREEN_WIDTH / 2 - 70, y - 4))
            y += 170
        for words in page["lines"]:
            for line in self.wrap(words, 580, self.font):
                self.text(line, 190, y)
                y += 25
        self.story_bottom = y
        self.text("SPACE: " + page["label"], SCREEN_WIDTH / 2, 516, "gold", center=True)
        self.rows.append((0, pygame.Rect(160, 90, 640, 450)))

    def draw_side(self, choice):
        """The page on the right that explains the chosen row."""
        rect = pygame.Rect(470, 50, 410, 494)
        self.panel(rect)
        y = rect.y + 20
        if "species" in choice:
            species = choice["species"]
            pic = self.art.portrait(species, 156)
            pygame.draw.circle(self.screen, TYPE_COLOURS[CRITTERS[species]["type"]] if not choice.get("hidden")
                               else PANEL_LIGHT, (rect.centerx, y + 80), 92)
            if choice.get("hidden"):                      # not met yet: only a dark shape
                pic = pic.copy()
                pic.fill((26, 28, 40), special_flags=pygame.BLEND_RGB_MIN)
            self.screen.blit(pic, (rect.centerx - 78, y + 2))
            y += 184
        elif "icon" in choice:
            self.screen.blit(self.art.icon(choice["icon"], 96), (rect.centerx - 48, y))
            y += 116
        for words in choice.get("lines", []):
            for line in self.wrap(words, rect.width - 40, self.font):
                self.text(line, rect.x + 20, y)
                y += 23

    # ================================================================ title and map
    def draw_title(self):
        t = self.game.time
        screen, art = self.screen, self.art
        for y in range(0, 440, 8):
            screen.fill((96 + y // 5, 176 + y // 9, 240), (0, y, SCREEN_WIDTH, 8))
        for r, colour in ((66, (190, 226, 226)), (56, (255, 236, 150)), (46, (255, 244, 186))):
            pygame.draw.circle(screen, colour, (780, 110), r)
        for i in range(5):
            x = (i * 260 + t * 14) % (SCREEN_WIDTH + 200) - 100
            for colour, up in (((206, 226, 242), 0), ((246, 251, 255), 5)):
                for dx, r in ((0, 26), (28, 34), (62, 24)):
                    pygame.draw.circle(screen, colour, (x + dx, 90 + i % 3 * 46 - up), r - up / 2)
        for colour, *hill in (((78, 150, 96), 380, 340, 900, 500), ((92, 168, 92), -260, 380, 900, 500), ((116, 188, 98), 200, 440, 1100, 500)):
            pygame.draw.ellipse(screen, tuple(min(255, c + 22) for c in colour), hill)
            pygame.draw.ellipse(screen, colour, (hill[0], hill[1] + 7, *hill[2:]))
        for kind, x, y in (("pine", 700, 372), ("pine", 742, 364), ("oak", 880, 364), ("oak", 70, 402), ("pine", 118, 396), ("elder_door", 806, 402),
                           ("oak", 16, 432), ("bush", 170, 426), ("rock", 690, 470), ("oak", 930, 484)):
            self.put(art.things[kind], x, y)
        parade = ["sproutle", "cindpup", "drizzlet", "zapkit", "bumbun", "flurrit"]
        for i, species in enumerate(parade):
            x, hop = 90 + i * 156, abs(math.sin(t * 3 + i)) * 14
            if len(self.game.menus) == 1 and 260 < x < 700:
                continue                                  # behind the menu
            self.put_shadow(x, 600, 80 - hop, 28)
            self.put(art.critter(species, 3.0, round(math.sin(t * 0.8 + i) * 2) % TURNS, int(t * 8) % FRAMES), x, 600 - hop)
        if len(self.game.menus) == 1:
            self.text("CRITTER ISLE", SCREEN_WIDTH / 2, 170, "white", self.huge, center=True)
            self.text("Catch.  Craft.  Build.  Explore.", SCREEN_WIDTH / 2, 240, "gold", self.big, center=True)

    def build_map(self):
        world = self.game.world
        picture = pygame.Surface((world.size, world.size))
        picture.fill((28, 32, 46))
        for y in range(world.size):
            for x in range(world.size):
                if not world.is_explored(x, y):
                    continue
                ground = world.ground[y][x]
                colour = {"water": (74, 142, 200), "lava": (220, 90, 40)}.get(ground) or LANDS[world.land[y][x]]["ground"]
                thing = world.thing_at((x, y))
                if thing and THINGS[thing["kind"]]["solid"]:
                    colour = tuple(c * 3 // 4 for c in colour)
                picture.set_at((x, y), colour)
        self.map_picture = pygame.transform.scale(picture, (600, 600))

    def draw_map(self):
        g = self.game
        self.screen.fill((20, 22, 34))
        left, top, zoom = 20, 20, 600 / g.world.size
        self.screen.blit(self.map_picture, (left, top))

        def spot(x, y, colour, size):
            pos = (int(left + x * zoom), int(top + y * zoom))
            pygame.draw.circle(self.screen, INK, pos, size + 2)
            pygame.draw.circle(self.screen, colour, pos, size)
            return pos
        if g.world.kind == "dungeon":
            spot(g.player.x / TILE, g.player.y / TILE, (255, 255, 255), 6)
            for name, colour in (("start", (150, 200, 250)), ("end", COLOURS["gold"])):
                if g.world.is_explored(*getattr(g.world, name)):
                    spot(*getattr(g.world, name), colour, 6)
            self.text("Dungeon Map", 650, 40, "gold", self.big)
            self.text("white: you    blue: way up", 650, 100, font=self.small)
            self.text("gold: way down, or the boss", 650, 124, font=self.small)
            self.text("Press any key", 650, 580, "dim", self.small)
            return
        for name, (x, y) in g.world.caves.items():
            spot(x, y, (90, 80, 96), 5)
        for land, (x, y) in g.world.shrines.items():
            done = land in g.gems
            pos = spot(x, y, COLOURS["good"] if done else (190, 130, 240), 7)
            self.text(LANDS[land]["name"], pos[0], pos[1] - 18, "good" if done else "white", self.small, center=True)
        spot(*g.world.star_gate, COLOURS["gold"], 7)
        home = g.home[1:] if g.home[0] == "island" else g.outside
        spot(home[0] / TILE, home[1] / TILE, (250, 150, 90), 5)
        if int(g.time * 3) % 2:
            spot(g.player.x / TILE, g.player.y / TILE, (255, 255, 255), 5)
        self.text("Island Map", 650, 40, "gold", self.big)
        for i, (colour, words) in enumerate([((255, 255, 255), "you"), ((250, 150, 90), "home"),
                                             ((190, 130, 240), "guardian shrine"), (COLOURS["good"], "gem won"),
                                             (COLOURS["gold"], "the Star Gate"), ((90, 80, 96), "dungeon")]):
            pygame.draw.circle(self.screen, colour, (660, 108 + i * 30), 7)
            self.text(words, 680, 100 + i * 30)
        self.text("Press any key", 650, 580, "dim", self.small)
