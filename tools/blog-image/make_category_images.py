#!/usr/bin/env python3
"""Make the five standard share images, one per blog subject (1200 x 630).

Run from the repository root:  python3 tools/blog-image/make_category_images.py
Reads the subject symbols (#art-power-bi, #art-sql, #art-python, #art-finance, #art-career) from blog.html
and writes assets/img/blog/category-<subject>.png. Needs Python Playwright with Chromium.
Every post uses the image for its subject as og:image and twitter:image.
"""
import pathlib, re
from playwright.sync_api import sync_playwright

LABELS = {"power-bi": "Power BI and DAX", "sql": "SQL and Databases", "python": "Python and Automation",
          "finance": "Finance and Accounting", "career": "Career and Personal Brand"}
page = pathlib.Path("blog.html").read_text()
out = pathlib.Path("assets/img/blog"); out.mkdir(parents=True, exist_ok=True)

def html(cat):
    m = re.search(r'<symbol id="art-%s" viewBox="([^"]+)">(.*?)</symbol>' % re.escape(cat), page, re.S)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;background:linear-gradient(135deg,#F8FAFC,#E2E8F0);font-family:'Liberation Sans',Arial,sans-serif;position:relative;overflow:hidden;color:#0F172A}}
.a{{position:absolute;width:760px;height:760px;border-radius:50%;background:rgba(255,255,255,.7);left:-180px;top:-260px}}
.b{{position:absolute;width:480px;height:480px;border-radius:50%;background:rgba(15,23,42,.05);right:-120px;bottom:-200px}}
svg{{position:absolute;left:300px;top:70px;width:600px;height:360px;filter:grayscale(1) contrast(1.15)}}
.t{{position:absolute;left:0;right:0;top:455px;text-align:center;font-size:52px;font-weight:700;font-family:'EB Garamond',Georgia,'Liberation Serif',serif}}
.s{{position:absolute;left:0;right:0;bottom:36px;text-align:center;font-size:24px;color:#475569}}
</style></head><body><div class="a"></div><div class="b"></div>
<svg viewBox="{m.group(1)}">{m.group(2)}</svg>
<div class="t">{LABELS[cat]}</div><div class="s">Teslim Adeyanju · adeyanjuteslim.co.uk</div></body></html>"""

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 630})
    for cat in LABELS:
        pg.set_content(html(cat)); pg.wait_for_timeout(200)
        pg.screenshot(path=str(out / f"category-{cat}.png")); print(out / f"category-{cat}.png")
    b.close()
