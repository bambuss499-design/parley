from playwright.sync_api import sync_playwright
issues=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("pageerror", lambda e: issues.append("pageerror "+str(e)[:250]))
    pg.on("console", lambda m: issues.append("console "+m.text[:250]) if m.type=="error" else None)
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(1200)
    print("storage keys:", pg.evaluate("Object.keys(localStorage)"))
    print("bunny-auth:", pg.evaluate("localStorage.getItem('bunny-auth')")[:300])
    # seed onboarded + a name, skip provider requirement by choosing puter? keep groq, key empty
    pg.evaluate("""() => {
      const raw = JSON.parse(localStorage.getItem('bunny-auth')||'{}');
      raw.state = Object.assign({}, raw.state, {onboarded:true, username:'Bunny', provider:'puter', personaId:'sonnet-4-6'});
      raw.version = raw.version||0;
      localStorage.setItem('bunny-auth', JSON.stringify(raw));
    }""")
    pg.reload(wait_until="networkidle"); pg.wait_for_timeout(1200)
    pg.screenshot(path="shots/62-old-ui.png")
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(500)
    pg.screenshot(path="shots/63-picker.png")
    print("rows:", pg.evaluate("[...document.querySelectorAll('.cui-name')].map(n=>n.textContent).join(' > ')"))
    print("ISSUES:", issues or "none")
    b.close()
