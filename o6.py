from playwright.sync_api import sync_playwright
import json
issues=[]
captured={}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("pageerror", lambda e: issues.append("pageerror "+str(e)[:250]))
    pg.on("console", lambda m: issues.append("console "+m.text[:250]) if m.type=="error" else None)

    def handle(route):
        captured['body']=route.request.post_data
        sse = "".join([
          'data: {"choices":[{"delta":{"content":"The persona is live."}}]}\n\n',
          'data: [DONE]\n\n'])
        route.fulfill(status=200, headers={"Content-Type":"text/event-stream"}, body=sse)
    pg.route("https://api.groq.com/**", handle)

    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(900)
    for label in ["Skip","Continue Anyway"]:
        pg.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
        pg.wait_for_timeout(500)

    # make the app callable: fake groq key, Mythos persona
    pg.evaluate("""() => window.__cui.settings.getState().set({provider:'groq', apiKey:'gsk_fake', personaId:'mythos-5-2', onboarded:true})""")
    pg.wait_for_timeout(300)
    pg.fill("textarea", "hello there")
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(2500)
    body = captured.get('body')
    if body:
        j=json.loads(body)
        sysmsg = j["messages"][0]["content"][:140].replace("\n"," ")
        print("request model:", j.get("model"))
        print("system prompt:", sysmsg)
        print("MYTHOS persona in play:", "Mythos 5.2" in j["messages"][0]["content"])
    else:
        print("NO REQUEST CAPTURED")
    print("reply in thread:", "The persona is live." in pg.inner_text("body"))
    print("any 'restricted/locked' toast:", "restricted" in pg.inner_text("body").lower())

    # theme check
    pg.evaluate("""() => { document.body.classList.remove('theme-classic'); document.body.classList.add('theme-midnight'); }""")
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/68-picker-midnight.png")
    pg.keyboard.press("Escape")
    pg.evaluate("""() => { document.body.classList.remove('theme-midnight'); document.body.classList.add('theme-matrix'); }""")
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/69-picker-matrix.png")
    print("ISSUES:", issues or "none")
    b.close()
