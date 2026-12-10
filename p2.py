from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(900)
    for label in ["Skip","Continue Anyway"]:
        pg.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
        pg.wait_for_timeout(500)
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(450)
    pg.screenshot(path="shots/83-picker-tight.png", clip={"x":700,"y":60,"width":520,"height":480})
    pg.click('[data-sub="more"]'); pg.wait_for_timeout(400)
    pg.screenshot(path="shots/84-more-tight.png", clip={"x":700,"y":60,"width":740,"height":520})
    print("pop height:", pg.evaluate("Math.round(document.querySelector('.cui-pop').getBoundingClientRect().height)"))
    print("row pitch:", pg.evaluate("(() => { const r=[...document.querySelectorAll('.cui-pop > .cui-row')].map(x=>x.getBoundingClientRect().top); return r.map((v,i)=> i? Math.round(v-r[i-1]):0).slice(1); })()"))
    b.close()
