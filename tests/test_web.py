"""Headless browser test for the Pyodide version (web/index.html).

Serves the repository on a local port, then plays a few moves, saves,
switches the screen look, reloads the page, checks the look stuck, loads
the save, checks the inventory came back, quits and starts a new game
with "Play again".

Needs network access (Pyodide comes from the jsDelivr CDN) and Playwright:

    uv run --with playwright python tests/test_web.py

It uses the installed Google Chrome by default. Set PW_CHANNEL="" to use
Playwright's bundled Chromium instead (after `playwright install chromium`).
"""

import functools
import http.server
import os
import threading
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
BOOT_TIMEOUT = 120_000  # ms; the first Pyodide download can be slow


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve():
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main():
    server = serve()
    url = f"http://127.0.0.1:{server.server_port}/"
    channel = os.environ.get("PW_CHANNEL", "chrome") or None

    with sync_playwright() as p:
        browser = p.chromium.launch(channel=channel, headless=True)
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))

        log = page.locator("#log")
        cmd = page.locator("#cmd")
        again = page.locator("#again")

        def send(line, expect_text=None):
            cmd.fill(line)
            cmd.press("Enter")
            if expect_text:
                expect(log).to_contain_text(expect_text)

        # The root page forwards to /web/.
        page.goto(url)
        page.wait_for_url("**/web/")
        expect(cmd).to_be_enabled(timeout=BOOT_TIMEOUT)
        expect(log).to_contain_text("ANOTHER FINE REFUND")
        expect(log).to_contain_text("GARKIN'S COTTAGE")

        # A few moves, then save.
        send("cast levitate on key", "+10 points")
        send("take key")
        send("i", "You carry: key.")
        send("score", "Turns: 4.")
        send("save", "Game saved.")

        # Up/down history recalls earlier commands.
        cmd.press("ArrowUp")
        expect(cmd).to_have_value("save")
        cmd.press("ArrowUp")
        expect(cmd).to_have_value("score")
        cmd.press("ArrowDown")
        expect(cmd).to_have_value("save")
        cmd.press("ArrowDown")
        expect(cmd).to_have_value("")

        # Switch to the green-screen look; it should survive the reload.
        html = page.locator("html")
        expect(html).to_have_attribute("data-theme", "default")
        page.check('#looks input[value="green"]')
        expect(html).to_have_attribute("data-theme", "green")

        # Reload: the in-memory filesystem is gone, the localStorage copy is not.
        page.reload()
        expect(html).to_have_attribute("data-theme", "green")
        expect(page.locator('#looks input[value="green"]')).to_be_checked()
        expect(cmd).to_be_enabled(timeout=BOOT_TIMEOUT)
        send("i", "You carry: nothing.")
        send("load", "Game loaded.")
        send("i", "You carry: key.")

        # Quit ends the game and offers a new one.
        send("quit", "Quitters never get refunds")
        expect(cmd).to_be_disabled()
        expect(again).to_be_visible()
        again.click()
        expect(cmd).to_be_enabled()
        expect(again).to_be_hidden()
        expect(log).not_to_contain_text("Quitters")
        send("i", "You carry: nothing.")
        send("score", "Score: 0/170. Turns: 2.")

        assert not errors, errors
        browser.close()

    server.shutdown()
    print("web test passed")


if __name__ == "__main__":
    main()
