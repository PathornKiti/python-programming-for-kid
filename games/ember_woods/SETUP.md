# 🔥 Ember Woods — Setup for macOS and Windows

Double-click **`START.bat`** (Windows) or **`START.command`** (macOS) in the main
project folder and choose **Play Ember Woods**. Full help: [SETUP.md](../../SETUP.md).

---

## 🎮 First time in the game

1. Choose **New Game**, then pick a save slot.
2. Read **How to Play** on the title screen for the controls.
3. Next time, choose **Continue** to carry on where you left off.

Saves are kept in `games/ember_woods/saves/`. Delete that folder to
start completely fresh.

---

## 🆘 Something went wrong?

| Problem | Fix |
| --- | --- |
| `No module named pygame` | Delete the `.venv` folder, then start again. |
| `pip install` fails | Check the internet connection and try again. |
| Game window is too big or too small | Change `SCREEN_WIDTH` / `SCREEN_HEIGHT` in `settings.py`. |
| Settings changes don't do anything | Save the file, then **close and restart** the game. |

Still stuck? Read the error message in the black terminal window. The
last line usually says what went wrong and which file to look at.
