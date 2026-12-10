from playwright.sync_api import sync_playwright
issues=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("pageerror", lambda e: issues.append("pageerror "+str(e)[:250]))
    pg.on("console", lambda m: issues.append("console "+m.text[:250]) if m.type=="error" else None)
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(1000)
    for label in ["Skip","Continue Anyway","Enter Claude"]:
        if pg.locator(f"button:has-text('{label}')").count():
            try:
                pg.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
                pg.wait_for_timeout(700)
            except Exception as e: print(label, e)
    pg.screenshot(path="shots/64-front.png")
    print("modal gone:", pg.locator("div.fixed.inset-0.z-50").count()==0)
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(500)
    pg.screenshot(path="shots/65-picker.png")
    print("rows:", pg.evaluate("[...document.querySelectorAll('.cui-name')].map(n=>n.textContent).join(' > ')"))
    print("ISSUES:", issues or "none")
    b.close()
