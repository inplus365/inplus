"""임시: findsr.kr 금리표 3페이지의 원본/렌더링 HTML 저장 (구조 확인용)."""
import os, urllib.request
from playwright.sync_api import sync_playwright
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "rates", "raw")
os.makedirs(OUT, exist_ok=True)
PAGES = [("apt", "https://findsr.kr/new1/board_ver3_view_test9.html"),
         ("js", "https://findsr.kr/new1/js.html"),
         ("op", "https://findsr.kr/new1/op.html")]
for name, url in PAGES:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (inplus rates bot)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        open(os.path.join(OUT, name + ".raw.html"), "wb").write(r.read())
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    for name, url in PAGES:
        pg.goto(url, wait_until="networkidle", timeout=60000)
        pg.wait_for_timeout(3000)
        open(os.path.join(OUT, name + ".rendered.html"), "w", encoding="utf-8").write(pg.content())
    b.close()
print("ok")
