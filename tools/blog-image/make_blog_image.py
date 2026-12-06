#!/usr/bin/env python3
"""Make the branded 1200 x 630 share image for a blog post.

Usage:
  python3 tools/blog-image/make_blog_image.py --slug my-post --title "Post title" \
      --topic finance --podcast "Show name" [--tags "Finance, Cash Flow"]

Topics: power-bi, sql, python, finance, career.
Writes assets/img/blog/<slug>.png (run from the repository root).
Needs Python Playwright with Chromium (no network access needed; system fonts are used).
"""
import argparse, html, pathlib
from playwright.sync_api import sync_playwright

TOPICS = {
    "power-bi": ("Power BI and DAX", "#D97706", "#FEF3C7"),
    "sql": ("SQL and Databases", "#1D4ED8", "#DBEAFE"),
    "python": ("Python and Automation", "#047857", "#D1FAE5"),
    "finance": ("Finance and Accounting", "#6D28D9", "#EDE9FE"),
    "career": ("Career and Personal Brand", "#BE123C", "#FFE4E6"),
}

def build(title, topic, podcast, tags):
    label, accent, tint = TOPICS[topic]
    size = 64 if len(title) <= 48 else 54 if len(title) <= 70 else 46
    pod = f'<div class="pod"><span>From the podcast</span>{html.escape(podcast)}</div>' if podcast else ""
    tagline = html.escape(tags) if tags else html.escape(label)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0}}
body{{width:1200px;height:630px;font-family:'EB Garamond',Georgia,'Liberation Serif','DejaVu Serif',serif;color:#0F172A;
background:linear-gradient(135deg,#FFFFFF 0%,#F1F5F9 100%);position:relative;overflow:hidden}}
.bar{{position:absolute;left:0;top:0;bottom:0;width:18px;background:{accent}}}
.blob{{position:absolute;right:-140px;top:-140px;width:520px;height:520px;border-radius:50%;background:{tint}}}
.blob2{{position:absolute;right:120px;bottom:-200px;width:360px;height:360px;border-radius:50%;background:{tint};opacity:.6}}
.wrap{{position:relative;padding:64px 80px 56px 96px;height:100%;display:flex;flex-direction:column}}
.topic{{font:700 24px 'Liberation Sans',Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:{accent}}}
h1{{font-size:{size}px;line-height:1.14;font-weight:700;margin-top:26px;max-width:960px}}
.pod{{margin-top:34px;font-size:30px;color:#334155;max-width:900px}}
.pod span{{display:block;font:700 18px 'Liberation Sans',Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#64748B;margin-bottom:4px}}
.foot{{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;font-family:'Liberation Sans',Arial,sans-serif}}
.name{{font-size:28px;font-weight:700}} .role{{font-size:20px;color:#475569;margin-top:2px}}
.site{{font-size:22px;color:#475569}} .tags{{font-size:18px;color:{accent};font-weight:700;text-align:right;margin-bottom:4px}}
</style></head><body><div class="bar"></div><div class="blob"></div><div class="blob2"></div>
<div class="wrap"><div class="topic">{tagline}</div><h1>{html.escape(title)}</h1>{pod}
<div class="foot"><div><div class="name">Teslim Adeyanju</div><div class="role">Financial Data Analyst and Associate Chartered Accountant</div></div>
<div><div class="tags">{html.escape(label)}</div><div class="site">adeyanjuteslim.co.uk</div></div></div></div></body></html>"""

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--slug", required=True); a.add_argument("--title", required=True)
    a.add_argument("--topic", required=True, choices=TOPICS); a.add_argument("--podcast", default="")
    a.add_argument("--tags", default="")
    a = a.parse_args()
    out = pathlib.Path("assets/img/blog") / f"{a.slug}.png"; out.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 630})
        pg.set_content(build(a.title, a.topic, a.podcast, a.tags)); pg.wait_for_timeout(300)
        pg.screenshot(path=str(out)); b.close()
    print(out)

if __name__ == "__main__":
    main()
