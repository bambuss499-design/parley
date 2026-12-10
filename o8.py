from playwright.sync_api import sync_playwright
issues=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("pageerror", lambda e: issues.append("pageerror "+str(e)[:200]))
    pg.on("console", lambda m: issues.append("console "+m.text[:200]) if m.type=="error" else None)
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(900)
    for label in ["Skip","Continue Anyway"]:
        pg.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
        pg.wait_for_timeout(500)
    # classic (default) dark theme
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(450)
    pg.screenshot(path="shots/70-final-classic.png")
    pg.keyboard.press("Escape")
    for theme,shot in [("theme-matrix","shots/71-final-matrix.png")]:
        pg.evaluate("""(t) => { document.body.className = document.body.className.replace(/theme-\\w+/,''); document.body.classList.add(t); }""", theme)
        pg.click('button[title="Change model"]'); pg.wait_for_timeout(450)
        pg.screenshot(path=shot); pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    # mobile
    m=b.new_page(viewport={"width":390,"height":844})
    m.goto("http://127.0.0.1:8000/", wait_until="networkidle"); m.wait_for_timeout(900)
    for label in ["Skip","Continue Anyway"]:
        m.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
        m.wait_for_timeout(500)
    m.click('button[title="Change model"]'); m.wait_for_timeout(450)
    m.screenshot(path="shots/72-final-mobile.png")
    print("mobile popover fits:", m.evaluate("(() => { const r=document.querySelector('.cui-pop').getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), Math.round(r.width)] })()"))
    print("ISSUES:", issues or "none")
    b.close()
