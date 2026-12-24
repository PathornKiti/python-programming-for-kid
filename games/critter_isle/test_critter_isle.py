"""Self-check for Critter Isle.  Run:  python games/critter_isle/test_critter_isle.py

Plays the game with no window: rules, saving, catching, and a clumsy robot
that mashes random keys to make sure nothing crashes.
"""
import os
import random
import tempfile

os.environ["SDL_VIDEODRIVER"] = os.environ["SDL_AUDIODRIVER"] = "dummy"

import main  # noqa: E402,F401  (sets up the import paths)
import pygame  # noqa: E402
import save_system  # noqa: E402

save_system.SAVE_FOLDER = tempfile.mkdtemp()        # never touch real saves

import models  # noqa: E402
import sound  # noqa: E402
import settings  # noqa: E402
from art import CRITTER_COLOURS, LOOKS  # noqa: E402
from critters import CRITTERS, HELPERS, MOVES, STARTERS, STRONG  # noqa: E402
from families import EXTRA, FAMILIES  # noqa: E402
from fighters import Critter  # noqa: E402
from game import Game  # noqa: E402
from items import ITEMS, RECIPES, THINGS  # noqa: E402
from lands import AROUND, DUNGEONS, LANDS  # noqa: E402
from scenes import make_scene  # noqa: E402
from story import CHAPTERS, ECHOES, LAST_BOSS, QUESTS, TALES  # noqa: E402
from world import World  # noqa: E402

DT = 1 / 30


def check_data():
    for name, c in CRITTERS.items():
        body, top, side, mark, age = LOOKS[name]
        assert body in models.BODIES and side in models.SIDES and mark in models.MARKS and age in (0, 1, 2), name
        assert all(part in models.TOPS for part in top.split("+")), name
        assert len(CRITTER_COLOURS[name]) == 5 and c["type"] in STRONG and c["type"] in HELPERS, name
        assert all(m in MOVES for m in c["moves"].values()) and 1 in c["moves"], name
        assert all(land in LANDS for land in c["lands"]), name
        if "evolves" in c:
            assert c["evolves"]["into"] in CRITTERS and c["evolves"].get("needs", "wood") in ITEMS
    for item, r in RECIPES.items():
        assert item in ITEMS and all(i in ITEMS for i in r["cost"]), item
    for kind, t in THINGS.items():
        assert all(i in ITEMS for i in t.get("drops", {})), kind
    for d in DUNGEONS.values():
        assert all(s in CRITTERS for s in d["critters"] + [d["boss"]["species"]] + d["boss"]["friends"])
        assert all(i in ITEMS for i in list(d["treasure"]) + [row[0] for row in d["loot"]])
    # Every critter can be found: in the wild, in dungeons, by evolving, or in the story.
    found = {s for s, c in CRITTERS.items() if c["lands"]} | set(STARTERS) | {"aurorix", "hushmaw"}
    found |= {s for d in DUNGEONS.values() for s in d["critters"]}
    for _ in range(3):
        found |= {CRITTERS[s]["evolves"]["into"] for s in found if "evolves" in CRITTERS[s]}
    assert found == set(CRITTERS), set(CRITTERS) - found
    for boss in list(ECHOES.values()) + [LAST_BOSS]:
        assert all(s in CRITTERS for s in [boss["species"]] + boss["friends"])
    for chapter in CHAPTERS:
        assert all(s is None or s in CRITTERS for s, _ in chapter["pages"])
    assert all(s in CRITTERS for _, s, _ in TALES)
    assert all(s is None or s in CRITTERS for q in QUESTS for s, _ in q["after"])
    assert len(CRITTERS) == 23 + 3 * len(FAMILIES) + len(EXTRA) + 1          # no name used twice
    for q in QUESTS:
        assert all(i in ITEMS for i in q["gift"]), q
    # Everything you need can really be found: follow the recipes from bare hands.
    have, tier = set(), 0
    while True:
        new = {i for t in THINGS.values() if t.get("tier", 99) <= tier and t.get("drops") and "place" not in ITEMS[next(iter(t["drops"]))]
               for i in t["drops"]} | {"fluff", "spirit_dust", "coin"}
        new |= {i for i, r in RECIPES.items() if set(r["cost"]) <= have and (r["at"] == "hand" or r["at"] in have)}
        if new <= have:
            break
        have |= new
        tier = max(ITEMS[i].get("tier", 0) for i in have)
    assert have == set(ITEMS), "can't be made: {}".format(set(ITEMS) - have)


