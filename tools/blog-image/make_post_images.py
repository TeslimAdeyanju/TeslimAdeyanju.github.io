#!/usr/bin/env python3
"""Make the images for blog posts: one drawing per post, about that post's own idea.

Run from the repository root:
  python3 tools/blog-image/make_post_images.py            every post that has a drawing
  python3 tools/blog-image/make_post_images.py <slug>     one post

The drawing is tools/blog-image/art/<slug>.svg (viewBox 0 0 560 470). Colour it only with
var(--ink), var(--ac) (subject accent), var(--mid) (quiet shapes) and var(--paper).
The title and subject are read from blog/<slug>.html. It writes to assets/img/blog/:
  <slug>.png       1200 x 630 share image: title and drawing (og:image, twitter:image)
  <slug>-card.png  1200 x 630 drawing only, for the card on blog.html
Needs Python Playwright with Chromium, and Pillow.
"""
import base64, html, pathlib, re, sys
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = pathlib.Path("tools/blog-image")
OUT = pathlib.Path("assets/img/blog")
# subject: (background, quiet shapes, accent)
COLOURS = {
    "career":   ("#FDEEEC", "#F3CDC9", "#BE123C"),
    "power-bi": ("#FDF5DC", "#EEDCA3", "#B45309"),
    "python":   ("#E8F6EF", "#BBDFCD", "#047857"),
    "finance":  ("#F0ECFC", "#D3C8F2", "#6D28D9"),
    "sql":      ("#E8F0FD", "#BFD3F5", "#1D4ED8"),
}
def font(w):
    data = base64.b64encode((HERE / f"fonts/eb-garamond-latin-{w}-normal.woff2").read_bytes()).decode()
    return f"@font-face{{font-family:G;font-weight:{w};src:url(data:font/woff2;base64,{data})}}"
FONTS = font(400) + font(600)

def page(slug, card):
    file = pathlib.Path(f"blog/{slug}.html")
    if file.exists():
        post = file.read_text()
        title = html.unescape(re.search(r'<h1 class="hero-title">(.*?)</h1>', post, re.S).group(1).strip())
        cat = re.search(r'data-subject="([a-z-]+)"', post).group(1)
    else:  # an older post hosted outside this repository: only its card on blog.html is ours
        title = ""
        cat = re.search(r'/%s"[^>]*data-cat="([a-z-]+)"' % re.escape(slug), pathlib.Path("blog.html").read_text()).group(1)
    bg, mid, ac = COLOURS[cat]
    art = (HERE / f"art/{slug}.svg").read_text()
    size = 68 if len(title) < 46 else 60
    text = "" if card else f'<h1>{html.escape(title)}</h1><p>Teslim Adeyanju<br>adeyanjuteslim.co.uk</p>'
    place = "left:320px;top:80px" if card else "right:52px;top:80px"
    return f"""<!doctype html><meta charset="utf-8"><style>{FONTS}
*{{margin:0;box-sizing:border-box}}
body{{--ink:#0F172A;--paper:#FFFFFF;--mid:{mid};--ac:{ac};width:1200px;height:630px;background:{bg};color:var(--ink);font-family:G;position:relative;overflow:hidden}}
h1{{position:absolute;left:64px;top:76px;width:500px;font-size:{size}px;line-height:1.04;font-weight:600;letter-spacing:-.015em;text-wrap:balance}}
p{{position:absolute;left:64px;bottom:58px;font-size:27px;line-height:1.3}}
svg{{position:absolute;{place};width:560px;height:470px;overflow:visible;font-family:G;font-weight:600}}
</style>{text}{art}"""

slugs = sys.argv[1:] or sorted(f.stem for f in (HERE / "art").glob("*.svg")
    if pathlib.Path(f"blog/{f.stem}.html").exists() or f"/{f.stem}\"" in pathlib.Path("blog.html").read_text())
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1200, "height": 630})
    for slug in slugs:
        for card in ((False, True) if pathlib.Path(f"blog/{slug}.html").exists() else (True,)):
            pg.set_content(page(slug, card))
            pg.evaluate("document.fonts.ready")
            if not card:
                # the title must stay clear of the name line and of the drawing
                r = pg.evaluate("(()=>{const h=document.querySelector('h1').getBoundingClientRect(),p=document.querySelector('p').getBoundingClientRect();return [h.bottom,p.top]})()")
                assert r[0] < r[1] - 16, f"{slug}: title too long for the image"
            path = OUT / f"{slug}{'-card' if card else ''}.png"
            pg.screenshot(path=str(path))
            Image.open(path).convert("RGB").quantize(128, dither=Image.Dither.NONE).save(path, optimize=True)  # flat colours, small file
            print(path)
    b.close()
