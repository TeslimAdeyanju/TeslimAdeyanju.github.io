#!/usr/bin/env python3
"""Make the TikTok picture slides for a blog post.

Run from the repository root, after the post exists:
  python3 tools/social-slides/make_slides.py <slug>

Slide text is tools/social-slides/text/<slug>.json, a list of 2 to 6 slides (six at most, at
Teslim's request) that summarise the action points and the plan of the post in flowing
sentences, the last one sending people to the website. No podcast details: those are in the post.
  {"title": "...", "text": ["paragraph", "paragraph"], "points": [["Lead", "detail"], ...], "art": "<name>"}
All but "title" are optional. Write in "text" paragraphs. Use "points" (short paragraphs that
start with a bold lead) only where a list is clearly needed, such as "Read More:" on the last
slide. A \\n in any text starts a new line. "art" is a drawing in tools/blog-image/art/
(without .svg): at most one small drawing in the whole set.

The style is the one Teslim chose on 2 January 2027: warm textured paper, a small "#1." above
a centred bold heading that is not too big, black text aligned to the left with generous
space, and a thin line at the foot with the website address in italics on the left and the
slide count, such as (03/06), on the right. He asked for Avenir, which is a commercial font
that cannot be kept here, so the slides use Nunito Sans, the free font that the website also
uses in its place. The first slide (the title) and the last one (the way to the blog) have no
"#" number, so slide 2 is "#1.". Set "number" on a slide to use another number, or "" for none.

It writes 1080 x 1920 JPG files to assets/img/social/<slug>/1.jpg, 2.jpg and so on.
JPG, because TikTok does not take PNG. The paper is paper.jpg, drawn by make_paper.py.
Needs Python Playwright with Chromium, and Pillow.
"""
import base64, html, json, pathlib, sys
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = pathlib.Path("tools/social-slides")
# The foot of every slide: only the website address, at Teslim's request
SIGNATURE = "adeyanjuteslim.co.uk"

def data(path):
    return base64.b64encode((HERE / path).read_bytes()).decode()

def font(family, file, weight, style="normal"):
    return f"@font-face{{font-family:{family};font-weight:{weight};font-style:{style};src:url(data:font/woff2;base64,{data('fonts/' + file)})}}"

FONTS = (font("Body", "nunito-sans-latin-400-normal.woff2", 400) + font("Body", "nunito-sans-latin-700-normal.woff2", 700)
         + font("Body", "nunito-sans-latin-400-italic.woff2", 400, "italic"))
PAPER = data("paper.jpg")

def words(text):
    return html.escape(text).replace("\n", "<br>")

def page(slide, number, count):
    art = pathlib.Path(f"tools/blog-image/art/{slide['art']}.svg").read_text() if slide.get("art") else ""
    paragraphs = slide.get("text", [])
    if isinstance(paragraphs, str):
        paragraphs = [paragraphs]
    body = "".join(f"<p>{words(t)}</p>" for t in paragraphs)
    for lead, detail in slide.get("points", []):
        lead = lead if lead[-1] in ":?.!" else lead + ":"
        body += f"<p><b>{words(lead)}</b> {words(detail)}</p>"
    tip = slide.get("number", "" if number in (1, count) else str(number - 1))
    tip = f"<small>#{html.escape(str(tip))}.</small>" if tip != "" else ""
    # TikTok covers the right edge and the bottom of the screen with its own buttons and
    # caption, so the text and the foot keep clear of both
    return f"""<!doctype html><meta charset="utf-8"><style>{FONTS}
*{{margin:0;box-sizing:border-box}}
body{{--ink:#0B0B0B;--paper:#FBF7EC;--mid:#CFC4AC;--ac:#5B5344;--gap:46px;width:1080px;height:1920px;background:url(data:image/jpeg;base64,{PAPER});color:var(--ink);font:41px/1.42 Body;overflow:hidden}}
main{{position:absolute;left:92px;top:210px;width:828px;height:1210px;display:flex;flex-direction:column;justify-content:center}}
small{{display:block;font-size:38px;line-height:1.3;margin-bottom:8px;text-align:center}}
h1{{font:700 {62 if number == 1 else 56}px/1.22 Body;letter-spacing:-.01em;text-align:center;text-wrap:balance}}
p{{margin-top:var(--gap);text-wrap:pretty}}
svg{{display:block;width:420px;height:352px;margin-top:var(--gap);flex:none;overflow:visible}}
footer{{position:absolute;left:92px;width:838px;top:1484px;padding-top:16px;border-top:2px solid rgba(70,60,40,.28);display:flex;justify-content:space-between;font-size:32px;color:#4A453A}}
</style><main>{tip}<h1>{words(slide['title'])}</h1>{body}{art}</main>
<footer><i>{SIGNATURE}</i><span>({number:02}/{count:02})</span></footer>"""

# A full slide first gives up some of the space between its paragraphs, then a little size
FIT = """() => {
  const main = document.querySelector('main'), body = document.body;
  const fits = () => [...main.children].reduce((h, e) => h + e.offsetHeight + parseFloat(getComputedStyle(e).marginTop) + parseFloat(getComputedStyle(e).marginBottom), 0) <= main.clientHeight;
  for (let gap = 46; gap >= 32 && !fits(); gap -= 2) body.style.setProperty('--gap', gap + 'px');
  for (let size = 41; size >= 38 && !fits(); size--) body.style.fontSize = size + 'px';
  return [fits() ? 1 : 0];
}"""

slug = sys.argv[1]
slides = json.loads((HERE / f"text/{slug}.json").read_text())
assert 2 <= len(slides) <= 6, "use 2 to 6 slides"
out = pathlib.Path(f"assets/img/social/{slug}")
out.mkdir(parents=True, exist_ok=True)
for old in out.glob("*.jpg"):  # a shorter new set must not leave old slides behind
    old.unlink()
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    for n, slide in enumerate(slides, 1):
        pg.set_content(page(slide, n, len(slides)))
        pg.evaluate("document.fonts.ready")
        assert pg.evaluate(FIT)[0], f"slide {n}: too much text"
        png = out / f"{n}.png"
        pg.screenshot(path=str(png))
        Image.open(png).convert("RGB").save(out / f"{n}.jpg", quality=90)
        png.unlink()
        print(out / f"{n}.jpg")
    b.close()
