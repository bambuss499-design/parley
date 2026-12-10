from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle"); pg.wait_for_timeout(900)
    for label in ["Skip","Continue Anyway"]:
        pg.evaluate("""(l) => { const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===l); if(b) b.click(); }""", label)
        pg.wait_for_timeout(500)
    pg.click('button[title="Change model"]'); pg.wait_for_timeout(350)
    pg.click('[data-sub="more"]'); pg.wait_for_timeout(400)
    clipped = pg.evaluate("[...document.querySelectorAll('.cui-sub .cui-desc')].filter(d=>d.scrollWidth>d.clientWidth+1).length")
    print("truncated descriptions:", clipped)
    pg.screenshot(path="shots/95-flyout-final.png", clip={"x":1120,"y":370,"width":320,"height":520})
    pg.keyboard.press("Escape")
    pg.screenshot(path="shots/96-picker-final.png", clip={"x":740,"y":180,"width":440,"height":360})
    b.close()
