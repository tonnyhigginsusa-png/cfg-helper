"""TikTok QR login helper (Playwright + system Chrome/Chromium).

Flow:
  1. open https://www.tiktok.com/login
  2. click "Use QR code"
  3. screenshot the canvas QR to a png (given path)
  4. call on_ready(qr_path) so the bot can send the png to the user
  5. poll cookies until `sessionid` shows up (user scanned + confirmed)
     or timeout -> return None
"""

from __future__ import annotations

import shutil
import time
from pathlib import Path

UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def _find_browser() -> str | None:
    for cand in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
        if Path(cand).exists():
            return cand
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    return None


def run_qr_login(qr_path: str, on_ready=None, timeout: int = 240, poll_ms: int = 2000) -> str | None:
    """Blocking. Writes the QR png to qr_path, calls on_ready(qr_path), then waits for login."""
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        return None

    Path(qr_path).parent.mkdir(parents=True, exist_ok=True)
    exe = _find_browser()

    try:
        with sync_playwright() as p:
            launch_kw: dict = {"headless": True, "args": ["--no-sandbox", "--disable-gpu"]}
            if exe:
                launch_kw["executable_path"] = exe
            browser = p.chromium.launch(**launch_kw)
            try:
                ctx = browser.new_context(
                    viewport={"width": 1280, "height": 900},
                    locale="en-US",
                    user_agent=UA,
                )
                page = ctx.new_page()
                page.goto("https://www.tiktok.com/login", timeout=60000)

                try:
                    tab = page.wait_for_selector("text=Use QR code", timeout=15000)
                    if tab:
                        tab.click()
                except Exception:
                    pass

                canvas = None
                try:
                    canvas = page.wait_for_selector("canvas", timeout=15000)
                    page.wait_for_timeout(500)
                except Exception:
                    pass

                if canvas:
                    canvas.screenshot(path=qr_path)
                else:
                    page.screenshot(path=qr_path)

                if on_ready:
                    on_ready(qr_path)

                start = time.time()
                while time.time() - start < timeout:
                    for c in ctx.cookies():
                        if c.get("name") == "sessionid" and c.get("value"):
                            return c["value"]
                    page.wait_for_timeout(poll_ms)
                return None
            finally:
                browser.close()
    except Exception:
        return None
