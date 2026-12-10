from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    logs=[]
    pg.on("console", lambda m: logs.append(m.text[:200]))
    pg.on("pageerror", lambda e: logs.append("ERR "+str(e)[:200]))
    pg.goto("http://127.0.0.1:8001/", wait_until="networkidle")
    pg.evaluate("""() => { localStorage.setItem('claude.settings.v2', JSON.stringify({onboarded:true,name:'Bunny',provider:'crax',keys:{groq:'',crax:'x'},personaId:'mythos-5-2',effort:'high',theme:'light',model:{groq:'a',crax:'b',puter:'c'}})); }""")
    pg.reload(wait_until="networkidle"); pg.wait_for_timeout(300)
    print("A. dispatch_event contextmenu")
    pg.dispatch_event("#personaPill","contextmenu"); pg.wait_for_timeout(300)
    print("   popover:", pg.locator(".popover").count())
    print("B. close via escape, then real right click")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    print("   popover after esc:", pg.locator(".popover").count())
    pg.click("#personaPill", button="right"); pg.wait_for_timeout(400)
    print("   popover after right click:", pg.locator(".popover").count())
    print("   logs:", logs)
    b.close()
