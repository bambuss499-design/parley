from playwright.sync_api import sync_playwright

def run(provider, key, shot):
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
        errs=[]
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        pg.goto("http://127.0.0.1:8000/", wait_until="networkidle")
        pg.evaluate("""(s) => localStorage.setItem('claude.settings.v2', JSON.stringify(s))""",
            {"onboarded":True,"name":"Bunny","provider":provider,
             "keys":{"groq":key if provider=="groq" else "","crax":key if provider=="crax" else ""},
             "personaId":"sonnet-4-6","effort":"low","theme":"light",
             "model":{"groq":"llama-3.3-70b-versatile","crax":"qwen3.8-max","puter":"claude-haiku-4-5"}})
        pg.reload(wait_until="networkidle"); pg.wait_for_timeout(300)
        pg.fill("#input","ping"); pg.press("#input","Enter")
        pg.wait_for_timeout(6000)
        txt = pg.inner_text(".thread")
        print(f"[{provider}] ->", txt.replace("\n"," | ")[:260])
        pg.screenshot(path=shot)
        if errs: print("   pageerrors:", errs)
        b.close()

run("crax", "crk_live_invalid_key", "shots/30-crax-401.png")
run("groq", "gsk_invalid_key", "shots/31-groq-401.png")
