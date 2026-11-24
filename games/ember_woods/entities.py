"""
entities.py -- everything that MOVES: Ash and all the creatures.
=================================================================

`Player` and `Creature` are *classes* -- blueprints. `Creature("wolf",
x, y)` builds one wolf; build three and you get three wolves that each
remember their OWN position and health.

Every creature reads its numbers from the BESTIARY dictionary
(bestiary.py) and has a "behaviour" -- a little brain made of
if / elif / else (Lesson 5!) that runs 60 times a second.
"""
import math
import random

import settings
from bestiary import BESTIARY
from biomes import BIOMES
from recipes import BARE_HANDS, GEAR, GEAR_SLOTS, ITEMS


def distance(ax, ay, bx, by):
    return math.hypot(ax - bx, ay - by)


class Mover:
    """Shared code for anything that walks around the world."""

    HALF_W = 7      # half of the "feet box" used for bumping into things
    HALF_H = 4

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def _hits_wall(self, world, x, y):
        for cx in (x - self.HALF_W, x + self.HALF_W):
            for cy in (y - self.HALF_H, y + self.HALF_H):
                if world.blocked_at_pixel(cx, cy):
                    return True
        return False

    def move(self, world, dx, dy):
        """Move, but slide along walls instead of walking through them."""
        if dx and not self._hits_wall(world, self.x + dx, self.y):
            self.x += dx
        if dy and not self._hits_wall(world, self.x, self.y + dy):
            self.y += dy

    @property
    def tile(self):
        return int(self.x // settings.TILE), int(self.y // settings.TILE)


class Player(Mover):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.health = settings.PLAYER_MAX_HEALTH
        self.hunger = settings.PLAYER_MAX_HUNGER
        self.facing = "down"
        self.walk_time = 0.0
        self.moving = False
        self.in_mud = False
        self.hurt_flash = 0.0
        self.swing = 0.0                     # time until you can swing again
        self.inventory = {"log": 2}          # item name -> how many
        self.equipment = {}                  # slot name -> item, e.g. {"head": "fur_hat"}
        self.selected = 0                    # which hotbar slot is picked

    # ------------------------------------------------------------ the bag
    def slots(self):
        return list(self.inventory.items())

    def max_slots(self):
        return settings.INVENTORY_SLOTS + self.stat("slots")

    def selected_item(self):
        slots = self.slots()
        if 0 <= self.selected < len(slots):
            return slots[self.selected][0]
        return None

    def count(self, item):
        return self.inventory.get(item, 0)

    def owns(self, item):
        return self.count(item) > 0 or item in self.equipment.values()

    def has_room_for(self, item):
        return item in self.inventory or len(self.inventory) < self.max_slots()

    def add(self, item, amount=1):
        if not self.has_room_for(item):
            return False
        self.inventory[item] = self.inventory.get(item, 0) + amount
        return True

    def remove(self, item, amount=1):
        self.inventory[item] -= amount
        if self.inventory[item] <= 0:
            del self.inventory[item]
            self.selected = min(self.selected, max(0, len(self.inventory) - 1))

    def can_afford(self, cost):
        return all(self.count(item) >= amount for item, amount in cost.items())

    def pay(self, cost):
        for item, amount in cost.items():
            self.remove(item, amount)

    # ------------------------------------------------------------ gear
    def stat(self, name):
        """Add up one bonus (like "armor") from everything you're wearing."""
        total = 0
        for item in self.equipment.values():
            total += GEAR[item].get(name, 0)
        return total

    def hit_power(self):
        weapon = self.equipment.get("weapon")
        return GEAR[weapon]["hit"] if weapon else BARE_HANDS["hit"]

    def chop_power(self):
        tool = self.equipment.get("tool")
        return GEAR[tool]["chop"] if tool else BARE_HANDS["chop"]

    def equip(self, item):
        """Put on a piece of gear from the bag. Whatever was in that slot
        goes back in the bag. Returns a message to show."""
        slot = GEAR[item]["slot"]
        old = self.equipment.get(slot)
        backup = (dict(self.inventory), dict(self.equipment))
        self.remove(item)
        self.equipment[slot] = item
        fits = (old is None or self.add(old)) and len(self.inventory) <= self.max_slots()
        if not fits:                         # undo the swap -- the bag is too full
            self.inventory, self.equipment = backup
            return "No room in your bag to swap that!"
        return "Equipped {}.".format(ITEMS[item]["name"])

    def unequip(self, slot):
        item = self.equipment[slot]
        bag_after = self.max_slots() - GEAR[item].get("slots", 0)
        needs_new_slot = item not in self.inventory
        if len(self.inventory) + needs_new_slot > bag_after:
            return "No room in your bag to take that off!"
        del self.equipment[slot]
        self.add(item)
        return "Took off {}.".format(ITEMS[item]["name"])

    def take_damage(self, amount):
        armor = min(0.75, self.stat("armor") * settings.ARMOR_PER_POINT)
        self.health -= amount * (1 - armor)
        self.hurt_flash = 0.3

    # ------------------------------------------------------------ eating
    def eat_selected(self):
        item = self.selected_item()
        if item is None or (ITEMS[item]["food"] == 0 and ITEMS[item]["heal"] == 0):
            return None
        self.hunger = min(settings.PLAYER_MAX_HUNGER, self.hunger + ITEMS[item]["food"])
        self.health = min(settings.PLAYER_MAX_HEALTH, self.health + ITEMS[item]["heal"])
        self.remove(item)
        return item

    def speed(self):
        speed = settings.PLAYER_SPEED + self.stat("speed")
        if self.in_mud and not self.stat("mud_proof"):
            speed *= settings.MUD_SLOW
        return speed

    def update(self, dt, keys_down, world):
        self.in_mud = BIOMES[world.biome_at_pixel(self.x, self.y)]["mud"]
        dx = dy = 0
        if keys_down["left"]:
            dx -= 1
        if keys_down["right"]:
            dx += 1
        if keys_down["up"]:
            dy -= 1
        if keys_down["down"]:
            dy += 1
        self.moving = bool(dx or dy)
        if self.moving:
            if dx and dy:                       # walking diagonally shouldn't be faster
                dx, dy = dx * 0.7071, dy * 0.7071
            if abs(dx) > abs(dy):
                self.facing = "right" if dx > 0 else "left"
            else:
                self.facing = "down" if dy > 0 else "up"
            step = self.speed() * dt
            self.move(world, dx * step, dy * step)
            self.walk_time += dt

        self.swing = max(0.0, self.swing - dt)
        self.hurt_flash = max(0.0, self.hurt_flash - dt)

        # Hunger always goes down. Empty tummy hurts; full tummy heals.
        self.hunger = max(0.0, self.hunger - settings.HUNGER_PER_SECOND * dt)
        if self.hunger <= 0:
            self.health -= settings.STARVING_DAMAGE * dt
        elif self.hunger > 60:
            self.health = min(settings.PLAYER_MAX_HEALTH, self.health + settings.REGEN_PER_SECOND * dt)

    def facing_vector(self):
        return {"down": (0, 1), "up": (0, -1), "left": (-1, 0), "right": (1, 0)}[self.facing]

    def facing_point(self, reach=26):
        fx, fy = self.facing_vector()
        return self.x + fx * reach, self.y + fy * reach - 6

    def to_dict(self):
        return {"x": self.x, "y": self.y, "health": self.health, "hunger": self.hunger,
                "facing": self.facing, "inventory": self.inventory, "equipment": self.equipment,
                "selected": self.selected}

    def load_dict(self, data):
        self.x, self.y = data["x"], data["y"]
        self.health, self.hunger = data["health"], data["hunger"]
        self.facing = data.get("facing", "down")
        self.inventory = dict(data["inventory"])
        self.equipment = dict(data.get("equipment", {}))
        self.selected = data.get("selected", 0)


class Creature(Mover):
    def __init__(self, kind, x, y):
        super().__init__(x, y)
        self.kind = kind
        self.info = BESTIARY[kind]           # this creature's dictionary from bestiary.py
        self.hp = self.info["hp"]
        self.behaviour = self.info["behaviour"]
        self.flash = 0.0
        self.attack_cooldown = 0.0
        self.angry = 0.0                     # "defensive" creatures stay angry for a while
        self.fade = 0.0                      # wisps fade away in light
        self.bob = random.uniform(0, 6)
        self.wander_angle = random.uniform(0, math.tau)
        self.wander_timer = 0.0
        self.face_right = True
        self.gone = False                    # True = remove me from the world
        self.guard_pos = None                # guards stay near a scout's cage

    # ------------------------------------------------------------ moving
    def move(self, world, dx, dy):
        if self.behaviour == "gloom":        # wisps float through trees
            self.x += dx
            self.y += dy
        else:
            super().move(world, dx, dy)

    def step_towards(self, world, tx, ty, speed, dt, away=False):
        d = distance(self.x, self.y, tx, ty) or 1
        dx, dy = (tx - self.x) / d, (ty - self.y) / d
        if away:
            dx, dy = -dx, -dy
        self.face_right = dx > 0
        self.move(world, dx * speed * dt, dy * speed * dt)

    def wander(self, world, dt):
        self.wander_timer -= dt
        if self.wander_timer <= 0:
            self.wander_angle = random.uniform(0, math.tau)
            self.wander_timer = random.uniform(1.0, 3.0)
        speed = self.info["speed"] * 0.35
        dx = math.cos(self.wander_angle) * speed * dt
        dy = math.sin(self.wander_angle) * speed * dt
        self.face_right = dx > 0
        self.move(world, dx, dy)

    def bite(self, game, reach=24):
        p = game.player
        if distance(self.x, self.y, p.x, p.y) < reach and self.attack_cooldown == 0:
            p.take_damage(self.info["damage"])
            self.attack_cooldown = 1.0
            game.say("A {} hurt you!".format(self.info["name"]), (255, 120, 120))

    # ------------------------------------------------------------ getting hit
    def take_hit(self, damage):
        """Returns True if this hit knocked it out."""
        if self.behaviour == "gloom":
            return False                     # swords and axes pass right through!
        self.hp -= damage
        self.flash = 0.15
        self.angry = 8.0
        return self.hp <= 0

    # ------------------------------------------------------------ the brains
    def update(self, dt, game):
        self.flash = max(0.0, self.flash - dt)
        self.attack_cooldown = max(0.0, self.attack_cooldown - dt)
        self.angry = max(0.0, self.angry - dt)
        self.bob += dt * 3
        if self.guard_pos:
            self.guard(dt, game)
        elif self.behaviour == "skittish":
            self.skittish(dt, game)
        elif self.behaviour == "defensive":
            self.defensive(dt, game)
        elif self.behaviour == "hunter":
            self.hunter(dt, game)
        elif self.behaviour == "gloom":
            self.gloom(dt, game)

    def skittish(self, dt, game):
        p = game.player
        if distance(self.x, self.y, p.x, p.y) < 90:      # too close -- run away!
            self.step_towards(game.world, p.x, p.y, self.info["speed"], dt, away=True)
        else:
            self.wander(game.world, dt)

    def defensive(self, dt, game):
        p = game.player
        if self.angry > 0:                                # you hit me! charge!
            self.step_towards(game.world, p.x, p.y, self.info["speed"], dt)
            self.bite(game)
        else:
            self.wander(game.world, dt)

    def hunter(self, dt, game):
        p = game.player
        fx, fy = game.world.fire_pos
        fire_light = game.fire_radius()
        me_to_fire = distance(self.x, self.y, fx, fy)

        if game.is_day():
            # The sun is up: hunters run back into the deep forest.
            self.step_towards(game.world, fx, fy, self.info["speed"], dt, away=True)
        elif me_to_fire < fire_light - 10:
            # Hunters are scared of the campfire light!
            self.step_towards(game.world, fx, fy, self.info["speed"] * 1.2, dt, away=True)
        elif distance(p.x, p.y, fx, fy) < fire_light - 10:
            # You're safe in the light -- they just prowl around the edge.
            self.wander(game.world, dt)
        else:
            self.step_towards(game.world, p.x, p.y, self.info["speed"], dt)
            self.bite(game)

    def guard(self, dt, game):
        """Guards protect a scout's cage, day AND night."""
        p = game.player
        gx, gy = self.guard_pos
        if distance(p.x, p.y, gx, gy) < 260:              # you came too close!
            self.step_towards(game.world, p.x, p.y, self.info["speed"], dt)
            self.bite(game)
        elif distance(self.x, self.y, gx, gy) > 50:       # go back to the cage
            self.step_towards(game.world, gx, gy, self.info["speed"] * 0.6, dt)
        else:
            self.wander(game.world, dt)

    def gloom(self, dt, game):
        p = game.player
        if game.is_day():
            self.fade += dt
        elif game.light_at(self.x, self.y):
            self.fade += dt * 0.8
            self.step_towards(game.world, p.x, p.y, self.info["speed"] * 0.6, dt, away=True)
        else:
            self.fade = max(0.0, self.fade - dt * 0.3)
            self.step_towards(game.world, p.x, p.y, self.info["speed"], dt)
            if distance(self.x, self.y, p.x, p.y) < 22 and self.attack_cooldown == 0:
                p.take_damage(self.info["damage"])
                self.attack_cooldown = 1.5
                game.say("A gloom wisp chilled you! Find some light!", (190, 160, 255))
        if self.fade >= 1.0:
            self.gone = True
            if not game.is_day():
                for item, amount in self.info["drops"].items():
                    for _ in range(amount):
                        game.drop_item(item, self.x, self.y)
                game.say("The wisp faded and left something behind.", (190, 160, 255))
