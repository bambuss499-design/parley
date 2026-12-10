from playwright.sync_api import sync_playwright
errs, reqfail = [], []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width":1440,"height":900})
    pg.on("console", lambda m: errs.append(f"{m.type}: {m.text[:200]}") if m.type in ("error","warning") else None)
    pg.on("requestfailed", lambda r: reqfail.append(f"{r.url[:120]} -> {r.failure}"))
    pg.goto("http://127.0.0.1:8000/", wait_until="networkidle", timeout=45000)
    pg.wait_for_timeout(2500)
    print("TITLE:", pg.title())
    print("ROOT HTML LEN:", len(pg.inner_html("#root")) if pg.query_selector("#root") else "no #root")
    print("BODY TEXT:", " | ".join(pg.inner_text("body").split("\n")[:14]))
    pg.screenshot(path="preview-check.png", full_page=False)
    b.close()
print("\n-- console errors/warnings --"); [print(" ", e) for e in errs[:12]] or print("  none")
print("-- failed requests --"); [print(" ", r) for r in reqfail[:12]] or print("  none")
