from playwright.sync_api import sync_playwright
issues=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("pageerror", lambda e: issues.append("pageerror "+str(e)[:250]))
    pg.on("console", lambda m: issues.append("console "+m.text[:250]) if m.type=="error" else None)
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(900)
    for label in ["Skip","Continue Anyway"]:
        pg.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
        pg.wait_for_timeout(600)

    # --- left click opens ---
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(400)
    print("left-click opens:", pg.locator(".cui-pop").count()==1)
    # --- pick Mythos 5.2 ---
    pg.click('.cui-row[data-id="mythos-5-2"]'); pg.wait_for_timeout(600)
    print("picker closed:", pg.locator(".cui-pop").count()==0)
    print("chip label now:", pg.inner_text('button[title="Change model"]').strip())
    print("store personaId:", pg.evaluate("window.__cui.settings.getState().personaId"))
    print("persisted:", pg.evaluate("JSON.parse(localStorage.getItem('bunny-auth')||'{}').state?.personaId"))
    pg.screenshot(path="shots/66-after-select.png")

    # --- right click opens ---
    pg.click('button[title="Change model"]', button="right"); pg.wait_for_timeout(400)
    print("right-click opens:", pg.locator(".cui-pop").count()==1)
    pg.screenshot(path="shots/67-rightclick.png")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    print("esc closes:", pg.locator(".cui-pop").count()==0)

    # --- survives reload ---
    pg.reload(wait_until="networkidle"); pg.wait_for_timeout(1000)
    print("after reload chip:", pg.inner_text('button[title="Change model"]').strip())
    print("ISSUES:", issues or "none")
    b.close()
