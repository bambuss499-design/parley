from playwright.sync_api import sync_playwright
import json
bodies=[]
issues=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.on("pageerror", lambda e: issues.append("pageerror "+str(e)[:250]))
    def handle(route):
        bodies.append(route.request.post_data)
        route.fulfill(status=200, headers={"Content-Type":"text/event-stream"},
                      body='data: {"choices":[{"delta":{"content":"ok"}}]}\n\ndata: [DONE]\n\n')
    pg.route("https://api.groq.com/**", handle)
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(900)
    for label in ["Skip","Continue Anyway"]:
        pg.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
        pg.wait_for_timeout(500)
    pg.evaluate("""() => window.__cui.settings.getState().set({provider:'groq', apiKey:'gsk_fake', personaId:'mythos-5-2', onboarded:true})""")
    pg.fill("textarea", "hello there"); pg.keyboard.press("Enter"); pg.wait_for_timeout(2600)
    for body in [x for x in bodies if x]:
        j=json.loads(body)
        sys = j["messages"][0]["content"]
        if "Mythos" in sys or len(sys) > 400:
            print("MODEL:", j.get("model"))
            print("SYSTEM[0:220]:", sys[:220].replace("\n"," "))
            print("→ Mythos persona applied:", "Mythos 5.2" in sys)
            break
    else:
        print("bodies seen:", [json.loads(x)['messages'][0]['content'][:60] for x in bodies])
    print("ISSUES:", issues or "none")
    b.close()