def check_farm():
    g = Game()
    g.new_game(1, STARTERS[1])      # fire: no double harvest
    px, py = g.player.tile
    spot = (px + 1, py)
    g.world.put(spot, None)
    g.world.ground[spot[1]][spot[0]] = "land"
    g.use_item("hoe", spot)
    g.use_item("turnip_seed", spot)
    g.next_morning()                                        # not watered: no growth
    assert g.world.thing_at(spot)["age"] == 0
    g.use_item("watering_can", spot)
    g.next_morning()
    g.use(spot)
    assert g.items["turnip"] == 1 and g.world.thing_at(spot)["kind"] == "soil"
    g.friends["arena"] = 2
    g.give_present("arena", "turnip")                       # favourite: +2, earns the 3-heart reward
    assert g.hearts("arena") == 4 and g.items["potion"] == 6 and "turnip" not in g.items
    g.save()
    g.load(1)
    assert g.hearts("arena") == 4 and g.world.thing_at(spot)["kind"] == "soil"


def check_actions():
    """The tool lands in the middle of a swing, and only one critter is out."""
    pressed, held = pygame.key.get_pressed, {pygame.K_SPACE: True}
    pygame.key.get_pressed = lambda: type("Keys", (), {"__getitem__": lambda s, k: held.get(k, False)})()
    g = Game()
    g.new_game(1, "sproutle")
    g.wild, g.spawn_wait = [], 999
    g.check_story = lambda: None                                        # no story pages now
    g.menus = []
    p, front = g.player, (g.player.tile[0] + 1, g.player.tile[1])
    p.facing = "right"
    g.world.put(front, {"kind": "rock"})
    g.items["wood_pick"] = 1
    g.update(0.01)
    assert p.action == "hit" and p.tool == "pick" and not g.digging      # still lifting it
    held.clear()
    for _ in range(40):
        g.update(0.01)
    assert g.digging[front] == 2 and p.swing == 0                       # one press = one hit
    p.act("throw", 0.3)
    for _ in range(40):
        g.update(0.01)
    assert g.digging[front] == 2                                        # throwing never mines
    pygame.key.get_pressed = pressed

    for species in ("cindpup", "drizzlet"):
        g.add_critter(Critter(species, 5))
    assert [c.species for c in g.squad()] == ["sproutle"]
    g.next_friend()
    assert [c.species for c in g.team] == ["cindpup", "drizzlet", "sproutle"]
    g.hurt_critter(g.team[0], 9999)                                     # fainted: the next one jumps in
    assert g.team[0].species == "drizzlet" and len(g.team) == 3
    g.hurt_critter(g.team[0], 9999), g.hurt_critter(g.team[0], 9999)
    assert not any(c.awake for c in g.team)
    g.team[1].faint_time = 0.01
    first = g.team[1]
    g.update(0.02)
    assert g.team[0] is first and first.awake                           # the first to wake up comes out


def check_skills():
    """Your critter only tackles or runs, until you click one of its 4 skills."""
    g = Game()
    g.new_game(1, "sproutle")
    g.check_story = g.check_quests = lambda: None
    settings.WILD_CRITTERS, g.menus, p = 0, [], g.player
    for pos in [(x, y) for x in range(66, 86) for y in range(66, 86)]:
        g.world.put(pos, None)
    c = g.team[0] = Critter("sproutle", 13)
    c.x, c.y = p.x - 20, p.y
    foe = Critter("titanox", 13, p.x + 60, p.y, wild=True)
    foe.hp = 9999
    g.wild = [foe]
    assert g.painter.skill_at((480, 520)) is None and c.skills() == ["leaf_slap", "nap"]
    g.use_skill(0)
    assert c.order is None                                              # no fight, no skills
    g.make_angry(foe)
    for _ in range(300):
        p.health, c.hp = 100, c.max_hp
        g.update(DT)
    assert set(c.uses) == {"tackle"}, c.uses
    button = g.painter.skill_at((200, 520))
    assert button == 0
    g.play_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(200, 520)))
    assert c.order == "leaf_slap"
    for _ in range(60):
        p.health, c.hp = 100, c.max_hp
        g.update(DT)
    assert c.uses["leaf_slap"] == 1 and c.order is None                 # one click = one skill
    g.use_skill(7)                                                      # no such skill: nothing happens
    c.hp, g.time = c.max_hp * 0.1, 0.0
    assert c.obey(g, 50) == "run"
    c.order = "nap"
    assert c.obey(g, 50) == "nap"                                       # but it listens to you
    settings.WILD_CRITTERS = 9


