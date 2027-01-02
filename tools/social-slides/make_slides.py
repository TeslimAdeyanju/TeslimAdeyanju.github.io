#!/usr/bin/env python3
"""Make the TikTok picture slides for a blog post.

Run from the repository root, after the post and its drawing exist:
  python3 tools/social-slides/make_slides.py <slug>

Slide text is tools/social-slides/text/<slug>.json, a list of 2 to 8 slides about the
post's one key point (4 is the usual length, more when the detail needs it), the last one sending people to the
website. No podcast details: those are in the post.
  {"title": "...", "text": "...", "points": [["Lead", "detail"], ...], "art": "<name>"}
Add "detail": true for a slide of full notes: smaller text, so that steps, examples and wording
to copy all fit (he asked for detailed notes that people can act on, 2 January 2027).
All but "title" are optional. "text" can also be a list of paragraphs. The slides are mainly
written information, at Teslim's request: use at most one small drawing in the whole set, and
only where it explains the fact. "art" is a drawing in tools/blog-image/art/ (without .svg).
It writes 1080 x 1920 JPG files to assets/img/social/<slug>/1.jpg, 2.jpg and so on.
Everything is centred and longer text is justified, at Teslim's request.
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

# The foot of every slide: only the website address, at Teslim's request, with the slide
# number under it so that he can upload the slides in the right order.
SIGNATURE = "adeyanjuteslim.co.uk"

# Smaller type for slides of full notes ("detail": true), still about 15px on a phone screen
DETAIL = """
main{gap:30px}
h1{font-size:76px}
p{font-size:43px;line-height:1.27}
section{padding-top:18px}
section+section{margin-top:-8px}
h2{font-size:47px;margin-bottom:4px}
"""

def page(slide, number, colours):
    bg, mid, ac = colours
    art = (BLOG / f"art/{slide['art']}.svg").read_text() if slide.get("art") else ""
    paragraphs = slide.get("text", [])
    if isinstance(paragraphs, str):
        paragraphs = [paragraphs]
    text = "".join(f"<p>{html.escape(t)}</p>" for t in paragraphs)
    # Each point is a bold lead with its detail under it, separated by hairlines
    points = "".join(f"<section><h2>{html.escape(a)}</h2><p>{html.escape(b)}</p></section>"
                     for a, b in slide.get("points", []))
    # TikTok covers the right edge and the bottom of the screen with its own buttons and
    # caption, so the content box keeps clear of both
    return f"""<!doctype html><meta charset="utf-8"><style>{FONTS}
*{{margin:0;box-sizing:border-box}}
body{{--ink:#0F172A;--paper:#FFFFFF;--mid:{mid};--ac:{ac};width:1080px;height:1920px;background:{bg};color:var(--ink);font-family:G;overflow:hidden}}
main{{position:absolute;left:130px;top:190px;width:820px;height:1180px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:44px}}
h1{{font-size:{100 if number == 1 else 84}px;line-height:1.05;font-weight:600;letter-spacing:-.015em;text-align:center;text-wrap:balance}}
p{{font-size:{50 if art or points else 58}px;line-height:1.3;width:100%;text-align:justify;text-align-last:center;text-wrap:pretty}}
p.short{{text-align:center;text-wrap:balance}}
section{{width:100%;border-top:3px solid var(--mid);padding-top:26px}}
section+section{{margin-top:-8px}}
h2{{font-size:56px;line-height:1.15;font-weight:600;color:var(--ac);text-align:center;margin-bottom:8px}}
svg{{width:540px;height:453px;flex:none;overflow:visible;font-family:G;font-weight:600}}
i{{display:block;width:120px;height:12px;background:var(--ac)}}
footer{{position:absolute;left:0;width:1080px;top:1450px;text-align:center;font-size:42px;font-weight:600}}
footer b{{display:block;margin-top:14px;font-size:56px;line-height:1;color:var(--ac)}}
{DETAIL if slide.get("detail") else ""}</style><main><i></i><h1>{html.escape(slide['title'])}</h1>{text}{points}{art}</main>
<footer>{SIGNATURE}<b>{number}</b></footer>"""

# Text of one or two lines is centred. Longer text is justified, at the size (up to 12px
# smaller, or 3px on slides of full notes) that leaves the smallest gaps between words.
ALIGN = """() => document.querySelectorAll('p').forEach(p => {
  const full = parseFloat(getComputedStyle(p).fontSize), node = p.firstChild;
  if (p.offsetHeight < 2.5 * 1.3 * full) { p.className = 'short'; return; }
  p.style.textAlign = p.style.textAlignLast = 'left';
  let best = [Infinity, full];
  for (let size = full; size >= full - (full < 45 ? 3 : 12); size--) {
    p.style.fontSize = size + 'px';
    const lines = {};  // top of the line: [right edge, spaces]
    for (const m of node.data.matchAll(/\\S+/g)) {
      const r = document.createRange();
      r.setStart(node, m.index); r.setEnd(node, m.index + m[0].length);
      const b = r.getBoundingClientRect(), k = Math.round(b.top);
      lines[k] = [b.right, k in lines ? lines[k][1] + 1 : 0];
    }
    const right = p.getBoundingClientRect().right;
    const gaps = Object.values(lines).slice(0, -1).map(([x, n]) => (right - x) / Math.max(n, 1) / size);
    const worst = Math.max(...gaps);
    if (worst < best[0] - 0.02) best = [worst, size];
  }
  p.style.fontSize = best[1] + 'px';
  p.style.textAlign = p.style.textAlignLast = '';
})"""

slug = sys.argv[1]
subject = re.search(r'data-subject="([a-z-]+)"', pathlib.Path(f"blog/{slug}.html").read_text()).group(1)
slides = json.loads(pathlib.Path(f"tools/social-slides/text/{slug}.json").read_text())
assert 2 <= len(slides) <= 8, "use 2 to 8 slides"
out = pathlib.Path(f"assets/img/social/{slug}")
out.mkdir(parents=True, exist_ok=True)
for old in out.glob("*.jpg"):  # a shorter new set must not leave old slides behind
    old.unlink()
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    for n, slide in enumerate(slides, 1):
        pg.set_content(page(slide, n, COLOURS[subject]))
        pg.evaluate("document.fonts.ready")
        pg.evaluate(ALIGN)
        fits = pg.evaluate("(()=>{const m=document.querySelector('main');return m.scrollHeight<=m.clientHeight&&m.firstElementChild.getBoundingClientRect().top>=189})()")
        assert fits, f"slide {n}: too much text"
        png = out / f"{n}.png"
        pg.screenshot(path=str(png))
        Image.open(png).convert("RGB").save(out / f"{n}.jpg", quality=90)
        png.unlink()
        print(out / f"{n}.jpg")
    b.close()
