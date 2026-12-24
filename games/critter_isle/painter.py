"""
painter.py -- draws everything you see. It never changes the game itself.
"""
import math

import pygame

import settings
from art import ArtBox
from critters import CRITTERS, TYPE_COLOURS
from farm import CROPS, is_crop
from fighters import BURST_RANGE, STAGE
from items import ITEMS, THINGS
from lands import AROUND, LANDS
from lighting import Lighting
from scenery import Scenery
from settings import SCREEN_HEIGHT, SCREEN_WIDTH, TILE
from story import CHAPTERS, QUESTS

COLOURS = {"white": (246, 242, 232), "dim": (176, 170, 164), "good": (146, 232, 136),
           "bad": (246, 122, 108), "gold": (255, 214, 96)}
PANEL = (40, 46, 62)
PANEL_LIGHT = (66, 78, 106)
EDGE = (110, 132, 176)
INK = (20, 20, 30)

HELP = [
    ("WASD / arrows", "walk"),
    ("SPACE / left mouse", "chop, mine, and bonk wild critters"),
    ("E / right mouse", "use what's in front of you, or what you hold"),
    ("Q", "throw a charm to catch a critter"),
    ("1-9 / mouse wheel", "choose what you hold"),
    ("C  B  T  K  M", "craft, bag, team, critter book, map"),
    ("J", "jobs: the fastest way to grow strong"),
    ("Hoe, seeds, can", "farm: dig, plant, water, sleep, pick"),
    ("ESC / F5", "pause / save"),
    ("", ""),
    ("", "Your critters fight all by themselves! Bonk a wild critter to"),
    ("", "start. When it gets dizzy, throw a charm. Strong types do double"),
    ("", "damage (gold numbers). In trouble? Run away, or hide behind walls."),
]


