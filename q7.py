from playwright.sync_api import sync_playwright
import json

issues = []; out = {}; bodies = []
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.on("pageerror", lambda e: issues.append("pageerror " + str(e)[:160]))
    pg.on("console", lambda m: issues.append("console " + m.text[:120]) if m.type == "error" else None)

    def handle(route):
        bodies.append(route.request.url)
        route.fulfill(status=200, headers={"Content-Type": "text/event-stream"},
                      body='data: {"choices":[{"delta":{"content":"groq says hi"}}]}\n\ndata: [DONE]\n\n')
    pg.route("https://api.groq.com/**", handle)

    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(800)
    for l in ["Skip", "Continue Anyway"]:
        pg.evaluate("(l)=>{const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b)b.click();}", l)
        pg.wait_for_timeout(400)

    # legacy model now picked straight from the main list
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(300)
    pg.click('.cui-pop .cui-scroll .cui-row[data-id="opus-5"]'); pg.wait_for_timeout(400)
    out["chip"] = pg.inner_text('button[title="Change model"]').strip().replace("\n", " ")
    out["persisted"] = pg.evaluate("JSON.parse(localStorage.getItem('bunny-auth')||'{}').state?.personaId")
    out["effort"] = pg.evaluate("localStorage.getItem('cui.effort')")

    # groq chat still on the groq endpoint
    pg.evaluate("()=>window.__cui.settings.getState().set({provider:'groq', apiKey:'gsk_fake_key_for_tests_1234567890', onboarded:true})")
    pg.fill("textarea", "hello groq"); pg.keyboard.press("Enter"); pg.wait_for_timeout(2200)
    out["groq_urls"] = [u for u in bodies]
    out["groq_bubble"] = pg.evaluate("()=>document.body.innerText.includes('groq says hi')")

    # puter still selectable and still short-circuits to the puter path
    out["puter_option"] = pg.evaluate("""()=>{const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='Puter.js (free)'); return !!b}""")
    out["provider_after"] = pg.evaluate("()=>window.__cui.settings.getState().provider")
    b.close()

print(json.dumps(out, indent=1))
print("ISSUES:", issues[:6], "count", len(issues))
