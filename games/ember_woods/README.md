# 🔥 Ember Woods — a forest survival game you can hack

A pixel-art survival game written in plain Python with **pygame**. Keep
your campfire burning, push back the mist to explore six different
lands, rescue four lost scouts, craft gear, and survive **20 nights**
of wolves, bog lurkers and gloom wisps.

It's a real game to play **and** a real Python program to open up and
change. Every rule lives in a file a kid can read, and the game is built
so that changing a number, a list or a dictionary changes the game right
away.

## How to run it

**Full macOS and Windows setup: see [SETUP.md](SETUP.md).**

Quick start: double-click **`play_mac.command`** (macOS) or
**`play_windows.bat`** (Windows) in this folder. The first run sets
everything up.

From a terminal in the project folder:

| Computer | Command |
| --- | --- |
| macOS | `make game` or `.venv/bin/python games/ember_woods/main.py` |
| Windows | `.venv\Scripts\python games\ember_woods\main.py` |

## Controls

| Key | What it does |
| --- | --- |
| **WASD** / arrows | walk |
| **SPACE** / left click | hit creatures (weapon), chop & mine (tool), shoot (bow) |
| **E** / right click | use the campfire or workbench |
| **F** | eat the selected food |
| **Q** | wear / hold the selected gear |
| **TAB** | your gear: see stats, take things off, put things on |
| **M** | map of everywhere you've explored |
| **1–9, 0, -, =** / mouse wheel | pick a hotbar slot |
| **C** | **Code Peek**: see the Python behind whatever is near you |
| **ESC** | pause (save, quit) |
| **F5** | quick save |

## 🌲 The world: six lands behind the mist

The forest is built in rings around your campfire. At the start only
the **Sunny Meadow** is open. Everything else is hidden in thick mist
you can't walk through. **Every campfire upgrade pushes the mist back
one ring**, and every upgrade needs something from the land you just
opened. That's what moves you through the game.

| Ring | Land | What's special | Opened by |
| --- | --- | --- | --- |
| 0 | ☀️ Sunny Meadow | oaks, berries, rabbits, boars | start |
| 1 | 🌲 Pine Forest | thick woods, more rocks & scrap | fire Lv 2 (logs, stone) |
| 2 | 🐸 Misty Swamp | **mud slows you** (wear boots), bog mushrooms, bog lurkers | fire Lv 3 (logs, stone, pelts) |
| 2 | ⛰️ Rocky Highlands | **iron ore** (needs a Stone Axe), goats | fire Lv 3 |
| 3 | ❄️ Frozen North | **cold even by day**, frozen lakes, **frost crystals** (need an Iron Axe), frost wolves | fire Lv 4 (iron, mushrooms) |
| 4 | 🌳 Ancient Grove | giant elder trees, every rare resource, thornbacks | fire Lv 5 (crystals, iron) |

The map (**M**) only shows places you've actually walked near.

## 🧒 Lost Scouts

Four scouts are trapped in bramble cages out in the forest, one in each
ring beyond the meadow. You can only reach each one after the campfire
has pushed back enough mist. The fire upgrade tells you when you can
hear one calling, and the map (**M**) marks their cages with **!**.

1. Get close and **hunters come out to guard the cage**, day or night.
   Beat them (or sneak past).
2. **Break the cage** with SPACE.
3. The scout follows you. **Lead them back into the campfire light.**

Every rescued scout **makes the nights 15% shorter** (all four = nights
less than half as long) and helps around camp:

| Scout | Where | Perk |
| --- | --- | --- |
| Pip | Pine Forest | brings 4 logs every morning |
| Juniper | Swamp or Highlands | the campfire burns 25% slower |
| Rook | Frozen North | cooks 2 meals every morning |
| Wren | Ancient Grove | whittles 5 arrows every morning |

## 🌞🌙 Day and night life

* **Day:** animals roam, and which ones depend on the land: rabbits and
  boars in the meadow, frogs in the swamp, goats in the highlands, snow
  hares up north. **Rabbits and hares run away. Boars and goats leave
  you alone… until you hit them.** Butterflies flutter by, and the sky
  turns orange at sunrise and sunset.
* **Night:** day animals go to sleep, fireflies come out, and **hunters**
  appear. Which hunters depend on the land too: wolves, bog lurkers,
  frost wolves, thornbacks. The dark is **freezing**, so stay in the
  light. Hunters are afraid of the campfire and prowl around its edge.
* **From night 3**, **gloom wisps** float through the trees. Weapons
  pass right through them. Only light (the fire, a torch, a lantern)
  makes them fade.
* **Every 5th night is a 🔴 Howling Moon**: a red sky and twice as many
  hunters.
