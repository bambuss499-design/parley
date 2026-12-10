from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    m=b.new_page(viewport={"width":390,"height":844})
    m.goto("http://127.0.0.1:8000/", wait_until="networkidle")
    m.evaluate("""() => localStorage.setItem('claude.settings.v2', JSON.stringify({onboarded:true,name:'Bunny',provider:'crax',keys:{groq:'',crax:'k'},personaId:'mythos-5-2',effort:'high',theme:'light',model:{groq:'a',crax:'b',puter:'c'}}))""")
    m.reload(wait_until="networkidle"); m.wait_for_timeout(300)
    m.click("#personaPill"); m.wait_for_timeout(350)
    box = m.evaluate("() => { const r=document.querySelector('.popover').getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), Math.round(r.height)]; }")
    print("popover top/bottom/height:", box, "viewport 844")
    m.screenshot(path="shots/52-mobile-picker-fixed.png")
    b.close()
