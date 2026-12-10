from playwright.sync_api import sync_playwright
issues=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={"width":1440,"height":900})
    pg=ctx.new_page()
    pg.on("pageerror", lambda e: issues.append("pageerror "+str(e)[:200]))
    pg.on("console", lambda m: issues.append("console "+m.text[:200]) if m.type=="error" else None)
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(900)
    for label in ["Skip","Continue Anyway"]:
        pg.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
        pg.wait_for_timeout(500)
    print("personas:", pg.evaluate("window.__cui.personas.map(p=>p.tier+':'+p.name).join(' | ')"))
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(450)
    pg.screenshot(path="shots/90-picker-new.png")
    print("main:", pg.evaluate("[...document.querySelectorAll('.cui-pop > .cui-row .cui-name')].map(n=>n.textContent).join(' | ')"))
    pg.click('[data-sub="more"]'); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/91-more-new.png")
    print("more:", pg.evaluate("[...document.querySelectorAll('.cui-sub .cui-name')].map(n=>n.textContent).join(' | ')"))
    b.close()
print("ISSUES:", issues or "none")