class Painter:
    def __init__(self, game):
        self.game = game
        self.screen = game.screen
        self.font = pygame.font.Font(None, 24)
        self.small = pygame.font.Font(None, 19)
        self.big = pygame.font.Font(None, 42)
        self.huge = pygame.font.Font(None, 100)
        self.art = ArtBox(LANDS, ITEMS)
        self.scenery = Scenery()
        self.lighting = Lighting((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        self.shadow = pygame.Surface((26, 9), pygame.SRCALPHA)
        pygame.draw.ellipse(self.shadow, (0, 0, 0, 70), self.shadow.get_rect())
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
            if not g.menus:
                self.draw_hud()
        self.rows = []
        if g.menus:
            self.draw_menu(g.menus[-1])

    # ================================================================ the world
    def draw_world(self):
        g, art, world, screen = self.game, self.art, self.game.world, self.screen
        cam_x, cam_y = self.camera()
        first_x, first_y = max(0, cam_x // TILE), max(0, cam_y // TILE)
        screen.fill((24, 22, 32))
        last_x = min(world.size, (cam_x + SCREEN_WIDTH) // TILE + 1)
        last_y = min(world.size, (cam_y + SCREEN_HEIGHT) // TILE + 1)
        wave = int(g.time * 2)
        standing = []                       # things to draw, sorted by their feet
        for ty in range(first_y, last_y):
            for tx in range(first_x, last_x):
                ground = world.ground[ty][tx]
                if ground == "void":
                    continue
                if ground == "path":
                    img = art.path[(tx * 7 + ty * 13) % 3]
                elif ground == "land":
                    img = art.ground[world.land[ty][tx]][(tx * 5 + ty * 11 + tx * ty) % 4]
                else:
                    img = (art.water if ground == "water" else art.lava)[(wave + tx + ty) % 4]
                screen.blit(img, (tx * TILE - cam_x, ty * TILE - cam_y))
        for ty in range(first_y, last_y):                   # after all the tiles, so edges overlap
            for tx in range(first_x, last_x):
                if world.ground[ty][tx] != "void":
                    self.scenery.ground_detail(screen, world, tx, ty, tx * TILE - cam_x, ty * TILE - cam_y, g.time)
        for ty in range(first_y, min(world.size, last_y + 3)):
            for tx in range(max(0, first_x - 2), min(world.size, last_x + 2)):
                obj = world.objects.get((tx, ty))
                if obj is None or obj["kind"] == "wall_part":
                    continue
                if obj["kind"] == "soil" or is_crop(obj["kind"]):
                    at = (tx * TILE - cam_x, ty * TILE - cam_y)
                    screen.blit(art.farm["wet_soil" if obj["wet"] else "soil"], at)
                    if obj["kind"] != "soil":
                        crop = obj["kind"][:-5]
                        step = 2 if obj["age"] >= CROPS[crop]["days"] else min(obj["age"], 1)
                        screen.blit(art.farm[crop, step], at)
                elif obj["kind"] in art.FLAT:   # flat things lie under everyone
                    screen.blit(art.things[obj["kind"]], (tx * TILE - cam_x, ty * TILE - cam_y))
                else:
                    standing.append(((ty + 1) * TILE - (6 if not THINGS[obj["kind"]]["solid"] else 0), "thing", (tx, ty), obj))
        if not g.menus:
            pos = g.facing_tile()
            pygame.draw.rect(screen, (255, 255, 255), (pos[0] * TILE - cam_x, pos[1] * TILE - cam_y, TILE, TILE), 1,
                             border_radius=4)
        standing += [(c.y, "critter", None, c) for c in g.wild + g.squad()]
        standing.append((g.player.y, "player", None, g.player))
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
            pygame.draw.circle(screen, colour, (int(x - cam_x), int(y - cam_y - 8)), int(radius), 2 + int(8 * fade))
        for shot in g.shots:
            x, y = int(shot["x"] - cam_x), int(shot["y"] - cam_y)
            pygame.draw.circle(screen, INK, (x, y), 7)
            pygame.draw.circle(screen, shot["colour"], (x, y), 5)
            pygame.draw.circle(screen, (255, 255, 255), (x - 1, y - 2), 2)
        for throw in g.throws:
            screen.blit(art.icons[throw["charm"]], (throw["x"] - cam_x - 12, throw["y"] - cam_y - 12))
        for x, y, _, _, _, colour in g.particles:
            screen.fill(colour, (x - cam_x, y - cam_y, 4, 4))

        self.scenery.air(screen, g, cam_x, cam_y)
        p = g.player
        lights = []
        for tx, ty in world.lights:
            x, y = world.tile_center(tx, ty)
            radius = THINGS[world.objects[tx, ty]["kind"]]["light"]
            if -radius < x - cam_x < SCREEN_WIDTH + radius and -radius < y - cam_y < SCREEN_HEIGHT + radius:
                lights.append((x - cam_x, y - cam_y, radius + math.sin(g.time * 8 + tx) * 3))
        lights.append((p.x - cam_x, p.y - cam_y - 10, 190 if g.helper() == "fire" else 80))
        self.lighting.draw(screen, g.darkness(), lights)

        for words, x, y, life, colour in g.floaters:
            self.text(words, x - cam_x, y - cam_y, colour, self.small, center=True, alpha=min(1, life * 2))

    def draw_thing(self, pos, obj, cam_x, cam_y):
        kind = obj["kind"]
        tx, ty = pos
        if "regrow" in obj:
            img = self.art.regrowing.get(kind)
            if img is None:
                return
        elif kind == "planter" and obj["ripe_in"] > 0:
            img = self.art.empty_planter
        else:
            img = self.art.things["person " + obj["who"] if kind == "person" else kind]
        x = tx * TILE - cam_x + (TILE - img.get_width()) // 2
        y = (ty + 1) * TILE - cam_y - img.get_height()
        digging = self.game.digging.get(pos)
        if digging and self.game.player.swing > 0:
            x += int(math.sin(self.game.time * 70) * 2)
        if "regrow" not in obj and kind in ("oak", "pine", "snow_pine", "palm", "burnt_tree", "bush", "rock", "cactus"):
            self.screen.blit(self.scenery.shadow, (tx * TILE - cam_x - 1, (ty + 1) * TILE - cam_y - 10))
        self.screen.blit(img, (x, y))
        if kind == "star_gate" and len(self.game.gems) == len(AROUND):
            glow = 40 + int(20 * math.sin(self.game.time * 4))
            pygame.draw.circle(self.screen, (170 + glow, 130 + glow, 220), (tx * TILE - cam_x + 16, y + 44), 24)
        if kind == "shrine" and obj["land"] in self.game.gems:
            self.text("done", tx * TILE - cam_x + 16, y - 8, "good", self.small, center=True)
        if digging:
            self.bar(tx * TILE - cam_x + 4, (ty + 1) * TILE - cam_y + 2, 24, digging / THINGS[kind]["hp"], (240, 220, 140), 3)

    def draw_critter(self, c, cam_x, cam_y):
        g, screen = self.game, self.screen
        if not c.wild and not c.awake:
            return
        x, y = c.x - cam_x, c.y - cam_y
        if c.trapped:                       # wobbling inside a charm
            trap = next((t for t in g.traps if t["critter"] is c), None)
            icon = self.art.icons[trap["charm"] if trap else "charm"]
            icon = pygame.transform.rotate(icon, math.sin(g.time * 14) * 22)
            screen.blit(self.shadow, (x - 13, y - 4))
            screen.blit(icon, icon.get_rect(center=(x, y - 10)))
            return
        scale = 2 + (STAGE[c.species] == 2) + (2 if c.boss else 0)
        img = self.art.critter(c.species, scale)
        w, h = img.get_size()
        hop = abs(math.sin(c.walk_time * 10)) * 4
        if c.lunge > 0:
            hop += 6
        if c.type == "shadow":
            hop += 6 + math.sin(g.time * 5 + c.x) * 3
        screen.blit(pygame.transform.scale(self.shadow, (w - 4, 9)), (x - w / 2 + 2, y - 5))
        if c.flash > 0:
            img = img.copy()
            img.fill((130, 130, 130), special_flags=pygame.BLEND_RGB_ADD)
        if not c.awake:                     # dizzy: lying down with stars around
            img = pygame.transform.rotate(img, 90)
        top = y - img.get_height() + 3 - hop
        screen.blit(img, (x - img.get_width() / 2, top))
        if c.shield > 0:
            pygame.draw.circle(screen, (150, 210, 255), (int(x), int(y - h / 2)), h // 2 + 6, 2)
        if c.boost > 0:
            for i in range(3):
                screen.fill((255, 190, 70), (x - 14 + i * 12, top - 4 - (g.time * 40 + i * 9) % 14, 4, 6))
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
                self.text("catch {}%".format(chance), x, y + 12, "gold" if chance >= 50 else "dim", self.small, center=True)
        elif not c.wild and (g.in_fight() or c.hp < c.max_hp):
            self.bar(x - 14, top - 7, 28, c.hp / c.max_hp, self.health_colour(c.hp / c.max_hp), 4)

    def draw_player(self, cam_x, cam_y):
        g, p = self.game, self.game.player
        wearing = {}
        if g.count("warm_coat"):
            wearing["body"] = "warm_coat"
        if g.count("iron_armor"):
            wearing["body"] = "iron_armor"
        if g.count("lava_boots"):
            wearing["feet"] = "swift_boots"
        frame = int(p.walk_time * 8) % 2 if p.moving else 0
        img = self.art.trainer(p.facing, frame, wearing)
        if p.hurt > 0:
            img = img.copy()
            img.fill((130, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
        x, y = p.x - cam_x, p.y - cam_y
        tx, ty = p.tile
        swimming = g.world.ground[ty][tx] == "water" and not g.world.thing_at((tx, ty))
        if swimming:
            self.screen.blit(img, (x - 16, y - 20), (0, 0, 32, 20))
            pygame.draw.ellipse(self.screen, (170, 214, 240), (x - 15, y - 4, 30, 8), 2)
        else:
            self.screen.blit(self.shadow, (x - 13, y - 4))
            self.screen.blit(img, (x - img.get_width() / 2, y - img.get_height() + 4 - 2 * frame))
        if p.swing > 0.08:
            picks = [i for i in g.items if "tier" in ITEMS[i]]
            if picks:
                icon = self.art.icons[max(picks, key=lambda i: ITEMS[i]["tier"])]
                dx, dy = {"down": (0, 8), "up": (0, -34), "left": (-22, -14), "right": (22, -14)}[p.facing]
                icon = pygame.transform.rotate(icon, p.swing * 200 * (1 if p.facing == "left" else -1))
                self.screen.blit(icon, icon.get_rect(center=(x + dx, y + dy)))

    # ================================================================ the information on top
    def draw_hud(self):
        g, p = self.game, self.game.player
        self.panel((12, 12, 190, 74))
        self.screen.blit(self.art.small["heart"], (18, 16))
        self.bar(48, 23, 142, p.health / settings.MAX_HEALTH, (226, 84, 84), 10)
        self.screen.blit(self.art.small["food"], (18, 38))
        self.bar(48, 45, 142, p.hunger / settings.MAX_HUNGER, (236, 172, 72), 10)
        self.text("{} {}".format("Night" if g.night else "Day", g.day), 48, 63, "white", self.small)
        self.text(("Voices {}/{}" if "star" in g.gems else "Gems {}/{}").format(
            sum(("echo " + a if "star" in g.gems else a) in g.gems for a in AROUND), len(AROUND)), 192, 63, "gold", self.small, right=True)
        self.screen.blit(self.art.icons["coin"], (210, 14))
        self.text(str(g.count("coin")), 238, 20, "gold")

        for i, c in enumerate(g.squad()):               # your squad, down the left side
            y = 100 + i * 50
            self.panel((12, y, 190, 42))
            self.screen.blit(self.art.critter(c.species, 2), (16, y + 4))
            self.text("{}  Lv{}".format(c.name, c.level), 54, y + 4, "white" if c.awake else "dim", self.small)
            if c.awake:
                self.bar(54, y + 21, 140, c.hp / c.max_hp, self.health_colour(c.hp / c.max_hp), 6)
                self.bar(54, y + 32, 140, c.xp / c.xp_needed(), (110, 170, 250), 3)
            else:
                self.text("wakes up in {}s".format(int(c.faint_time) + 1), 54, y + 22, "bad", self.small)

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
            self.text(words, 16, SCREEN_HEIGHT - 92 - i * 19, colour, self.small, alpha=min(1, life))
        self.draw_hotbar()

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
                self.screen.blit(self.art.icons[shown[i]], (rect.x + 8, rect.y + 6))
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
                self.screen.blit(self.art.icons[choice["icon"]], (x, rect.y + 5))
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
            pic = self.art.critter(page["species"], 9)
            pygame.draw.circle(self.screen, TYPE_COLOURS[CRITTERS[page["species"]]["type"]], (SCREEN_WIDTH // 2, y + 66), 84)
            self.screen.blit(pic, (SCREEN_WIDTH / 2 - 72, y - 6))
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
            pic = self.art.critter(species, 10)
            pygame.draw.circle(self.screen, TYPE_COLOURS[CRITTERS[species]["type"]] if not choice.get("hidden")
                               else PANEL_LIGHT, (rect.centerx, y + 80), 92)
            if choice.get("hidden"):                      # not met yet: only a dark shape
                pic = pic.copy()
                pic.fill((26, 28, 40), special_flags=pygame.BLEND_RGB_MIN)
            self.screen.blit(pic, (rect.centerx - 80, y))
            y += 184
        elif "icon" in choice:
            self.screen.blit(pygame.transform.scale(self.art.icons[choice["icon"]], (96, 96)), (rect.centerx - 48, y))
            y += 116
        for words in choice.get("lines", []):
            for line in self.wrap(words, rect.width - 40, self.font):
                self.text(line, rect.x + 20, y)
                y += 23

    # ================================================================ title and map
    def draw_title(self):
        t = self.game.time
        self.screen.fill((116, 196, 236))
        pygame.draw.circle(self.screen, (255, 236, 150), (780, 110), 52)
        for i in range(5):
            x = (i * 260 + t * 14) % (SCREEN_WIDTH + 200) - 100
            for dx, r in ((0, 26), (28, 34), (62, 24)):
                pygame.draw.circle(self.screen, (240, 248, 252), (int(x + dx), 90 + i % 3 * 46), r)
        pygame.draw.ellipse(self.screen, (98, 172, 92), (-200, 420, 800, 500))
        pygame.draw.ellipse(self.screen, (116, 188, 98), (300, 440, 1000, 500))
        parade = ["sproutle", "cindpup", "drizzlet", "zapkit", "bumbun", "flurrit"]
        for i, species in enumerate(parade):
            x = 60 + i * 158
            hop = abs(math.sin(t * 3 + i)) * 14
            if len(self.game.menus) == 1 and 230 < x < 640:
                continue                                  # behind the menu
            self.screen.blit(self.art.critter(species, 5), (x, 520 - hop))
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
