# Critter Isle 🐾🏝️

Something has stolen every song on the island. Catch critters, craft tools,
build a house, explore dungeons, and find out who did it, and why.

**Play:** double-click `START.bat` (Windows) or
`START.command` (macOS) at the top of the project and choose Critter Isle,
or run `python launch.py critters`.

## Keys

| Key | What it does |
| --- | --- |
| WASD / arrows | walk (walk into a door to enter) |
| SPACE / left mouse | chop, mine, bonk a wild critter |
| E / right mouse | use what's in front of you, or what you hold |
| Q | throw a charm to catch a critter |
| 1-9 / mouse wheel | choose what you hold |
| C, B, T, K, M | craft, bag, team, critter book, map |
| J | jobs: the fastest way to grow strong |
| ESC, F5 | pause (and Story Book), save |

There are 3 save slots. The game also saves after big fights and when you quit.

## How it works

* **Farm life:** hoe the ground, plant seeds, water them and sleep. Sell the crops
  or give them as presents. Turnips grow in 1 watered morning, carrots 2, pumpkins 3.
* **Friends:** talk to the Shopkeeper, Farmer, Elder and Coach. One present a day
  earns hearts, and hearts earn rewards.
* **Helpers:** water critters in your squad water your crops, rock critters clear rocks.
* **Your first friend** is a lost critter that you feed.
* **Fights are live.** You control only the trainer. Your first three critters
  attack, dodge, heal and shield by themselves.
* **Catching:** a beaten wild critter gets *dizzy* for a few seconds. Throw a charm!
* **Growing:** fights give XP. Critters learn moves, evolve, and every move gets
  stronger the more it is used. Final forms need an Evo Crystal (Team menu).
* **Living:** eat, sleep in a bed, carry torches at night, dress for the snow and lava.
* **Places:** seven lands, a village (Shop, Seed House, Arena, Elder), your own cabins,
  and five dungeons with three floors each. A beaten dungeon has a new maze next time.
* **Fainting** loses nothing. You wake up at home.
* **The end:** win five gems, open the Star Gate, and then find out what you have
  really done. Twelve chapters, a last boss, and an ending where you choose the song.

## How long is it? (for grown-ups)

About **190 hours**, so at one hour a day it lasts about half a year. That is an
estimate from a robot that plays real fights; nobody has played it all the way
through. Most of that time is fighting and jobs, and the last chapters are longest.

`XP_PER_LEVEL` in `settings.py` changes it: `32` is the full adventure and `3` is
about 30 hours. `python games/critter_isle/how_long.py` measures it again.

## Code Quests 🧒

Save the file, start the game again, and see what changed.

1. **Variables (Lesson 02):** in `settings.py`, change `PLAYER_SPEED` to `300`.
2. **Lists (Lesson 04):** in `critters.py`, add `"meadow"` to a critter's `"lands"`.
3. **If / else (Lesson 05):** in `fighters.py`, find `choose_move`. When do critters heal?
   Make them heal sooner.
4. **Dictionaries (Lessons 13 and 14):** in `items.py`, make a recipe cheaper.
5. **Random (Lesson 15):** in `families.py`, make your favourite baby easier to catch
   (`AGE_CATCH`).
6. **Invent!** In `families.py`, copy one line of `FAMILIES` and change the names, the
   colours and the parts. The computer draws all three critters for you.
7. **Tell a story:** in `story.py`, add a page to a chapter, or a new song to `SONGS`.

Did something break? Run `python games/critter_isle/test_critter_isle.py`. It plays the
game by itself and tells you what is wrong.
