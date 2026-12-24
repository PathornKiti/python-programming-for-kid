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
| 1-4 / click | in a fight: use a skill |
| R | swap: call the next critter in your team |
| C, B, T, K, M | craft, bag, team, critter book, map |
| J | jobs: the fastest way to grow strong |
| ESC, F5 | pause (and Story Book), save |
| F11 | full screen (or just drag the corner of the window) |

There are 3 save slots. The game also saves after big fights and when you quit.

## How it works

* **Farm life:** hoe the ground, plant seeds, water them and sleep. Sell the crops
  or give them as presents. Turnips grow in 1 watered morning, carrots 2, pumpkins 3.
* **Friends:** talk to the Shopkeeper, Farmer, Elder and Coach. One present a day
  earns hearts, and hearts earn rewards.
* **Helpers:** the critter that walks with you helps. Water critters water your crops,
  rock critters clear rocks.
* **Your first friend** is a lost critter that you feed.
* **Fights are live.** One critter is out with you at a time. Click one of its 4 skills
  (or press 1 to 4). Without orders it only tackles, dodges, or runs away when it is
  badly hurt. Press R to swap. If it faints, the next one jumps in.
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

`XP_PER_LEVEL` in `settings.py` changes it: `25` is the full adventure and `2` is
about 25 hours. `python games/critter_isle/how_long.py` measures it again.

## Sound and pictures (for grown-ups)

There are no sound, music or picture files in this game. `sound.py` calculates every sound
with plain maths while you play, and the songs are made up by the computer from a scale and
a seed number. The 3D models are built from balls, tubes and boxes in `models.py`. No
samples, recordings or existing tunes were used. Turn music or sounds off in the pause menu,
or set `MUSIC_VOLUME` and `SOUND_VOLUME` in `settings.py` to `0`.

## Code Quests 🧒

Save the file, start the game again, and see what changed.

1. **Variables (Lesson 02):** in `settings.py`, change `PLAYER_SPEED` to `300`.
2. **Lists (Lesson 04):** in `critters.py`, add `"meadow"` to a critter's `"lands"`.
3. **If / else (Lesson 05):** in `fighters.py`, find `obey`. When does your critter run away?
   Make it braver.
4. **Dictionaries (Lessons 13 and 14):** in `items.py`, make a recipe cheaper.
5. **Random (Lesson 15):** in `families.py`, make your favourite baby easier to catch
   (`AGE_CATCH`).
6. **Invent!** In `families.py`, copy one line of `FAMILIES` and change the names, the
   colours and the parts. The computer draws all three critters for you.
7. **Build in 3D:** in `models.py`, give the `oak` pink leaves, or a hat to the trainer.
   Everything you see is made of balls, tubes and boxes.
8. **A bigger team:** in `settings.py`, change `SQUAD_SIZE` to `3`. Now three critters come along!
9. **Make music:** in `sound.py`, change the `"seed"` of a song in `LAND_SONGS`. That's a brand new
   tune! Or change the numbers of an effect in `EFFECTS`.
10. **Tell a story:** in `story.py`, add a page to a chapter, or a new song to `SONGS`.

Did something break? Run `python games/critter_isle/test_critter_isle.py`. It plays the
game by itself and tells you what is wrong.
