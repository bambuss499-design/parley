from playwright.sync_api import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("console", lambda m: errs.append(f"{m.type}: {m.text[:300]}") if m.type=="error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: "+str(e)[:300]))
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle")
    pg.wait_for_timeout(600)
    pg.screenshot(path="shots/01-onboarding.png")
    # skip onboarding
    pg.click("#obSkip"); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/02-empty.png")
    # open persona picker
    pg.click("#personaPill"); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/03-picker.png")
    # open More models submenu
    pg.click('[data-sub="more"]'); pg.wait_for_timeout(300)
    pg.screenshot(path="shots/04-more.png")
    # effort submenu
    pg.click('[data-sub="effort"]'); pg.wait_for_timeout(300)
    pg.screenshot(path="shots/05-effort.png")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    pg.click("#userChip"); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/06-settings.png")
    print("ERRORS:", errs or "none")
    b.close()
