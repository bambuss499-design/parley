from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/40-onboarding.png")
    # fill onboarding
    pg.fill("#obName","Bunny")
    pg.click('[data-provider="crax"]'); pg.wait_for_timeout(200)
    pg.fill("#obKeyInput","crk_live_demo_key"); pg.wait_for_timeout(100)
    pg.screenshot(path="shots/41-onboarding-filled.png")
    pg.click("#obGo"); pg.wait_for_timeout(300)
    # seed a couple of chats for the sidebar
    pg.evaluate("""() => {
      const chats=[{id:'a',title:'Explain the attention mechanism',messages:[{role:'user',content:'Explain the attention mechanism'},{role:'assistant',content:'Attention lets each token look at every other token.\\n\\n- **Query** what am I looking for\\n- **Key** what do I hold\\n- **Value** what I pass along'}],createdAt:Date.now(),updatedAt:Date.now()},
      {id:'b',title:'Draft a launch email',messages:[{role:'user',content:'Draft a launch email'}],createdAt:Date.now(),updatedAt:Date.now()}];
      localStorage.setItem('claude.chats.v2', JSON.stringify(chats));
    }""")
    pg.reload(wait_until="networkidle"); pg.wait_for_timeout(300)
    pg.click("#sbToggle"); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/42-sidebar-expanded.png")
    b.close()
