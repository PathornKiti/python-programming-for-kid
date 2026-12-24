# 🗺️ Lesson map

Work through these in order — each one builds on the last.

| # | Lesson | Teaches | Badge | Status |
|---|--------|---------|-------|--------|
| 00 | [Welcome](00_welcome/00_welcome.ipynb) | How notebooks & cells work | 🧭 Explorer | ✅ |
| 01 | [Hello, Python](01_hello_python/01_hello_python.ipynb) | `print()`, strings | 💬 Chatterbox | ✅ |
| 02 | [Variables & Numbers](02_variables_and_numbers/02_variables_and_numbers.ipynb) | variables, math operators | 🔢 Number Wizard | ✅ |
| 03 | [Meet the Turtle](03_meet_the_turtle/03_meet_the_turtle.ipynb) | turtle moves, color | 🐢 Turtle Trainer | ✅ |
| 04 | [Loops Make Shapes](04_loops_make_shapes/04_loops_make_shapes.ipynb) | `for` loops, `range()` | 🔁 Loop Master | ✅ |
| 05 | [If This, Then That](05_decisions_if_else/05_decisions_if_else.ipynb) | `if` / `else`, comparisons | 🤔 Decision Maker | ✅ |
| 06 | [Catch the Star](06_catch_the_star/06_catch_the_star.ipynb) | click-controlled mini game: distance, state, event handlers | ⭐ Game Maker | ✅ |
| 07 | [Pixel Art Studio](07_pixel_art_studio/07_pixel_art_studio.ipynb) | click-to-paint canvas, coordinates, color | 🎨 Pixel Artist | ✅ |
| 08 | [Bubble Pop!](08_bubble_pop/08_bubble_pop.ipynb) | mouse click games, distance checks, respawning state | 🫧 Bubble Popper | ✅ |
| 09 | [Fruit Catcher](09_fruit_catcher/09_fruit_catcher.ipynb) | animation loop, motion, catch/miss scoring | 🍎 Animator | ✅ |
| 10 | [Memory Match](10_memory_match/10_memory_match.ipynb) | lists, `random.shuffle`, indexing, comparing values | 🧠 Memory Master | ✅ |
| 11 | [Maze Runner](11_maze_runner/README.md) | drag-and-drop blocks, "repeat" instead of many single steps, `if` / `else` to sense traps and monsters before stepping | 🧩 Maze Solver | ✅ |
| 12 | [Functions as Spells](12_functions_as_spells/12_functions_as_spells.ipynb) | `def`, inputs, `return`; plant a clickable garden | 🪄 Spellcaster | ✅ |
| 13 | [Lists & the Treasure Chest](13_treasure_chest/13_treasure_chest.ipynb) | `append`, `pop`, indexing, `for` over a list; Treasure Beach game | 📦 Collector | ✅ |
| 14 | [Creature Cards](14_creature_cards/14_creature_cards.ipynb) | dictionaries; invent a creature and battle a boss | 🐉 Creature Creator | ✅ |
| 15 | [Dragon Dice](15_dragon_dice/15_dragon_dice.ipynb) | `while` loops; push-your-luck dice game | 🐲 Dragon Tamer | ✅ |
| 16 | [Final Project: Draw Your Own World](16_draw_your_own_world/16_draw_your_own_world.ipynb) | everything so far, in a world the kid designs | 🖼️ Python Artist | ✅ |

## Design pattern for new lessons

Every notebook follows the same shape:

1. A short, friendly markdown intro from Py.
2. The standard setup cell (`from helpers.kid_tools import ...`).
3. One new idea at a time, demonstrated in a runnable cell.
4. A "your turn" cell the kid edits directly.
5. A `quiz(...)` or `check_answer(...)` for a quick win.
6. A closing `badge(...)` call.

See [`helpers/kid_tools.py`](../helpers/kid_tools.py) for the available
building blocks (`celebrate`, `try_again`, `check_answer`, `quiz`, `badge`).

**Exception:** Lesson 11 is a standalone **pygame** script, not a
notebook — see its [README](11_maze_runner/README.md) for how to run it.

**Bonus:** [Ember Woods](../games/ember_woods/README.md) is a pixel-art
survival game kids can mod as they go. Its "Code Quests" line up with
lessons 02, 04/07, 05, 12, 13 and 14.
[Critter Isle](../games/critter_isle/README.md) is a long critter-catching
adventure; its quests go with lessons 02, 04, 05, 13, 14 and 15.