* At dawn, hunters run back to their dens. The game autosaves.

## 🎒 Gear: clothes, weapons, tools and packs

You have **7 gear slots**. Gear you craft goes straight into an empty
slot. Otherwise press **Q** on it, or open **TAB**. Ash's clothes change
colour to show what you're wearing!

| Slot | Gear | What it does |
| --- | --- | --- |
| Tool | Stone Axe → Iron Axe | chop & mine faster; ore needs stone, crystal needs iron |
| Weapon | Spear → Iron Sword → Crystal Blade | more damage (the blade also glows) |
| Weapon | Hunting Bow | shoots **arrows** (craft 5 at a time) |
| Light | Torch → Lantern → Crystal Lantern | light around you: keeps you warm-ish and scares wisps |
| Head | Fur Hat / Iron Helmet | warmth / armor |
| Body | Warm Coat / Pelt Armor / Iron Armor | warmth / armor (iron is heavy: slower) |
| Feet | Swamp Boots / Swift Boots | ignore swamp mud / run faster |
| Pack | Small Sack / Big Pack | +4 / +8 bag slots |

* **Armor** blocks 8% of damage per point.
* **Warmth** blocks 25% of the cold per point. Fur Hat + Warm Coat +
  Crystal Lantern = no cold at all, even up north at night.

At the **campfire** you also cook meat, smelt iron ore into iron bars,
and burn logs into coal.

## 💾 Saving

* 3 save slots, picked on the title screen (**Continue** / **New Game**).
* The game **autosaves every morning**, and when you close the window.
* Save any time with **F5** or from the pause menu.
* Saves live in `games/ember_woods/saves/slot_N.json`. They're
  ordinary text files you can open and read. Saves from an older version
  of the game show as "Broken or old save file".

## 🗂️ What's in each file

| File | What it holds | Python idea | Kid can edit? |
| --- | --- | --- | --- |
| `settings.py` | every game rule as a variable | variables, numbers | ✅ yes, start here |
| `recipes.py` | items, gear stats, recipes, fire upgrades | dictionaries, lists | ✅ yes |
| `biomes.py` | the six lands | dictionaries of dictionaries | ✅ yes |
| `bestiary.py` | every animal and monster | dictionaries + lists | ✅ yes |
| `scouts.py` | the four lost scouts and their perks | dictionaries | ✅ yes |
| `sprites.py` | all the pixel art, as lists of strings | lists, nested loops | ✅ yes |
| `code_peeks.py` | the Code Peek cards | dictionaries of lists | ✅ yes |
| `save_system.py` | saving and loading | dictionaries ↔ JSON files | 👀 read it |
| `entities.py` | Ash and the creature brains | classes, `if`/`elif`/`else` | 👀 read it |
| `world.py` | forest generation, rings, mist | `random` with a seed, grids | 👀 read it |
| `game.py` | the game loop, screens, drawing | the game loop, states | 🧑‍🏫 grown-up / advanced |
| `lighting.py` | night darkness | surfaces, blending | 🧑‍🏫 advanced |

---

# 🧑‍🏫 Teaching with Ember Woods

The idea: **play first, then hack.** Kids play until they care about the
game ("the wolves are too fast!" "I want more berries!"), and then each
wish becomes a small Python change. Each quest below ties back to a
lesson they've already done.

**Golden rule for kids:** change one thing → save the file → run
`make game` → see what happened. If it breaks, change it back. (The
error message in the terminal tells you the file and line number.
Reading it is a skill too!)

### Quest 1: Rule Bender (variables, Lesson 2) 🔢

Open `settings.py`.

1. Make Ash super fast: `PLAYER_SPEED = 300`.
2. Make nights shorter: `NIGHT_LENGTH = 40`.
3. Make every 2nd night a Howling Moon: `HOWLING_MOON_EVERY = 2`.
4. Rename your hero: `PLAYER_NAME = "Your Name"` (watch the welcome message).

**Ask:** what happens if `FIRE_BURN_PER_SECOND = 0`? What about a
negative number? Why?

### Quest 2: Recipe Inventor (dictionaries, Lessons 10 → 13) 📦

Open `recipes.py`.

1. Make berries fill your tummy more: change `"food": 12` to `"food": 40`.
2. Make the spear a monster-slayer: in `GEAR`, change its `"hit": 16` to `"hit": 99`.
3. **Invent a recipe.** Add a new line inside `RECIPES`:
   ```python
   "coal": {"tab": "Supplies", "cost": {"log": 3}},
   ```
   Run the game: there's a new button on the Supplies page of the workbench!
