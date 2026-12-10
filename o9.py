from playwright.sync_api import sync_playwright
issues=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("pageerror", lambda e: issues.append("pageerror "+str(e)[:200]))
    pg.on("console", lambda m: issues.append("console "+m.text[:200]) if m.type=="error" else None)
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(800)
    for label in ["Skip","Continue Anyway"]:
        pg.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
        pg.wait_for_timeout(500)
    # settings select lists every persona with the new names
    pg.evaluate("""() => { const s=[...document.querySelectorAll('a,button')].find(x=>x.textContent.trim()==='Settings'); s&&s.click(); }""")
    pg.wait_for_timeout(700)
    opts = pg.evaluate("[...document.querySelectorAll('select option')].map(o=>o.textContent.trim()).filter(t=>/Mythos|Fable|Opus|Sonnet|Haiku/.test(t))")
    print("settings persona options:", opts)
    print("'Claude' leaked anywhere:", any("Claude " in o for o in opts))
    pg.screenshot(path="shots/73-settings.png")
    # other routes still boot
    for route in ["/store","/hub","/cli"]:
        pg.goto("http://127.0.0.1:8000"+route, wait_until="networkidle"); pg.wait_for_timeout(700)
        print(route, "->", "ok" if pg.evaluate("document.body.innerText.length>50") else "blank")
    print("ISSUES:", issues or "none")
    b.close()
