
import os
import sys
import time
import requests
from loguru import logger

# needed to import modules from the same directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config

# Solves zeit.de's centinel puzzle once in a headless Firefox and stores the resulting
# cookies on the zeit feed. Must run on macOS: centinel hard-blocks Linux fingerprints,
# but macOS Firefox gets the puzzle and solves it. The _centinel cookie lives ~1 year,
# so run this once a year, or whenever zeit items start failing with 403 again.
#
# One-time setup on this machine:
#   ./bin/pip install playwright && ./bin/playwright install firefox


def solve_puzzle():
    # imported lazily: only this Mac-side script needs playwright, not the scraper image
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.firefox.launch()
        context = browser.new_context(locale="de-DE")
        context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        page = context.new_page()
        page.goto("https://www.zeit.de/index", wait_until="domcontentloaded", timeout=60_000)
        # The challenge page arrives with HTTP 403 and solves itself in JS. Wait for
        # real page content; the block page only has ~200 chars of text.
        deadline = time.time() + 60
        while time.time() < deadline:
            text = page.inner_text("body") or ""
            if len(text) > 1000 and "Da ist etwas schiefgelaufen" not in text:
                break
            page.wait_for_timeout(2_000)
        else:
            raise Exception("Puzzle did not solve for zeit.de/index")

        cookie_pairs = {}
        for c in context.cookies():
            if c["name"] in ("_centinel", "creid"):
                cookie_pairs[c["name"]] = c["value"]
        if "_centinel" not in cookie_pairs or "creid" not in cookie_pairs:
            raise Exception("Puzzle solved but centinel cookies missing")
        return "; ".join(f"{k}={v}" for k, v in cookie_pairs.items())


def main() -> int:
    dry_run = "--dry-run" in sys.argv

    cookie = solve_puzzle()
    logger.info(f"Solved puzzle, cookie: {cookie[:60]}...")
    if dry_run:
        print(cookie, flush=True)
        return 0

    feeds = requests.get(
        f"{config.URL}/api/v1/feed",
        headers=config.AUTH_HEADERS,
        auth=config.AUTH_BASIC,
        timeout=30,
    ).json()
    zeit_feed = next((f for f in feeds if "zeit.de" in (f.get("url") or "")), None)
    if not zeit_feed:
        logger.error("No feed with zeit.de in its URL found")
        return 1

    r = requests.patch(
        f"{config.URL}/api/v1/feed/{zeit_feed['id']}",
        json={"cookie": cookie},
        headers=config.AUTH_HEADERS,
        auth=config.AUTH_BASIC,
        timeout=30,
    )
    r.raise_for_status()
    logger.info(f"Updated cookie on feed {zeit_feed['id']} ({zeit_feed['url']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
