from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle")
    pg.evaluate("""() => {
      localStorage.setItem('claude.settings.v2', JSON.stringify({onboarded:true,name:'Bunny',provider:'crax',keys:{groq:'',crax:'k'},personaId:'sonnet-4-6',effort:'low',theme:'light',model:{groq:'llama-3.3-70b-versatile',crax:'qwen3.8-max',puter:'claude-haiku-4-5'}}));
      const chats=[{id:'a',title:'Explain the attention mechanism',messages:[{role:'user',content:'Explain the attention mechanism'},{role:'assistant',content:'Attention lets each token look at every other token.\\n\\n- **Query** what am I looking for\\n- **Key** what do I hold\\n- **Value** what I pass along'}],createdAt:Date.now(),updatedAt:Date.now()}];
      localStorage.setItem('claude.chats.v2', JSON.stringify(chats));
    }""")
    pg.reload(wait_until="networkidle"); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/43-lean-layout.png")
    b.close()
