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
    print("chip:", pg.inner_text('button[title="Change model"]').strip().replace("\n"," "))
    # pick Opus 5.5 from the main list -> effort should snap to Medium
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(400)
    pg.click('.cui-pop .cui-row[data-id="opus-5-5"]'); pg.wait_for_timeout(500)
    print("after Opus 5.5 -> chip:", pg.inner_text('button[title="Change model"]').strip().replace("\n"," "))
    # pick Fable 5.2 -> High
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(350)
    pg.click('.cui-pop .cui-row[data-id="fable-5-2"]'); pg.wait_for_timeout(500)
    print("after Fable 5.2 -> chip:", pg.inner_text('button[title="Change model"]').strip().replace("\n"," "))
    # the persona identity reaches the request
    pg.evaluate("""() => window.__cui.settings.getState().set({provider:'groq', apiKey:'gsk_fake', onboarded:true})""")
    pg.fill("textarea","hi"); pg.keyboard.press("Enter"); pg.wait_for_timeout(2200)
    for body in [x for x in bodies if x]:
        j=json.loads(body)
        if j["messages"][0]["role"]=="system" and "Fable" in j["messages"][0]["content"]:
            print("system prompt:", j["messages"][0]["content"][:60].replace("\n"," "), "| max_tokens:", j.get("max_tokens")); break
    pg.screenshot(path="shots/92-final.png")
    print("ISSUES:", issues or "none")
    b.close()
