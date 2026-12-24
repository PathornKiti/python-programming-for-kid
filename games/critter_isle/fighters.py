"""
fighters.py -- the BRAIN of every critter: walking, fighting and learning.
==========================================================================

Wild critters decide everything by themselves! About 60 times a second each
one asks simple questions:

    Am I hurt?            -> use Quick Nap, or Harden
    Is a move ready?      -> pick the one that will hurt most
    Is it close enough?   -> attack!   if not -> run closer
    Is a shot coming?     -> maybe dodge

YOUR critter is different: it waits for you to click one of its 4 skills. Until
you do, it only tackles, dodges, or runs away when it is badly hurt (see `obey`).

It's all if / elif / else (Lesson 5) and dictionaries (Lesson 14).
"""
import math
import random

import settings
from critters import (BOOST_POWER, CRITTERS, EFFECT_SECONDS, HEAL_PART, MASTERY_BONUS, MASTERY_USES,
                      MOVES, SHIELD_BLOCKS, STRONG)
from world import distance

DAMAGE = 0.09               # turn this up for faster fights
MAX_MOVES = 4               # a critter remembers its 4 newest moves
SHOOT_RANGE = 190
BURST_RANGE = 85

# How many times has each species evolved already?  (0, 1 or 2)
STAGE = {name: 0 for name in CRITTERS}
for _name, _info in CRITTERS.items():
    if "evolves" in _info:
        STAGE[_info["evolves"]["into"]] = STAGE[_name] + 1
STAGE["aurorix"] = STAGE["hushmaw"] = 2


def growth(level):
    """Everything about a critter gets 15% bigger each level."""
    return 1 + 0.15 * level


def type_bonus(attack_type, defend_type):
    if defend_type in STRONG[attack_type]:
        return 2.0
    if attack_type in STRONG[defend_type]:
        return 0.5
    return 1.0


