from playwright.sync_api import sync_playwright
issues=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("pageerror", lambda e: issues.append(str(e)[:150]))
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(900)
    for label in ["Skip","Continue Anyway"]:
        pg.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
        pg.wait_for_timeout(500)
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(350)
    pg.click('[data-sub="more"]'); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/93-more-final.png")
    print("submenu box:", pg.evaluate("(()=>{const r=document.querySelector('.cui-sub').getBoundingClientRect();return [Math.round(r.top),Math.round(r.bottom)]})()"))
    pg.keyboard.press("Escape")
    m=b.new_page(viewport={"width":390,"height":844})
    m.goto("http://127.0.0.1:8000/", wait_until="networkidle"); m.wait_for_timeout(900)
    for label in ["Skip","Continue Anyway"]:
        m.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
        m.wait_for_timeout(500)
    m.click('button[title="Change model"]'); m.wait_for_timeout(350)
    m.screenshot(path="shots/94-mobile-final.png")
    print("mobile pop:", m.evaluate("(()=>{const r=document.querySelector('.cui-pop').getBoundingClientRect();return [Math.round(r.top),Math.round(r.bottom),Math.round(r.width)]})()"))
    b.close()
print("ISSUES:", issues or "none")
