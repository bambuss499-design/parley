from playwright.sync_api import sync_playwright
issues=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("pageerror", lambda e: issues.append(str(e)[:200]))
    pg.on("console", lambda m: issues.append(m.text[:200]) if m.type=="error" else None)
    pg.on("requestfailed", lambda r: issues.append("reqfail "+r.url[:80]))
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle")
    pg.evaluate("""() => {
      localStorage.setItem('claude.settings.v2', JSON.stringify({onboarded:true,name:'Bunny',provider:'crax',keys:{groq:'',crax:'k'},personaId:'mythos-5-2',effort:'low',theme:'light',model:{groq:'llama-3.3-70b-versatile',crax:'qwen3.8-max',puter:'claude-haiku-4-5'}}));
      localStorage.removeItem('claude.chats.v2');
    }""")
    pg.reload(wait_until="networkidle"); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/FINAL-empty.png")
    pg.click("#personaPill"); pg.wait_for_timeout(350)
    pg.screenshot(path="shots/FINAL-picker.png")
    print("ISSUES:", issues or "none")
    b.close()
