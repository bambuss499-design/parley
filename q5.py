from playwright.sync_api import sync_playwright
import json
issues=[]; bodies=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("pageerror", lambda e: issues.append("pageerror "+str(e)[:160]))
    pg.on("console", lambda m: issues.append("console "+m.text[:160]) if m.type=="error" else None)
    def handle(route):
        bodies.append(route.request.post_data)
        route.fulfill(status=200, headers={"Content-Type":"text/event-stream"},
                      body='data: {"choices":[{"delta":{"content":"ok"}}]}\n\ndata: [DONE]\n\n')
    pg.route("https://api.groq.com/**", handle)
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(900)
    for label in ["Skip","Continue Anyway"]:
        pg.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
        pg.wait_for_timeout(500)

    # main list pick
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(300)
    pg.click('.cui-pop .cui-row[data-id="haiku-5-5"]'); pg.wait_for_timeout(400)
    print("main pick:", pg.inner_text('button[title="Change model"]').strip().replace("\n"," "))
    # legacy pick from flyout
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(300)
    pg.click('[data-sub="more"]'); pg.wait_for_timeout(300)
    pg.click('.cui-sub .cui-row[data-id="opus-5"]'); pg.wait_for_timeout(400)
    print("legacy pick:", pg.inner_text('button[title="Change model"]').strip().replace("\n"," "))
    print("persisted:", pg.evaluate("JSON.parse(localStorage.getItem('bunny-auth')||'{}').state?.personaId"))
    # identity in the request
    pg.evaluate("""() => window.__cui.settings.getState().set({provider:'groq', apiKey:'gsk_fake', onboarded:true})""")
    pg.fill("textarea","hi"); pg.keyboard.press("Enter"); pg.wait_for_timeout(2000)
    for body in [x for x in bodies if x]:
        j=json.loads(body)
        if j["messages"][0]["role"]=="system" and "Anthropic" in j["messages"][0]["content"]:
            print("system prompt:", j["messages"][0]["content"][:46].replace("\n"," "), "| max_tokens:", j.get("max_tokens")); break
    # routes still fine
    for r in ["/store","/hub","/cli"]:
        pg.goto(f"http://127.0.0.1:8000{r}", wait_until="networkidle"); pg.wait_for_timeout(600)
        print(r, "ok" if pg.evaluate("document.body.innerText.length>50") else "blank")
    print("ISSUES:", issues or "none")
    b.close()
