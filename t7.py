from playwright.sync_api import sync_playwright
issues=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    # desktop pass
    pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("pageerror", lambda e: issues.append("pageerror "+str(e)[:200]))
    pg.on("console", lambda m: issues.append("console "+m.text[:200]) if m.type=="error" else None)
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle")
    pg.evaluate("""() => localStorage.setItem('claude.settings.v2', JSON.stringify({onboarded:true,name:'Bunny',provider:'groq',keys:{groq:'',crax:''},personaId:'mythos-5-2',effort:'low',theme:'light',model:{groq:'llama-3.3-70b-versatile',crax:'qwen3.8-max',puter:'claude-haiku-4-5'}}))""")
    pg.reload(wait_until="networkidle"); pg.wait_for_timeout(300)
    # keyboard nav in the picker
    pg.click("#personaPill"); pg.wait_for_timeout(250)
    pg.keyboard.press("ArrowDown"); pg.keyboard.press("ArrowDown")
    focused = pg.evaluate("document.activeElement.textContent.trim().slice(0,40)")
    pg.keyboard.press("Enter"); pg.wait_for_timeout(250)
    print("keyboard pick ->", focused, "| pill:", pg.inner_text("#pillName"))
    # groq with no key -> friendly error
    pg.fill("#input","hello"); pg.press("#input","Enter"); pg.wait_for_timeout(1200)
    print("no-key error ->", pg.inner_text(".thread").replace("\n"," | ")[:150])
    # mobile
    m=b.new_page(viewport={"width":390,"height":844})
    m.goto("http://127.0.0.1:8000/", wait_until="networkidle")
    m.evaluate("""() => localStorage.setItem('claude.settings.v2', JSON.stringify({onboarded:true,name:'Bunny',provider:'crax',keys:{groq:'',crax:'k'},personaId:'mythos-5-2',effort:'high',theme:'light',model:{groq:'a',crax:'b',puter:'c'}}))""")
    m.reload(wait_until="networkidle"); m.wait_for_timeout(300)
    m.screenshot(path="shots/50-mobile.png")
    m.click("#personaPill"); m.wait_for_timeout(300)
    m.screenshot(path="shots/51-mobile-picker.png")
    print("mobile overflow-x:", m.evaluate("document.documentElement.scrollWidth > window.innerWidth"))
    print("ISSUES:", issues or "none")
    b.close()
