from playwright.sync_api import sync_playwright
issues=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("pageerror", lambda e: issues.append("pageerror "+str(e)[:250]))
    pg.on("console", lambda m: issues.append("console "+m.text[:250]) if m.type=="error" else None)
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(1200)
    clicked = pg.evaluate("""() => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='Skip'); if(b){b.click(); return true;} return false; }""")
    print("skip clicked:", clicked)
    pg.wait_for_timeout(900)
    pg.screenshot(path="shots/62-old-ui.png")
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(500)
    pg.screenshot(path="shots/63-picker.png")
    print("rows:", pg.evaluate("[...document.querySelectorAll('.cui-name')].map(n=>n.textContent).join(' > ')"))
    print("ISSUES:", issues or "none")
    b.close()
