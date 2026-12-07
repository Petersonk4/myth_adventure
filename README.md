# Another Fine Refund

A text adventure fan game set in Robert Asprin's **MythAdventures** universe, written in Python.

You are Skeeve, apprentice magician. Your mentor Aahz, a Pervect with no powers and plenty of opinions, has been sold a dud D-hopper by a crooked Deveel named Vexx. Chase him across five dimensions and get Aahz's money back.

## How to play

You need Python 3. The game has no other dependencies.

```
python3 myth_adventure.py
```

Type `help` for commands. Type `hint` to ask Aahz what to do next. He'll tell you, with plenty of sarcasm.

### In a browser

`web/index.html` runs the same `myth_adventure.py` in the browser with [Pyodide](https://pyodide.org) (Python compiled to WebAssembly; plain Pyodide, no PyScript). It needs a web server, because the page fetches the game file. From the repo root:

```
python3 -m http.server 8000
```

Then open <http://localhost:8000/> (it forwards to `/web/`). The first load downloads Pyodide from the jsDelivr CDN, so it takes a few seconds.

- The browser and terminal versions run the same game code. The page never calls `main()` or `input()`: JavaScript sends each command to `handle()` through `web/shell.py`, which captures what the game prints and does the per-turn bookkeeping that `main()` does in the terminal.
- `save` / `load` use the game's normal `myth_save.json`. The page copies that file to `localStorage`, so a save survives a page reload. Each browser keeps its own save.
- Use up/down arrows for command history. **Play again** appears after you quit or win.
- The **Screen** picker beside the game changes the look: *Default* (warm dark), *Green phosphor* and *Amber phosphor* (monochrome terminals, green or amber text on black), or *TRS-80 CoCo* (dark text on the Color Computer's green screen, with a black border). The browser remembers your choice. On narrow screens the picker moves above the game.

## Tech stack

- Python 3, standard library only (the game)
- Pyodide v314.0.8, loaded from the jsDelivr CDN (browser version). The version is pinned in `web/index.html`.
- Playwright, used only by the browser test

## Tests

`tests/test_web.py` is a headless browser test. It serves the repo locally, plays a few moves, saves, switches the screen look, reloads the page (checking the look stuck), loads the save and checks the inventory, then quits and starts a new game. It needs network access for the CDN.

```
uv run --with playwright python tests/test_web.py
```

It uses the installed Google Chrome. To use Playwright's bundled Chromium instead, run `playwright install chromium` and set `PW_CHANNEL=""`.

## GitHub Pages (optional)

`.github/workflows/pages.yml` deploys the game, the root `index.html` and `web/` to GitHub Pages on every push to `main`. To turn it on, set **Settings → Pages → Source** to **GitHub Actions**. GitHub Pages on a private repository needs a paid plan. If you don't want a Pages site, delete the workflow file. Nothing else depends on it.

## Features

- **Five dimensions:** Klah, Deva, Trollia, Perv and Limbo, reached with the D-hopper (`hop deva`)
- **Magic:** `cast levitate on <thing>`, `cast disguise as <deveel/pervect/troll>`, `cast fire [on <thing>]`
- **Helpers:** Tananda (locks and guards) and Chumley, also known as Big Crunch (muscle), join your party. Markie makes an appearance too.
- Scoring (170 points), and `save` / `load`

## Credits

A non-commercial fan work. MythAdventures and its characters were created by Robert Asprin. The story and text in this game are original.
