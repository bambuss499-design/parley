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
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(450)
    pg.screenshot(path="shots/80-picker.png")
    print("main rows:", pg.evaluate("[...document.querySelectorAll('.cui-pop > .cui-row .cui-name')].map(n=>n.textContent).join(' | ')"))
    pg.click('[data-sub="more"]'); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/81-more.png")
    print("more models:", pg.evaluate("[...document.querySelectorAll('.cui-sub .cui-name')].map(n=>n.textContent).join(' | ')"))
    pg.click('[data-sub="effort"]'); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/82-effort.png")
    print("efforts:", pg.evaluate("[...document.querySelectorAll('.cui-sub .cui-name')].map(n=>n.textContent).join(' | ')"))
    print("ISSUES:", issues or "none")
    b.close()
