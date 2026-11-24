# 🔥 Ember Woods — Setup for macOS and Windows

There are two ways to start the game:

* **Easiest:** double-click a launcher file. It sets everything up the
  first time, then starts the game.
* **Terminal:** type a couple of commands yourself.

A grown-up only needs to do **Step 1** once per computer.

---

## Step 1 (grown-up, once): install Python

The game never installs Python by itself.

1. Download **Python 3.10 or newer** from <https://www.python.org/downloads/>.
2. Run the installer.
   * **Windows:** on the first screen, tick **"Add python.exe to PATH"**
     before clicking *Install Now*. This is important!
   * **macOS:** just click through the installer.
3. Close any open Terminal / Command Prompt windows and open a new one.

To check it worked:

| Computer | Type this | You should see |
| --- | --- | --- |
| macOS | `python3 --version` | `Python 3.10` or higher |
| Windows | `py -3 --version` | `Python 3.10` or higher |

---

## 🍎 macOS

### Option A: double-click (easiest)

1. Open the project folder in **Finder**, then `games` → `ember_woods`.
2. Double-click **`play_mac.command`**.
3. The first time takes about a minute while it sets up. After that the
   game window opens straight away.

**"cannot be opened because it is from an unidentified developer"?**
Right-click `play_mac.command` → **Open** → **Open**. You only need to
do this once.

**"permission denied" or nothing happens?** Open Terminal in the
project folder and run this once:

```bash
chmod +x games/ember_woods/play_mac.command
```

### Option B: Terminal

Open **Terminal** in the project folder (the one with `Makefile` in it):

```bash
make setup     # once: builds the toolbox in .venv (includes pygame)
make game      # every time you want to play
```

No `make`? Use these instead:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python games/ember_woods/main.py
```

---

## 🪟 Windows

### Option A: double-click (easiest)

1. Open the project folder in **File Explorer**, then `games` → `ember_woods`.
2. Double-click **`play_windows.bat`**.
3. The first time takes about a minute while it sets up. After that the
   game window opens straight away.

**"Windows protected your PC"?** Click **More info** → **Run anyway**.

### Option B: Command Prompt

Open **Command Prompt** in the project folder (in File Explorer, click
the address bar, type `cmd`, press Enter):

```bat
setup.bat
.venv\Scripts\python games\ember_woods\main.py
```

`setup.bat` is only needed once. After that, only the second line.

No `setup.bat`, or you'd rather type it all?

```bat
py -3 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python games\ember_woods\main.py
```

If you have `make` installed, `make setup` and `make game` work too.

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
| `Python was not found` / `python3: command not found` | Do Step 1 again. On Windows, make sure **Add python.exe to PATH** was ticked, then open a new window. |
| `No module named pygame` | Run the launcher again, or `make setup` / `setup.bat`. |
| `.venv` not found | You're in the wrong folder. Go to the project folder, the one with `Makefile` and `requirements.txt`. |
| The launcher closes straight away (Windows) | Open Command Prompt in the project folder and run `games\ember_woods\play_windows.bat` to see the error message. |
| `pip install` fails | Check the internet connection and try again. |
| Game window is too big or too small | Change `SCREEN_WIDTH` / `SCREEN_HEIGHT` in `settings.py`. |
| Settings changes don't do anything | Save the file, then **close and restart** the game. |

Still stuck? Read the error message in the black terminal window. The
last line usually says what went wrong and which file to look at.
