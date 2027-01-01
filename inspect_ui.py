from playwright.sync_api import sync_playwright
from PIL import Image

with sync_playwright() as p:
    b = p.chromium.launch()
    t = b.new_page(viewport={"width": 1440, "height": 900})
    t.on("pageerror", lambda e: print(e, flush=True))
    t.on(
        "response",
        lambda r: print(r.status, r.url, flush=True) if r.status >= 400 else None,
    )
    t.goto("http://127.0.0.1:5080")
    t.wait_for_selector("nav button", timeout=10000)
    for i in range(11):
        t.locator("nav button").nth(i).click()
        t.wait_for_timeout(600)
        if i == 8:
            t.get_by_text("Optimize Budget", exact=True).click()
            t.wait_for_timeout(1700)
        t.screenshot(path=f"screenshots/{i:02}.png")
        im = Image.open(f"screenshots/{i:02}.png")
        im.thumbnail((720, 450))
        im.save(f"/tmp/pp{i}.png")
    for w in [390, 768, 1280, 1536, 1920, 2560]:
        t.set_viewport_size({"width": w, "height": 900})
        t.evaluate("go(0)")
        t.wait_for_timeout(500)
        print(w, t.evaluate("document.documentElement.scrollWidth"))
        if w == 390:
            t.screenshot(path="screenshots/mobile.png")
