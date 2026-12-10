from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
    msgs=[]
    pg.on("console", lambda m: msgs.append(f"{m.type}: {m.text[:400]}"))
    pg.on("pageerror", lambda e: msgs.append("PAGEERROR: "+str(e)[:600]))
    pg.on("requestfailed", lambda r: msgs.append("REQFAIL "+r.url[:120]+" "+(r.failure or "")))
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle")
    pg.wait_for_timeout(800)
    for m in msgs: print(m)
    print("modalLayer html len:", len(pg.inner_html("#modalLayer")))
    pg.screenshot(path="shots/diag.png")
    b.close()
