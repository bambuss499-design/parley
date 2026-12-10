from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    msgs=[]
    pg.on("console", lambda m: msgs.append(m.type+": "+m.text[:300]))
    pg.on("pageerror", lambda e: msgs.append("ERR "+str(e)[:300]))
    pg.goto("http://127.0.0.1:8001/", wait_until="networkidle")
    pg.evaluate("""() => localStorage.setItem('claude.settings.v2', JSON.stringify({onboarded:true,name:'Bunny',provider:'crax',keys:{groq:'',crax:'x'},personaId:'mythos-5-2',effort:'high',theme:'light',model:{groq:'a',crax:'b',puter:'c'}}))""")
    pg.reload(wait_until="networkidle"); pg.wait_for_timeout(300)
    print("left click ->", end=" ")
    pg.click("#personaPill"); pg.wait_for_timeout(300)
    print(pg.evaluate("document.querySelectorAll('.popover').length"))
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    print("contextmenu via JS ->", end=" ")
    print(pg.evaluate("""() => {
        const el = document.querySelector('#personaPill');
        el.dispatchEvent(new MouseEvent('contextmenu', {bubbles:true, cancelable:true, button:2}));
        return document.querySelectorAll('.popover').length;
    }"""))
    print("msgs:", msgs)
    b.close()