def check_sound():
    """Every sound can be made, every song keeps to its scale, and songs come back."""
    g = Game()
    assert g.sound.works and sound.SoundBox.choose_song(g) == ("title", 1.0)
    for name in list(sound.EFFECTS) + ["cry " + s for s in CRITTERS]:
        assert 0.02 < g.sound.effect(name, 1.0).get_length() < 5, name
    for name, song in sound.LAND_SONGS.items():
        for verse in range(4):
            steps = sound.compose(name, verse)
            tune = [n for step in steps for who, n, _ in step if who == song["lead"]]
            assert len(steps) == 64 and len(tune) > 12 and len(set(tune)) > 3, name
            for who, note, _ in (n for step in steps for n in step if n[0] not in sound.DRUMS):
                assert 24 <= note <= 100 and (note - song["root"]) % 12 in song["scale"], (name, who, note)
    assert set(STRONG) <= set(sound.EFFECTS)                            # one for each element
    g.new_game(1, "sproutle")
    g.menus = []
    x, y = g.world.shrines["forest"]
    g.player.x, g.player.y = g.world.tile_center(x, y + 2)
    assert g.sound.choose_song(g) == ("forest", sound.QUIET)
    g.gems.append("forest")
    assert g.sound.choose_song(g) == ("forest", 1.0)
    g.sound.update(g)
    while g.sound.practice:
        g.sound.update(g)
    g.sound.next_time = 0
    g.sound.update(g)
    assert g.sound.song == "forest" and g.sound.step == 1
    g.sound.works = False                                               # no speakers: nothing breaks
    g.sound.play("chop"), g.sound.stop("evolve"), g.sound.update(g)


def check_detour():
    """A guardian right behind its shrine: both sides must walk around it, not wait forever."""
    random.seed(3)
    settings.WILD_CRITTERS, settings.AUTO_SKILLS = 0, True
    g = Game()
    g.new_game(1, "sproutle")
    g.check_story = g.check_quests = lambda: None
    x, y = g.world.shrines["forest"]
    g.team = [Critter("titanox", 40)]
    g.travel("island", *g.world.tile_center(x, y + 2))
    g.challenge("forest")
    boss = g.wild[0]
    g.wild = g.boss_fight["critters"] = [boss]
    boss.x, boss.y = g.world.tile_center(x, y - 2)
    for _ in range(60):
        tick(g, 1)
        g.player.health = 100
    assert "forest" in g.gems
    settings.WILD_CRITTERS, settings.AUTO_SKILLS = 9, False


def check_shows():
    """Evolving stops the game for a moment, every element has a show, and weather stays put."""
    g = Game()
    g.new_game(1, "sproutle")
    g.check_story, g.menus = (lambda: None), []
    g.evolve(g.team[0])
    phase = g.phase
    for _ in range(170):                                                # 5.6 seconds: the show is over
        g.update(DT)
        g.painter.draw()
    assert not g.evolving and phase < g.phase < phase + 1
    g.evolve(g.team[0])
    g.update(1.1)
    pygame.event.clear()
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    g.handle_events()
    assert not g.evolving                                               # any key skips it
    g.effects = [[kind, g.player.x, g.player.y, t / 10] for kind in STRONG for t in range(-1, 5)]
    g.painter.draw()
    assert set(models.SHOTS_3D) == set(STRONG)
    g.phase = 100
    assert g.weather() is None                                          # the first day is always sunny
    rainy = []
    for g.day in range(2, 60):
        falls = [g.weather() for g.phase in range(0, 240, 5)]
        assert falls == [g.weather() for g.phase in range(0, 240, 5)]
        rainy.append("rain" in falls)
    assert 8 < sum(rainy) < 36, sum(rainy)
    for land, falls in (("snow", "snow"), ("volcano", "embers")):
        x, y = g.world.shrines[land]
        g.player.x, g.player.y = g.world.tile_center(x, y + 2)
        assert g.weather() == falls


