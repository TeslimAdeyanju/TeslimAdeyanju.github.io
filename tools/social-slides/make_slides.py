#!/usr/bin/env python3
"""Make the TikTok picture slides for a blog post.

Run from the repository root, after the post and its drawing exist:
  python3 tools/social-slides/make_slides.py <slug>

Slide text is tools/social-slides/text/<slug>.json, a list of 2 to 4 slides about the
post's one key point (4 at most, at Teslim's request), the last one crediting the episode:
  {"title": "...", "text": "...", "art": "<name>"}
"text" and "art" are optional. "art" is a drawing in tools/blog-image/art/ (without .svg);
the first slide normally uses the post's own drawing.
It writes 1080 x 1920 JPG files to assets/img/social/<slug>/1.jpg, 2.jpg and so on.
JPG, because TikTok does not take PNG. Colours follow the post's subject.
Needs Python Playwright with Chromium, and Pillow.
"""
import base64, html, json, pathlib, re, sys
from playwright.sync_api import sync_playwright
from PIL import Image

BLOG = pathlib.Path("tools/blog-image")
# subject: (background, quiet shapes, accent), the same as make_post_images.py
COLOURS = {
    "career":   ("#FDEEEC", "#F3CDC9", "#BE123C"),
    "power-bi": ("#FDF5DC", "#EEDCA3", "#B45309"),
    "python":   ("#E8F6EF", "#BBDFCD", "#047857"),
    "finance":  ("#F0ECFC", "#D3C8F2", "#6D28D9"),
    "sql":      ("#E8F0FD", "#BFD3F5", "#1D4ED8"),
}

def font(w):
    data = base64.b64encode((BLOG / f"fonts/eb-garamond-latin-{w}-normal.woff2").read_bytes()).decode()
    return f"@font-face{{font-family:G;font-weight:{w};src:url(data:font/woff2;base64,{data})}}"

FONTS = font(400) + font(600)

def page(slide, number, total, colours):
    bg, mid, ac = colours
    art = (BLOG / f"art/{slide['art']}.svg").read_text() if slide.get("art") else ""
    text = f"<p>{html.escape(slide['text'])}</p>" if slide.get("text") else ""
    # TikTok covers the right edge and the bottom of the screen with its own buttons and
    # caption, so the content box keeps clear of both
    return f"""<!doctype html><meta charset="utf-8"><style>{FONTS}
*{{margin:0;box-sizing:border-box}}
body{{--ink:#0F172A;--paper:#FFFFFF;--mid:{mid};--ac:{ac};width:1080px;height:1920px;background:{bg};color:var(--ink);font-family:G;overflow:hidden}}
main{{position:absolute;left:90px;top:190px;width:820px;height:1250px;display:flex;flex-direction:column;justify-content:center;gap:52px}}
h1{{font-size:{104 if number == 1 else 88}px;line-height:1.05;font-weight:600;letter-spacing:-.015em;text-wrap:balance}}
p{{font-size:{52 if art else 64}px;line-height:1.3}}
svg{{width:820px;height:688px;overflow:visible;font-family:G;font-weight:600}}
i{{display:block;width:120px;height:12px;background:var(--ac)}}
footer{{position:absolute;left:90px;top:1490px;font-size:34px}}
</style><main><i></i><h1>{html.escape(slide['title'])}</h1>{text}{art}</main>
<footer>Teslim Adeyanju, adeyanjuteslim.co.uk &nbsp; {number} of {total}</footer>"""

slug = sys.argv[1]
subject = re.search(r'data-subject="([a-z-]+)"', pathlib.Path(f"blog/{slug}.html").read_text()).group(1)
slides = json.loads(pathlib.Path(f"tools/social-slides/text/{slug}.json").read_text())
assert 2 <= len(slides) <= 4, "use 2 to 4 slides"
out = pathlib.Path(f"assets/img/social/{slug}")
out.mkdir(parents=True, exist_ok=True)
for old in out.glob("*.jpg"):  # a shorter new set must not leave old slides behind
    old.unlink()
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    for n, slide in enumerate(slides, 1):
        pg.set_content(page(slide, n, len(slides), COLOURS[subject]))
        pg.evaluate("document.fonts.ready")
        fits = pg.evaluate("(()=>{const m=document.querySelector('main');return m.scrollHeight<=m.clientHeight&&m.firstElementChild.getBoundingClientRect().top>=189})()")
        assert fits, f"slide {n}: too much text"
        png = out / f"{n}.png"
        pg.screenshot(path=str(png))
        Image.open(png).convert("RGB").save(out / f"{n}.jpg", quality=90)
        png.unlink()
        print(out / f"{n}.jpg")
    b.close()
