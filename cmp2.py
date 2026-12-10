from playwright.sync_api import sync_playwright
for port,name in [(8002,"ORIGINAL"),(8000,"PATCHED")]:
    issues=[]
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={"width":1440,"height":900})
        pg.on("pageerror", lambda e: issues.append(str(e)[:60]))
        for r in ["/", "/store", "/hub", "/cli"]:
            pg.goto(f"http://127.0.0.1:{port}{r}", wait_until="networkidle"); pg.wait_for_timeout(900)
        print(f"{name}: pageerrors={len(issues)}", issues[:2])
        b.close()
