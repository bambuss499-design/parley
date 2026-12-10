from playwright.sync_api import sync_playwright
import json
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("console", lambda m: errs.append(f"{m.type}: {m.text[:300]}") if m.type=="error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: "+str(e)[:300]))
    pg.goto("http://127.0.0.1:8001/", wait_until="networkidle")
    # configure: CraxGPT provider + key + name, skip onboarding
    pg.evaluate("""() => {
      const s = { onboarded:true, name:'Bunny', provider:'crax', keys:{groq:'',crax:'crk_live_test'},
                  personaId:'sonnet-4-6', effort:'low', theme:'light',
                  model:{groq:'llama-3.3-70b-versatile',crax:'qwen3.8-max',puter:'claude-haiku-4-5'} };
      localStorage.setItem('claude.settings.v2', JSON.stringify(s));
    }""")
    pg.reload(wait_until="networkidle"); pg.wait_for_timeout(400)
    pg.fill("#input", "Show me a markdown test")
    pg.wait_for_timeout(200)
    pg.screenshot(path="shots/10-typed.png")
    pg.press("#input", "Enter")
    pg.wait_for_timeout(1400)
    pg.screenshot(path="shots/11-streaming.png")
    pg.wait_for_timeout(2600)
    pg.screenshot(path="shots/12-done.png")
    print("assistant text:", pg.inner_text(".thread")[:300].replace("\n"," | "))
    # retry the picker positioning check with a chat open
    pg.click("#personaPill"); pg.wait_for_timeout(350)
    pg.screenshot(path="shots/13-picker-chat.png")
    print("ERRORS:", errs or "none")
    b.close()