class Walker:
    """Anything that walks and bumps into walls: you AND the critters."""
    HALF_W, HALF_H = 7, 4
    wild = False

    def __init__(self, x, y):
        self.x, self.y = x, y

    def _hits_wall(self, world, x, y, swim):
        return any(world.blocked_at(x + dx, y + dy, swim, self.wild)
                   for dx in (-self.HALF_W, self.HALF_W) for dy in (-self.HALF_H, self.HALF_H))

    def move(self, world, dx, dy, swim=False):
        """Walk, but slide along walls. Returns False if completely stuck."""
        # If we're somehow inside a wall already, let us walk out of it.
        stuck = self._hits_wall(world, self.x, self.y, swim)
        moved = False
        if dx and (stuck or not self._hits_wall(world, self.x + dx, self.y, swim)):
            self.x += dx
            moved = True
        if dy and (stuck or not self._hits_wall(world, self.x, self.y + dy, swim)):
            self.y += dy
            moved = True
        return moved

    @property
    def tile(self):
        return int(self.x // settings.TILE), int(self.y // settings.TILE)


class Critter(Walker):
    def __init__(self, species, level, x=0, y=0, wild=False):
        super().__init__(x, y)
        self.species = species
        self.level = level
        self.xp = 0
        self.uses = {}              # move -> how many times it was used
        self.wild = wild
        self.boss = False           # a guardian?
        self.guard = False          # a guardian, or one of its friends?
        self.angry = False          # a wild critter that wants to fight
        self.reset()
        self.hp = self.max_hp

    def reset(self):
        """Things that don't get saved."""
        self.order = None           # the skill you clicked
        self.rests = {}             # move -> seconds until it's ready again
        self.busy = random.uniform(0.2, 0.7)
        self.shield = self.boost = 0.0
        self.flash = self.lunge = 0.0
        self.dodge = (0, 0, 0.0)
        self.detour = (1, 0.0)      # which side to walk around a wall, and for how long
        self.dizzy = 0.0
        self.faint_time = 0.0
        self.trapped = False        # inside a charm right now
        self.stroll = (0, 0, 0.0)
        self.walk_time = random.uniform(0, 5)
        self.home = None

    # ------------------------------------------------------------ numbers
    @property
    def info(self):
        return CRITTERS[self.species]

    @property
    def name(self):
        return self.info["name"]

    @property
    def type(self):
        return self.info["type"]

    @property
    def max_hp(self):
        return int(self.info["hp"] * growth(self.level) * (settings.GUARDIAN_HEALTH if self.boss else 1))

    @property
    def awake(self):
        return self.hp > 0

    def moves(self):
        known = [move for level, move in sorted(self.info["moves"].items()) if level <= self.level]
        return known[-MAX_MOVES:]

    def skills(self):
        """The (up to) 4 skills on the buttons. Tackle isn't one: it does that by itself."""
        return [move for move in self.moves() if move != "tackle"]

    def stars(self, move):
        return sum(self.uses.get(move, 0) >= need for need in MASTERY_USES)

    def speed(self):
        return 70 + self.info["speed"] * 1.6

    def xp_needed(self):
        return settings.XP_PER_LEVEL * self.level * self.level

    def xp_worth(self):
        return int(4 * self.level * (1 + 0.5 * STAGE[self.species]) * (5 if self.boss else 1))

    def gain_xp(self, amount):
        """Returns a list of the good news (level ups and new moves)."""
        news = []
        self.xp += amount
        while self.xp >= self.xp_needed():
            self.xp -= self.xp_needed()
            before, old_max = self.moves(), self.max_hp
            self.level += 1
            if self.awake:
                self.hp += self.max_hp - old_max
            news.append("{} is now level {}!".format(self.name, self.level))
            news += ["{} learned {}!".format(self.name, MOVES[m]["name"])
                     for m in self.moves() if m not in before]
        return news

    def can_evolve(self):
        """None, or the "evolves" dictionary if the level is high enough."""
        evolves = self.info.get("evolves")
        return evolves if evolves and self.level >= evolves["level"] else None

    def evolve(self):
        part = self.hp / self.max_hp
        self.species = self.info["evolves"]["into"]
        self.hp = int(self.max_hp * part)

    def catch_chance(self, charm):
        """Hurt critters are easier to catch. Dizzy ones are easiest."""
        hurt = 1 - self.hp / self.max_hp
        chance = self.info["catch"] * charm * (0.25 + 0.75 * hurt)
        return max(0.02, min(0.97, chance))

    # ------------------------------------------------------------ fighting
    def damage_to(self, other, move, rng=random):
        info = MOVES[move]
        amount = info["power"] * DAMAGE * growth(self.level) * self.info["attack"] / other.info["defense"]
        amount *= type_bonus(info["type"], other.type) * (1 + MASTERY_BONUS * self.stars(move))
        if self.guard:
            amount *= settings.GUARDIAN_POWER
        if self.boost > 0:
            amount *= BOOST_POWER
        if other.shield > 0:
            amount *= SHIELD_BLOCKS
        return max(1, int(amount * rng.uniform(0.9, 1.1)))

    def damage_to_trainer(self, move):
        return MOVES[move]["power"] * 0.06 * (1 + 0.05 * self.level)

    def take_hit(self, amount):
        self.hp = max(0, self.hp - amount)
        self.flash = 0.15

    def tick(self, dt):
        for move in list(self.rests):
            self.rests[move] -= dt
            if self.rests[move] <= 0:
                del self.rests[move]
        self.busy = max(0, self.busy - dt)
        self.shield = max(0, self.shield - dt)
        self.boost = max(0, self.boost - dt)
        self.flash = max(0, self.flash - dt)
        self.lunge = max(0, self.lunge - dt)

    def step_to(self, world, x, y, speed, dt, swim=False, away=False):
        gap = distance(self.x, self.y, x, y)
        if gap < 1:
            return True
        step = min(speed * dt, gap) * (-1 if away else 1)
        self.walk_time += dt
        dx, dy = (x - self.x) / gap * step, (y - self.y) / gap * step
        side, left = self.detour
        if left > 0:                                        # walking around something
            self.detour = (side, left - dt)
            if self.move(world, -dy * side, dx * side, swim):
                return True
            self.detour = (-side, left - dt)                # a wall here too: try the other way
        old_x, old_y = self.x, self.y
        moved = self.move(world, dx, dy, swim)
        if not away and distance(old_x, old_y, self.x, self.y) < abs(step) * 0.3:
            self.detour = (random.choice((-1, 1)), 0.5)
        return moved

    def wander(self, world, dt):
        dx, dy, left = self.stroll
        if left <= 0:
            angle = random.uniform(0, math.tau)
            walking = random.random() < 0.6
            self.stroll = (math.cos(angle) * walking, math.sin(angle) * walking, random.uniform(0.8, 2.5))
            return
        self.stroll = (dx, dy, left - dt)
        if dx or dy:
            self.walk_time += dt
            if not self.move(world, dx * 30 * dt, dy * 30 * dt):
                self.stroll = (0, 0, 0)

    def choose_move(self, target):
        """Think!  Look at every move that's ready and pick a good one."""
        ready = [m for m in self.moves() if m not in self.rests]
        health = self.hp / self.max_hp
        for move in ready:
            does = MOVES[move].get("does")
            if does == "heal" and health < 0.45 and not self.boss:
                return move
            if does == "shield" and health < 0.7 and self.shield <= 0:
                return move
            if does == "boost" and self.boost <= 0 and getattr(target, "hp", 0) > 20:
                return move
        attacks = [m for m in ready if "power" in MOVES[m]]
        if not attacks:
            return None

        def score(move):
            bonus = type_bonus(MOVES[move]["type"], target.type) if isinstance(target, Critter) else 1
            return MOVES[move]["power"] * bonus * (1 + MASTERY_BONUS * self.stars(move))
        return max(attacks, key=score)

    def obey(self, game, gap):
        """What YOUR critter does: your order first, or else something simple."""
        if self.order and self.order not in self.rests:
            return self.order
        scared = self.hp / self.max_hp < settings.RUN_AWAY and game.time % 6 < 4       # brave again for 2 seconds
        if scared and gap < 150:
            return "run"
        return None if "tackle" in self.rests else "tackle"

    def fight(self, dt, game, target, swim=False):
        """One tiny slice of a fight against `target` (a critter or the trainer)."""
        dx, dy, left = self.dodge
        if left > 0:
            self.dodge = (dx, dy, left - dt)
            self.move(game.world, dx * 230 * dt, dy * 230 * dt, swim)
            return
        gap = distance(self.x, self.y, target.x, target.y)
        if self is game.team[0] and not settings.AUTO_SKILLS:
            move = self.obey(game, gap)
        else:
            move = self.choose_move(target)
        if move == "run":
            self.step_to(game.world, target.x, target.y, self.speed(), dt, swim, away=True)
            return
        if move is None:                                    # nothing ready: keep back a little
            if gap < 70:
                self.step_to(game.world, target.x, target.y, self.speed() * 0.6, dt, swim, away=True)
            return
        info = MOVES[move]
        reach = {"touch": 34 + (14 if self.boss or getattr(target, "boss", False) else 0),
                 "shoot": SHOOT_RANGE, "burst": BURST_RANGE - 15}.get(info.get("style"), 9999)
        if gap > reach:
            self.step_to(game.world, target.x, target.y, self.speed(), dt, swim)
        elif self.busy <= 0:
            self.use_move(game, move, target)

    def use_move(self, game, move, target):
        info = MOVES[move]
        self.rests[move] = info["rest"]
        if move == self.order:
            self.order = None
        self.busy = 0.6
        if not self.wild:
            before = self.stars(move)
            self.uses[move] = self.uses.get(move, 0) + 1
            if self.stars(move) > before:
                game.say("{}'s {} got stronger! (+{})".format(self.name, info["name"], self.stars(move)), "gold")
        does = info.get("does")
        if does:
            if does == "heal":
                self.hp = min(self.max_hp, self.hp + int(self.max_hp * HEAL_PART))
            elif does == "shield":
                self.shield = EFFECT_SECONDS
            else:
                self.boost = EFFECT_SECONDS
            game.show_move(self, move)
            return
        self.lunge = 0.2
        game.show_move(self, move)
        if info["style"] == "shoot":
            game.shoot(self, move, target)
        elif info["style"] == "burst":
            game.burst_ring(self, move)
            for enemy in game.enemies_of(self):
                if distance(self.x, self.y, enemy.x, enemy.y) < BURST_RANGE:
                    game.land_hit(self, enemy, move)
        else:
            game.land_hit(self, target, move)

    def maybe_dodge(self, shot):
        """Fast critters are better at jumping out of the way."""
        if not self.boss and self.busy < 0.5 and random.random() < 0.08 + self.info["speed"] * 0.004:
            side = random.choice((-1, 1))
            size = math.hypot(shot["vx"], shot["vy"]) or 1
            self.dodge = (-shot["vy"] / size * side, shot["vx"] / size * side, 0.22)

    # ------------------------------------------------------------ saving
    def to_dict(self):
        return {"species": self.species, "level": self.level, "xp": self.xp, "hp": self.hp,
                "uses": self.uses, "faint_time": self.faint_time}

    @classmethod
    def from_dict(cls, data):
        critter = cls(data["species"], data["level"])
        critter.xp, critter.uses = data["xp"], dict(data["uses"])
        critter.hp = min(data["hp"], critter.max_hp)
        critter.faint_time = data["faint_time"]
        return critter