def check_worlds():
    for seed in range(1, 13):
        w = World(seed)
        assert w.objects == World(seed).objects                 # same seed, same island
        assert set(w.shrines) == set(AROUND)
        assert all(w.land[y][x] == name for name, (x, y) in w.shrines.items())
        found = {o["kind"] for o in w.objects.values()}
        assert {"iron_block", "coal_block", "crystal_block", "star_block", "tall_grass", "bush"} <= found, found
        # You can walk (digging and bridging not needed for the first lands) out of the meadow.
        todo, seen = [w.center], {w.center}
        while todo:
            x, y = todo.pop()
            for pos in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if pos not in seen and not w.is_blocked(*pos):
                    seen.add(pos)
                    todo.append(pos)
        lands = {w.land[y][x] for x, y in seen}
        assert {"forest", "desert", "beach"} <= lands, (seed, lands)
        # With a pickaxe (so trees and rocks don't count) you can reach every shrine.
        todo, seen = [w.center], {w.center}
        while todo:
            x, y = todo.pop()
            for pos in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if pos not in seen and w.in_bounds(*pos) and w.ground[pos[1]][pos[0]] == "land":
                    seen.add(pos)
                    todo.append(pos)
        assert set(w.shrines.values()) | set(w.caves.values()) <= seen, seed
        for land in AROUND:                                     # every dungeon floor can be finished
            for floor in (1, 2, 3):
                d = make_scene("cave {} {}".format(land, floor), seed)
                todo, seen = [d.start], {d.start}
                while todo:
                    x, y = todo.pop()
                    for pos in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                        if pos == d.end:
                            seen.add(pos)
                        if pos not in seen and not d.is_blocked(*pos):
                            seen.add(pos)
                            todo.append(pos)
                assert d.end in seen, (seed, d.name)
                assert not d.is_blocked(*d.back_spot) and d.thing_at(d.start) is None, d.name


def tick(g, seconds):
    for _ in range(int(seconds / DT)):
        g.menus, g.evolving = [], []                            # skip story pages and evolving
        g.update(DT)


