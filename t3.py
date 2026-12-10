from playwright.sync_api import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={"width":1440,"height":900})
    pg=ctx.new_page()
    pg.on("console", lambda m: errs.append(f"{m.type}: {m.text[:300]}") if m.type=="error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: "+str(e)[:300]))
    pg.goto("http://127.0.0.1:8001/", wait_until="networkidle")
    pg.evaluate("""() => localStorage.setItem('claude.settings.v2', JSON.stringify({
        onboarded:true, name:'Bunny', provider:'crax', keys:{groq:'',crax:'crk_live_test'},
        personaId:'mythos-5-2', effort:'high', theme:'light',
        model:{groq:'llama-3.3-70b-versatile',crax:'qwen3.8-max',puter:'claude-haiku-4-5'}}))""")
    pg.reload(wait_until="networkidle"); pg.wait_for_timeout(300)
    pg.screenshot(path="shots/20-empty-final.png")
    # right-click the pill -> should open the PERSONA picker (task 2)
    pg.click("#personaPill", button="right"); pg.wait_for_timeout(350)
    print("picker open after right-click:", pg.locator(".popover").count()==1)
    pg.screenshot(path="shots/21-rightclick.png")
    # pick a legacy persona through More models
    pg.click('[data-sub="more"]'); pg.wait_for_timeout(250)
    pg.click('.submenu [data-persona="sonnet-3-7"]'); pg.wait_for_timeout(300)
    print("pill now:", pg.inner_text("#pillName"))
    # settings: confirm no model control outside settings
    pg.fill("#input","hello"); pg.wait_for_timeout(150)
    pg.press("#input","Enter"); pg.wait_for_timeout(3500)
    pg.screenshot(path="shots/22-after-chat.png")
    print("send hidden when idle:", pg.locator("#send").is_hidden())
    # dark mode
    pg.click("#userChip"); pg.wait_for_timeout(300)
    pg.click('[data-theme="dark"]'); pg.wait_for_timeout(300)
    pg.screenshot(path="shots/23-settings-dark.png")
    pg.click("#saveSettings"); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/24-dark-chat.png")
    pg.click("#personaPill"); pg.wait_for_timeout(300)
    pg.screenshot(path="shots/25-dark-picker.png")
    print("ERRORS:", errs or "none")
    b.close()