4. **Invent gear.** Make a "Lucky Hat": add it to `ITEMS`, give it a
   `GEAR` entry like `{"slot": "head", "warmth": 1, "armor": 1, "speed": 20}`,
   give it a recipe, and add an icon for it in `sprites.py` (copy
   `"fur_hat"` in `ICONS`).

**Ask:** in `RECIPES["spear"]["cost"]["log"]`, how many dictionaries do
you have to open to get to the number?

### Quest 3: Pixel Painter (lists & loops, Lessons 4 + 7) 🎨

Open `sprites.py`.

1. Give Ash a blue cap: change `"R": (206, 62, 52)` in `PALETTE`.
2. Change what the warm coat looks like on Ash: edit its colours in `OUTFITS`.
3. Redraw the berry bush: swap some `"G"` letters in `BUSH` for `"Q"` (berries).
4. Find `recolour()`. The frost wolf is just the wolf with its letters
   swapped! Make a purple wolf the same way.
5. Find `make_sprite()`. It's a `for` loop inside a `for` loop, just
   like the Pixel Art Studio. **Ask:** which loop walks across, and
   which walks down?

### Quest 4: Monster Brain (if / elif / else, Lesson 5) 🐺

Press **C** next to a wolf in-game to see its brain, then open
`entities.py` and find `def hunter`.

1. Read `hunter()` out loud as English: *"if it's day, run away; else
   if I'm in the firelight, run away; ..."*
2. Make hunters brave: delete (or comment out with `#`) the `elif`
   branch that makes them flee the fire. What happens to your safe zone?
3. Look at `defensive()`. Why do boars leave you alone until you hit
   them? Which variable remembers that you hit it?
4. **Ask:** why does the *order* of the `if` / `elif` branches matter?

### Quest 5: Biome Builder & Creature Designer (dictionaries + lists) 🌍

Open `biomes.py`, `bestiary.py` and `scouts.py`.

1. Make the Frozen North warm: `"cold": True` → `"cold": False`.
2. Paint the meadow grass purple: change its `"ground"` colour.
3. Fill the meadow with berry bushes: `"bush": 0.035` → `"bush": 0.3`.
4. Let frogs live in the meadow too: add `"meadow"` to the frog's
   `"biomes"` list.
5. Make wolves hunt in the daytime: change the wolf's `"when"` to `"day"`.
   (Which brain does it use then? Try it!)
6. Open `scouts.py`: rename a scout after yourself, and make Pip bring
   20 logs every morning. In `settings.py`, set
   `NIGHT_SHORTER_PER_SCOUT = 0.25` and see how short the nights get.

**Ask:** `"biomes": ["meadow", "pine"]` is a *list* inside a
*dictionary*. How does the game check whether a frog can live somewhere?
(Hint: search `game.py` for `biome in info["biomes"]`.)

### Quest 6: Save File Detective (dictionaries & files) 🕵️

1. Play a bit, press **F5**, and quit.
2. Open `games/ember_woods/saves/slot_1.json` in a text editor. It's
   a dictionary written as text!
3. Find `"inventory"` and give yourself 99 logs. Find `"equipment"`
   and see what you're wearing. Save the file. Load the game. 🤫
4. Find `"level"` under `"fire"` and change it to 5. Load the game.
   Is the mist gone? (Look at `load()` in `game.py` to see why.)
5. Break it on purpose: delete a `}` and load. The slot says
   **Broken or old save file**. **Ask:** why does the computer need the
   brackets to match?

### Quest 7: Seed Scientist (random numbers) 🌱

In `game.py`, find `World(random.randrange(1, 10 ** 9))` in
`new_game()` and change it to `World(42)`. Start two new games. They're
identical! **Ask:** how can a "random" forest be the same every time?
(This is how the save file rebuilds your forest without storing every
tree.)

### Quest 8: Boss Mode (classes & functions, Lesson 12) 🪄

For kids who have done functions:

1. Add a brand-new creature to `bestiary.py` (a night boss with lots of
   `"hp"` that only lives in the `"grove"`).
2. Draw it in `sprites.py` and add it to `self.creatures` in
   `SpriteBank`.
3. Write a new behaviour: add `def sneaky(self, dt, game):` in
   `entities.py` (maybe it only chases you when you're NOT looking at
   it?), and hook it up in `Creature.update()`.

### Suggested path through the lessons

| After lesson… | Do in Ember Woods |
| --- | --- |
| 02 Variables | Quest 1 |
| 04 Loops + 07 Pixel Art | Quest 3 |
| 05 If / else | Quest 4 |
| 10 Memory Match (lists) | Quest 2, Quest 5, Quest 6 |
| 12 Functions (planned) | Quest 7, Quest 8 |

Finishing all eight quests is a good **🔥 Ember Keeper** badge moment.