def check_play():
    settings.AUTO_SKILLS = True                                 # nobody clicks in this test
    g = Game()
    for starter in STARTERS:
        g.new_game(1, starter)
    g.wild.clear()
    settings.WILD_CRITTERS = 0
    p = g.player

    # Chop, craft, build, mine.
    tx, ty = p.tile
    p.facing = "right"
    front = (tx + 1, ty)
    g.world.put(front, {"kind": "rock"})
    for _ in range(9):
        g.hit(front)
    assert g.count("stone") == 0                                # bare hands can't break rock
    g.world.put(front, {"kind": "oak"})
    while g.count("wood") < 20:
        g.world.put(front, {"kind": "oak"})
        for _ in range(9):
            g.hit(front)
    g.craft("workbench")
    g.craft("wood_pick")
    assert g.count("wood_pick") == 0                            # not near a workbench yet
    g.world.put(front, None)
    g.build("workbench", front)
    g.craft("wood_pick")
    assert g.count("wood_pick") == 1 and g.tier() == 1
    assert not g.world.is_blocked(*p.tile)
    g.check_quests()
    assert g.quest >= 4, g.quest

    # A live fight: bonk it, and the critters do the rest by themselves.
    foe = Critter("bumbun", 4, p.x + 60, p.y + 60, wild=True)
    g.wild.append(foe)
    before = g.team[0].xp
    g.hurt_critter(foe, 1)
    tick(g, 25)
    assert not foe.angry and g.team[0].awake and g.team[0].xp != before
    assert sum(g.team[0].uses.values()) > 0

    # Catching.
    foe = Critter("bumbun", 3, p.x + 40, p.y + 40, wild=True)
    assert foe.catch_chance(1) < 0.3
    g.wild.append(foe)
    g.hurt_critter(foe, 9999)
    assert foe.dizzy > 0 and foe.catch_chance(1) > 0.9
    g.items["star_charm"] = 9
    for _ in range(9):
        if foe in g.wild:
            foe.dizzy = 9
            g.throw_charm()
            tick(g, 3)
    assert foe in g.team and g.dex["bumbun"] == "caught" and not foe.wild

    # Levels, moves, evolving.
    c = g.team[0]
    old = c.species
    g.give_xp(c, settings.XP_PER_LEVEL * 60000)
    assert c.species != old and len(c.moves()) == 4
    assert c.can_evolve()["needs"] == "evo_crystal"
    c.uses[c.moves()[0]] = 200
    assert c.stars(c.moves()[0]) == 3

    # Saving keeps everything.
    g.save()
    before = g.save_data()
    g.load(1)
    after = g.save_data()
    assert before == after, [k for k in before if before[k] != after[k]]
    assert g.world.objects[front]["kind"] == "workbench"
    # A broken file must not crash the game.
    with open(save_system.slot_path(2), "w") as f:
        f.write('{"version": 1, "seed": 5}')
    g.load(2)
    assert g.state == "title"
    g.load(1)

    # Fainting is gentle.
    g.player.health = -1
    tick(g, 0.1)
    assert g.player.health > 90 and g.count("workbench") == before["items"].get("workbench", 0)

    # Visit every building, trade, and win an arena match.
    island = g.scenes["island"]
    for name, (x, y) in island.doors.items():
        g.travel("island", *island.tile_center(x, y + 1))
        g.enter(island.objects[(x, y)])
        assert g.world.name == name and not g.world.is_blocked(*g.player.tile)
        for _ in range(20):
            g.menus = []
            g.talk(name) if name != "shop" else None
            g.menus = []
        if name == "shop":
            g.items["coin"] = 20
            g.open_menu("Shop", g.shop_choices)
            g.shop_choices()[0]["do"]()                         # Buy...
            g.pick(g.menus[-1]["choices"]()[0])                 # ...a charm for 8 coins
            assert g.count("coin") == 12 and g.painter.notice
            g.menus = []
        if name == "arena":
            g.team = [Critter("titanox", 30), Critter("voltlynx", 30), Critter("infernox", 30)]
            g.gather_team()
            g.challenge("arena")
            tick(g, 90)
            assert g.stats.get("beat arena"), "arena"
        g.step_on("door_mat")
        assert g.world is island and not island.is_blocked(*g.player.tile)
    # Build a cabin, decorate it, sleep in it, and find it again after loading.
    g.items["cabin"] = 1
    cx, cy = island.center
    spot = (cx + 3, cy + 3)
    for tile in island.building_tiles(*spot):
        island.put(tile, None)
    g.travel("island", *island.tile_center(spot[0], spot[1] + 1))
    g.build("cabin", spot)
    g.enter(island.objects[spot])
    x, y = g.player.tile
    g.items["bed"] = 1
    g.build("bed", (x - 2, y - 2))
    g.sleep()
    before = g.save_data()
    g.load(1) if g.save() is None else None
    assert g.save_data() == before and g.world.name.startswith("cabin")
    assert g.world.objects[(x - 2, y - 2)]["kind"] == "bed"
    g.player.health = -1
    tick(g, 0.1)
    assert g.world.name.startswith("cabin")                     # you wake up in your own bed
    # Walk a whole dungeon and beat its boss.
    island = g.scenes["island"]                                 # loading made a new one
    g.travel("island", *island.tile_center(island.caves["forest"][0], island.caves["forest"][1] + 1))
    g.enter(island.objects[island.caves["forest"]])
    g.step_on("stairs_down"), g.step_on("stairs_down")
    assert g.world.floor == 3
    g.step_on("stairs_up"), g.step_on("stairs_down")
    g.player.x, g.player.y = g.world.tile_center(*g.world.back_spot)
    g.team = [Critter(s, 60) for s in ("titanox", "torrentusk", "voltlynx")]
    g.gather_team()
    g.use(g.world.end)
    tick(g, 60)
    assert g.stats.get("cleared forest") == 1
    coins = g.count("coin")
    g.use(g.world.end)
    assert g.count("coin") >= coins + DUNGEONS["forest"]["treasure"]["coin"]
    g.step_on("portal")
    assert g.world is island
    g.player.health = 100

    # Jobs: take each kind, do it, get paid.
    for _ in range(12):
        g.job_choices()[0]["do"]()
        job, done = g.job, g.stats.get("did job", 0)
        g.track(job["verb"], job["what"], job["amount"])
        g.check_job()
        assert g.job is None and g.stats["did job"] == done + 1
    # A beaten dungeon is new the next time.
    g.enter(island.objects[island.caves["forest"]])
    assert g.world.name == "cave forest 1 1" and g.world.thing_at(g.world.end)["kind"] == "stairs_down"
    g.step_on("stairs_down"), g.step_on("stairs_down")
    assert g.world.name == "cave forest 3 1" and g.world.thing_at(g.world.end)["kind"] == "totem"
    g.travel("island", *island.tile_center(*island.center))

    # Beat every guardian with a strong team, then the Star Dragon.
    g.challenge("star")
    assert g.boss_fight is None                                 # gems first!
    for number, land in enumerate((AROUND + ["star"]) * 2):
        second = number > len(AROUND)
        g.team = [Critter(s, 120 if second else 70) for s in ("titanox", "torrentusk", "voltlynx")]
        spot = g.world.star_gate if land == "star" else g.world.shrines[land]
        g.player.x, g.player.y = g.world.tile_center(spot[0], spot[1] + 3)
        g.items.update({"warm_coat": 1, "lava_boots": 1})
        g.gather_team()
        g.challenge(land)
        assert g.boss_fight
        for _ in range(120):
            tick(g, 1)
            g.player.health = 100
            if not g.boss_fight:
                break
        g.menus = g.menus if g.won else []
        assert g.won if land == "star" and second else ("echo " + land if second else land) in g.gems, land
        assert g.won == (number == 11)
    # The ending: read, choose a song, read, credits, and then play on.
    pages, g.menus, g.to_read = 0, [], []
    g.save()
    g.load(1)                                                   # even after quitting in the middle
    g.update(DT)
    assert g.menus[-1]["side"] == "story"
    g.back()
    while g.menus:
        g.painter.draw()
        g.pick(g.menus[-1]["choices"]()[0])
        pages += 1
    assert g.song and pages == 9 and any(c.species == "hushmaw" for c in g.team + g.ranch)
    g.to_read, g.quest = [], len(QUESTS) - 1
    g.update(DT)
    assert g.menus and g.chapter == len(CHAPTERS) - 1           # "After the End"
    g.stats["did job"] = 999                                    # every page in the Story Book fits
    g.menus = []
    g.open_menu("Story Book", g.book_choices, side=False)
    assert len(g.book_choices()) == len(CHAPTERS) + len(TALES) + 1
    for choice in g.book_choices():
        choice["do"]()
        while len(g.menus) > 1:
            g.painter.draw()
            assert g.painter.story_bottom < 505, choice["label"]
            g.pick(g.menus[-1]["choices"]()[0])
    g.menus = []
    assert g.dex["aurorix"] == "caught"
    settings.WILD_CRITTERS = 9
    return g


