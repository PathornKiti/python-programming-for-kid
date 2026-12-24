"""How long is the adventure?   Run:  python games/critter_isle/how_long.py

A robot trainer plays REAL fights in every chapter (very fast, no window) and
measures how much XP it wins per hour. Then it's just maths:

    hours = XP you need / XP you win per hour  +  time for everything else

It is an ESTIMATE. The robot never gets lost, so we say people play at
HUMAN speed. Change XP_PER_LEVEL in settings.py, then run this again.
"""
import os
import random
import tempfile

os.environ["SDL_VIDEODRIVER"] = os.environ["SDL_AUDIODRIVER"] = "dummy"

import main  # noqa: E402,F401
import save_system  # noqa: E402

save_system.SAVE_FOLDER = tempfile.mkdtemp()

import settings  # noqa: E402

settings.MUSIC_VOLUME = settings.SOUND_VOLUME = 0       # ...and no ears
settings.AUTO_SKILLS = True                             # the robot has no mouse
from critters import CRITTERS  # noqa: E402
from fighters import Critter  # noqa: E402
from game import Game  # noqa: E402
from items import THINGS  # noqa: E402
from story import CHAPTERS  # noqa: E402
from world import distance  # noqa: E402

HUMAN = 0.55                # a person wins this much XP per hour, compared to the robot
MINUTES = {"caught": 5, "cleared": 25, "gem": 12, "won": 20, "made": 6, "placed": 4, "visited": 5, "got": 3}
WHERE = ["meadow", "forest", "desert", "mountain", "snow", "volcano", "volcano",
         "forest", "desert", "mountain", "snow", "volcano"]
DT = 1 / 30


def robot(g, land, level, minutes=8):
    """Fight for a while with three critters of this level. Returns XP per hour."""
    island = g.scenes["island"]
    x, y = island.center if land == "meadow" else island.shrines[land]
    kinds = ["sproutle", "zapkit", "drizzlet"]
    g.team, won = [], []
    for species in kinds:
        while "evolves" in CRITTERS[species] and level >= CRITTERS[species]["evolves"]["level"]:
            species = CRITTERS[species]["evolves"]["into"]
        g.team.append(Critter(species, level))
    g.give_xp = lambda critter, amount: won.append(amount) if critter is g.team[0] else None
    g.travel("island", *island.tile_center(x, y + 3))
    p, target, chase, lost = g.player, None, 0.0, 0.0
    camp = (p.x, p.y)
    for _ in range(int(minutes * 60 / DT)):
        g.menus, g.evolving, p.health, p.hunger, g.job = [], [], 100, 100, None
        if not any(c.awake for c in g.team):                # lost! Go home and walk back: 1 minute gone
            lost += 1
            g.heal_team()
            g.travel("island", *camp)
        if not g.in_fight() and all(c.awake for c in g.team):
            if target not in g.wild or not target.awake or chase > 12:
                if chase > 12 and target in g.wild:
                    g.wild.remove(target)                   # can't get there: forget it
                target = min((c for c in g.wild if c.awake and c.level <= level + 4
                              and distance(c.x, c.y, *camp) < 900), default=None,
                             key=lambda c: distance(p.x, p.y, c.x, c.y))
                chase = 0.0
            if target:
                chase += DT
                gap = distance(p.x, p.y, target.x, target.y)
                step = settings.PLAYER_SPEED * DT / max(gap, 1)
                old = (p.x, p.y)
                p.move(g.world, (target.x - p.x) * step, (target.y - p.y) * step, swim=True)
                if distance(p.x, p.y, *old) < 2:            # something in the way: chop it down
                    for dx, dy in ((14, 0), (-14, 0), (0, 14), (0, -14)):
                        tile = int((p.x + dx) // settings.TILE), int((p.y + dy) // settings.TILE)
                        thing = g.world.thing_at(tile)
                        if thing and "hp" in THINGS[thing["kind"]]:
                            g.world.break_thing(tile)
                if gap < 40:
                    g.make_angry(target)
        g.update(DT)
    return sum(won) * 60 / (minutes + lost)


def estimate(show=True):
    random.seed(1)
    islands = [Game() for _ in range(4)]                    # four different islands, to be fair
    for g in islands:
        g.new_game(1, "sproutle")
        g.check_story = g.check_quests = lambda: None       # the robot only fights
    level, before, total = settings.STARTER_LEVEL, {}, 0.0
    for number, land in enumerate(WHERE):
        chapter = CHAPTERS[number]
        goal = max(q["need"][2] for q in chapter["quests"] if q["need"][0] == "level")
        speed = 0
        for g in islands:
            g.chapter = number
            speed += robot(g, land, (level + goal) // 2) * HUMAN / len(islands)
        need = sum(settings.XP_PER_LEVEL * n * n for n in range(level, goal))
        # Jobs: about 10 minutes of fighting each, plus a prize of about 9 kills.
        jobs = [q["need"][2] for q in chapter["quests"] if q["need"][:2] == ("did", "job")]
        new_jobs = jobs[0] - before.get("job", 0) if jobs else 0
        prize = new_jobs * 9 * 4 * (level + goal) / 2
        fighting = max(need - prize, 0) / speed
        other = new_jobs * 3 / 60                           # walking, looking for things
        for q in chapter["quests"]:
            verb, what, amount = q["need"]
            if verb in MINUTES:
                key = verb if verb in ("caught", "cleared") else str(q["need"])
                new = max(0, amount - before.get(key, 0)) if verb in ("caught", "cleared") else 1
                before[key] = max(amount, before.get(key, 0)) if what == "any" else before.get(key, 0) + 1
                other += new * MINUTES[verb] / 60
        if jobs:
            before["job"] = jobs[0]
        hours = fighting + other
        total += hours
        if show:
            print("{:32s} level {:2d}-{:2d}  {:7.0f} XP/hour  {:5.1f} h fighting + {:4.1f} h other = {:5.1f} h".format(
                chapter["title"], level, goal, speed, fighting, other, hours))
        level = goal
    if show:
        print("The whole story: about {:.0f} hours ({:.0f} to {:.0f} if you are faster or slower).".format(
            total, total * 0.75, total * 1.3))
    return total


if __name__ == "__main__":
    estimate()
