"""Browser shell for myth_adventure.py, run under Pyodide.

The terminal game drives itself with main() and input(). In the browser,
JavaScript owns the loop instead: it calls handle_line() once per command and
shows whatever the game printed. Nothing here changes how the game plays; it
does the same per-turn bookkeeping that main() does (count the turn, stop on
quit or win).
"""

import io
import os
import traceback
from contextlib import redirect_stdout

import myth_adventure as game


def _capture(fn, *args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        try:
            result = fn(*args)
        except Exception:
            traceback.print_exc(file=buf)
            result = True
    return buf.getvalue(), result


def start():
    """Begin a fresh game. Returns the intro and the opening room text."""
    game.S = game.new_state()

    def opening():
        game.intro()
        game.look()

    text, _ = _capture(opening)
    return text


def handle_line(line):
    """Run one command, as main() does. Returns (output, still_playing)."""

    def turn():
        game.S["turns"] += 1
        return game.handle(line)

    text, alive = _capture(turn)
    # game.S is looked up again here: load_game() rebinds it.
    return text, bool(alive) and not game.flag("won")


# Save-file mirroring. The game reads and writes SAVE_FILE in Pyodide's
# in-memory filesystem, which is lost on reload; the page copies it to and
# from localStorage with these two calls.

def read_save():
    if not os.path.exists(game.SAVE_FILE):
        return None
    with open(game.SAVE_FILE) as f:
        return f.read()


def write_save(text):
    with open(game.SAVE_FILE, "w") as f:
        f.write(text)
