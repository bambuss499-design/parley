from playwright.sync_api import sync_playwright
import json

issues = []
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.on("pageerror", lambda e: issues.append("pageerror " + str(e)[:160]))
    pg.on("console", lambda m: issues.append("console " + m.text[:160]) if m.type == "error" else None)

    requests = []
    def handle(route):
        requests.append((route.request.url, route.request.post_data or ""))
        route.fulfill(status=200, headers={"Content-Type": "text/event-stream"},
                      body='data: {"choices":[{"delta":{"content":"hello from crax"}}]}\n\ndata: [DONE]\n\n')
    pg.route("**/api/crax/**", handle)

    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(900)
    for label in ["Skip", "Continue Anyway"]:
        pg.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
        pg.wait_for_timeout(450)

    # ── 1. main list ────────────────────────────────────────────────────────
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(350)
    out["main_rows"] = pg.eval_on_selector_all(".cui-pop .cui-scroll .cui-row", "els=>els.map(e=>e.dataset.id)")
    out["main_count"] = len(out["main_rows"])
    out["main_tags"] = pg.eval_on_selector_all(".cui-pop .cui-scroll .cui-tag", "els=>els.map(e=>e.textContent)")
    geo = pg.evaluate("""() => {
      const pop=document.querySelector('.cui-pop'), sc=document.querySelector('.cui-scroll');
      const eff=document.querySelector('[data-sub=effort]').getBoundingClientRect();
      const more=document.querySelector('[data-sub=more]').getBoundingClientRect();
      return {popH:pop.getBoundingClientRect().height, popTop:pop.getBoundingClientRect().top,
              scrollH:sc.scrollHeight, clientH:sc.clientHeight, scrollable:sc.scrollHeight>sc.clientHeight+2,
              effVisible:eff.top>=0&&eff.bottom<=innerHeight, moreVisible:more.top>=0&&more.bottom<=innerHeight,
              moreBottom:more.bottom, vh:innerHeight};
    }""")
    out["geometry"] = geo
    pg.screenshot(path="/home/user/shots/100-main-14.png")

    # scrolled to the bottom of the list
    pg.evaluate("() => { const s=document.querySelector('.cui-scroll'); s.scrollTop=s.scrollHeight; }")
    pg.wait_for_timeout(200)
    pg.screenshot(path="/home/user/shots/101-main-14-scrolled.png")
    out["last_row_visible_after_scroll"] = pg.evaluate("""() => {
      const s=document.querySelector('.cui-scroll'), r=[...s.querySelectorAll('.cui-row')].pop();
      const a=r.getBoundingClientRect(), c=s.getBoundingClientRect();
      return a.top>=c.top-1 && a.bottom<=c.bottom+1; }""")

    # ── 2. Mythos flyout + tag ──────────────────────────────────────────────
    pg.click('[data-sub="more"]'); pg.wait_for_timeout(350)
    out["more_rows"] = pg.eval_on_selector_all(".cui-sub .cui-row", "els=>els.map(e=>e.dataset.id)")
    out["more_tags"] = pg.eval_on_selector_all(".cui-sub .cui-tag", "els=>els.map(e=>e.textContent.trim())")
    out["mythos_row_text"] = pg.inner_text('.cui-sub .cui-row[data-id="mythos-5-2"]').replace("\n", " | ")
    pg.screenshot(path="/home/user/shots/102-mythos-tag.png")
    pg.keyboard.press("Escape"); pg.keyboard.press("Escape"); pg.wait_for_timeout(200)

    # ── 3. settings → CraxGPT ───────────────────────────────────────────────
    pg.evaluate("""() => { const btns=[...document.querySelectorAll('button')];
        const s=[...document.querySelectorAll('button,[role=button]')].find(x=>x.getAttribute('aria-label')==='Settings'||x.title==='Settings');
        if(s) s.click(); }""")
    pg.wait_for_timeout(500)
    out["provider_buttons"] = pg.evaluate("""() => [...document.querySelectorAll('button')]
        .map(b=>b.textContent.trim()).filter(t=>['Groq (your key)','Puter.js (free)','CraxGPT'].includes(t))""")
    clicked = pg.evaluate("""() => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='CraxGPT'); if(b){b.click(); return true;} return false; }""")
    pg.wait_for_timeout(400)
    out["crax_card_clicked"] = clicked
    out["settings_labels"] = pg.evaluate("""() => [...document.querySelectorAll('span,label,p')]
        .map(e=>e.textContent.trim()).filter(t=>/CraxGPT|Test key|Model id|Groq API key/.test(t)).slice(0,8)""")
    out["key_placeholder"] = pg.evaluate("""() => { const i=[...document.querySelectorAll('input[type=password]')].pop(); return i?i.placeholder:null; }""")
    pg.screenshot(path="/home/user/shots/103-settings-crax.png")

    # test-key button with a bogus key -> graceful error, no crash
    pg.evaluate("""() => { const i=[...document.querySelectorAll('input[type=password]')].pop();
        const set=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;
        set.call(i,'crk_live_bogus_key_000000'); i.dispatchEvent(new Event('input',{bubbles:true})); }""")
    pg.evaluate("""() => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.includes('Test key')); if(b) b.click(); }""")
    pg.wait_for_timeout(2500)
    out["test_result_text"] = pg.evaluate("""() => [...document.querySelectorAll('p,span')]
        .map(e=>e.textContent.trim()).filter(t=>/CraxGPT models|models|Checking|key works/.test(t) && t.length<90).slice(0,4)""")
    pg.screenshot(path="/home/user/shots/104-settings-crax-test.png")

    # save via the store the way the card does, then chat through crax
    pg.evaluate("""() => window.__cui.settings.getState().set({provider:'crax', apiKey:'crk_live_bogus_key_000000', customModel:'crax-max', onboarded:true, settingsOpen:false})""")
    pg.wait_for_timeout(300)
    pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
    pg.fill("textarea", "hello crax"); pg.keyboard.press("Enter"); pg.wait_for_timeout(2000)
    out["chat_requests"] = [(u.split("8000")[-1], d[:120]) for u, d in requests]
    out["bubble"] = pg.evaluate("""() => { const t=[...document.querySelectorAll('div,p')].map(e=>e.textContent).filter(x=>x.includes('hello from crax')); return t.length>0; }""")
    out["provider_saved"] = pg.evaluate("() => JSON.parse(localStorage.getItem('bunny-auth')||'{}').state?.provider")
    pg.screenshot(path="/home/user/shots/105-crax-chat.png")
    b.close()

print(json.dumps(out, indent=1)[:3000])
print("\nISSUES:", issues[:8], "count", len(issues))
