# Setup (for grown-ups)

1. Get the project. If it is a ZIP, **unzip it first** (Windows: right-click → *Extract All*).
2. Double-click the START file in the project folder:

| Computer | Double-click |
| --- | --- |
| Windows | **`START.bat`** |
| macOS | **`START.command`** |

3. Type a number to pick a game or the lessons.

The first start needs the internet and takes a few minutes. After that it opens straight away.

## Python

If Python 3.10 or newer is already installed, it is used. If not, START asks you first,
then downloads a private copy (using [uv](https://docs.astral.sh/uv/) from astral.sh)
into the `.tools` folder of this project. Nothing else on the computer is changed,
and no administrator password is needed. Deleting the project folder removes it all.

## Warnings the first time

* **Windows "Windows protected your PC":** click **More info** → **Run anyway**.
* **macOS "cannot be opened" / "unidentified developer":** open **System Settings →
  Privacy & Security**, scroll down and click **Open Anyway**. (Older macOS: right-click
  the file → **Open**.)
* **macOS "permission denied":** in Terminal, from the project folder: `bash START.command`

## Skip the menu

| | macOS | Windows |
| --- | --- | --- |
| Set up only | `./START.command setup` | `START.bat setup` |
| Lessons | `./START.command lessons` | `START.bat lessons` |
| Ember Woods | `./START.command game` | `START.bat game` |
| Critter Isle | `./START.command critters` | `START.bat critters` |
| Maze Runner | `./START.command maze` | `START.bat maze` |

If you have Make and Python: `make help`.

## Show your kid how to run a cell

* In Jupyter, open the `00_welcome` folder, then open `00_welcome.ipynb`.
* Click on a gray code cell.
* Press **Shift + Enter** or click the ▶ Run button.
* Run cells from top to bottom.
* If something looks broken, use **Restart & Run All** from Jupyter's menu.

## Something is broken

Delete the `.venv` folder (and `.tools` if it exists), then double-click START again.
They are rebuilt for you.