def check_robot(g, seconds=360):
    """Mash random keys in every land and draw every frame."""
    rng = random.Random(7)
    keys = [pygame.K_e, pygame.K_q, pygame.K_c, pygame.K_t, pygame.K_b, pygame.K_k, pygame.K_m, pygame.K_1,
            pygame.K_5, pygame.K_SPACE, pygame.K_DOWN, pygame.K_UP, pygame.K_ESCAPE, pygame.K_RETURN]
    held = {}
    pygame.key.get_pressed = lambda: type("Keys", (), {"__getitem__": lambda s, k: held.get(k, False)})()
    g.quit = lambda: None
    g.to_title = lambda: g.close_menus()
    for item in ITEMS:
        g.items[item] = 50
    island = g.scenes["island"]
    spots = [("island", x, y + 2) for x, y in list(island.shrines.values()) + [island.center]]
    for name in ("shop", "arena", "cave forest 1", "cave volcano 3"):
        spots.append((name,) + tuple(g.scene(name).start))
    for frame in range(int(seconds / DT)):
        if frame % 900 == 0:
            name, x, y = spots[frame // 900 % len(spots)]
            g.travel(name, *island.tile_center(x, y))
            g.night = frame % 1800 == 0
        if frame % 20 == 0:
            held = {k: rng.random() < 0.3 for k in (pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d, pygame.K_SPACE)}
        if rng.random() < 0.2:
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=rng.choice(keys)))
        if rng.random() < 0.1:
            pos = (rng.randrange(960), rng.randrange(640))
            pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=rng.choice((1, 3)), pos=pos))
        g.handle_events()
        g.update(DT)
        g.painter.draw()
        g.sound.update(g)
        assert g.team and all(n > 0 for n in g.items.values())


if __name__ == "__main__":
    random.seed(1)              # the same luck every time, so a failure always means a real bug
    check_data()
    check_farm()
    check_actions()
    check_skills()
    check_shows()
    check_sound()
    check_detour()
    check_worlds()
    check_robot(check_play())
    print("Critter Isle: all good!")
