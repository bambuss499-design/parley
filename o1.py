from playwright.sync_api import sync_playwright
issues=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("pageerror", lambda e: issues.append("pageerror "+str(e)[:250]))
    pg.on("console", lambda m: issues.append("console "+m.text[:250]) if m.type=="error" else None)
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(1500)
    # dismiss onboarding by clicking Skip
    if pg.locator("text=Skip").count():
        pg.locator("text=Skip").first.click()
    pg.wait_for_timeout(800)
    pg.screenshot(path="shots/60-old-ui.png")
    print("chip found:", pg.locator('button[title="Change model"]').count())
    print("window.__cui:", pg.evaluate("!!window.__cui && window.__cui.personas.length"))
    print("personas:", pg.evaluate("window.__cui ? window.__cui.personas.map(p=>p.tier+':'+p.name).join(' | ') : 'none'"))
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(500)
    pg.screenshot(path="shots/61-picker.png")
    print("rows:", pg.evaluate("[...document.querySelectorAll('.cui-name')].map(n=>n.textContent).join(' > ')"))
    print("ISSUES:", issues or "none")
    b.close()
