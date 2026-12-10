from playwright.sync_api import sync_playwright
import json
issues=[]; bodies=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("pageerror", lambda e: issues.append("pageerror "+str(e)[:200]))
    pg.on("console", lambda m: issues.append("console "+m.text[:200]) if m.type=="error" else None)
    def handle(route):
        bodies.append(route.request.post_data)
        route.fulfill(status=200, headers={"Content-Type":"text/event-stream"},
                      body='data: {"choices":[{"delta":{"content":"ok"}}]}\n\ndata: [DONE]\n\n')
    pg.route("https://api.groq.com/**", handle)
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(900)
    for label in ["Skip","Continue Anyway"]:
        pg.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
        pg.wait_for_timeout(500)

    # full-screen shot of the flyout
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(350)
    pg.click('[data-sub="more"]'); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/85-more-full.png")

    # pick Mythos from More models
    pg.click('.cui-sub .cui-row[data-id="mythos-5-2"]'); pg.wait_for_timeout(600)
    print("closed:", pg.locator(".cui-pop").count()==0, "| chip:", pg.inner_text('button[title="Change model"]').strip())
    print("store:", pg.evaluate("window.__cui.settings.getState().personaId"))

    # effort changes the chip label too
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(300)
    pg.click('[data-sub="effort"]'); pg.wait_for_timeout(300)
    pg.click('.cui-sub [data-effort="high"]'); pg.wait_for_timeout(300)
    print("effort row:", pg.inner_text('.cui-pop [data-effort-label]'), "| chip:", pg.inner_text('button[title="Change model"]').strip())
    pg.keyboard.press("Escape")

    # effort really reaches the request
    pg.evaluate("""() => window.__cui.settings.getState().set({provider:'groq', apiKey:'gsk_fake', onboarded:true})""")
    pg.fill("textarea","hi"); pg.keyboard.press("Enter"); pg.wait_for_timeout(2200)
    for body in [x for x in bodies if x]:
        j=json.loads(body)
        if "Mythos" in j["messages"][0]["content"]:
            print("request max_tokens:", j.get("max_tokens"), "| mythos persona:", True); break

    # mobile
    m=b.new_page(viewport={"width":390,"height":844})
    m.goto("http://127.0.0.1:8000/", wait_until="networkidle"); m.wait_for_timeout(900)
    for label in ["Skip","Continue Anyway"]:
        m.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
        m.wait_for_timeout(500)
    m.click('button[title="Change model"]'); m.wait_for_timeout(350)
    m.click('[data-sub="more"]'); m.wait_for_timeout(350)
    m.screenshot(path="shots/86-mobile-more.png")
    print("mobile submenu box:", m.evaluate("(()=>{const r=document.querySelector('.cui-sub').getBoundingClientRect();return [Math.round(r.left),Math.round(r.right),Math.round(r.top),Math.round(r.bottom)]})()"))
    print("ISSUES:", issues or "none")
    b.close()
