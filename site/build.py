"""Builds the website into a folder: the pages, the live demo and the example models.   python site/build.py _site"""
import base64, pathlib, re, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path.insert(0, str(ROOT)); from arderica import page
URL, REPO = "https://moussamed06.github.io/Arderica/", "https://github.com/moussamed06/Arderica"
NAV = [("index", "Live demo"), ("guide", "How to use"), ("tools", "Tools"), ("data", "Open data"), ("about", "About")]
def build(out):
    out = pathlib.Path(out); shutil.rmtree(out, ignore_errors=True); (out / "demo").mkdir(parents=True)
    app = page.page(examples="../examples/")
    fonts = re.findall(r'@font-face\{[^}]*?base64,([^)"\']+)[^}]*\}', app); (out / "font.woff2").write_bytes(base64.b64decode(fonts[0]))
    (out / "demo/index.html").write_text(app, encoding="utf-8")
    face = '@font-face{font-family:"Atkinson Hyperlegible Next";font-weight:200 800;font-display:swap;src:url(font.woff2) format("woff2")}\n'
    (out / "style.css").write_text(face + (HERE / "style.css").read_text(encoding="utf-8"), encoding="utf-8"); shutil.copy(HERE / "demo.js", out)
    shutil.copytree(HERE / "img", out / "img"); shutil.copytree(ROOT / "examples", out / "examples")
    for f in ("favicon.svg", "app-icon-180.png", "social.png"): shutil.copy(ROOT / "brand" / f, out)
    logo = re.sub(r'\sfill="[^"]*"|\s(?:width|height)="[^"]*"', "", (ROOT / "brand/logo.svg").read_text(encoding="utf-8")).strip()
    theme = re.search(r'<script id="theme">.*?</script>', app, re.S)[0]; icon = re.search(r'<button id="lights".*?(<svg.*?</svg>)', app)[1]
    pair = lambda m: "".join(m[0].replace("<img ", f'<img class="{c}" loading="lazy" ').replace(".webp", e) for c, e in (("lt", ".webp"), ("dk", "-dark.webp")))   # every picture has a light and a dark version
    for name, _ in NAV:
        title, about, body = (HERE / "pages" / f"{name}.html").read_text(encoding="utf-8").split("\n", 2); href = lambda n: "./" if n == "index" else f"{n}.html"
        links = "".join(f'<a href="{href(n)}"{" aria-current=page" if n == name else ""}>{t}</a>' for n, t in NAV)
        (out / f"{name}.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><meta name="description" content="{about}">
<link rel="canonical" href="{URL}{"" if name == "index" else name + ".html"}"><link rel="icon" href="favicon.svg"><link rel="apple-touch-icon" href="app-icon-180.png"><meta property="og:title" content="{title}"><meta property="og:description" content="{about}"><meta property="og:image" content="{URL}social.png"><meta name="twitter:card" content="summary_large_image"><link rel="stylesheet" href="style.css">{theme}</head><body>
<a class="skip" href="#main">Skip to the text</a><header><div class="wrap"><a class="logo" href="./" aria-label="Arderica, first page">{logo}</a><nav aria-label="Pages">{links}<a href="{REPO}">GitHub</a></nav><button data-switch aria-label="Change light or dark colours">{icon}<span>Dark</span></button></div></header>
<main id="main">{re.sub(r"<img [^>]*>", pair, body.replace("{REPO}", REPO))}</main>
<footer><div class="wrap"><p>Arderica is free software under the <a href="{REPO}/blob/main/LICENSE">Apache-2.0 licence</a>. It is an early version, and no petroleum engineer has reviewed the tools yet. Do not base decisions on them alone.</p><p>This site has no cookies and no visitor tracking. Eclipse, Intersect and Petrel are trademarks of SLB, which has no part in this project.</p></div></footer></body></html>""", encoding="utf-8")
if __name__ == "__main__": build(sys.argv[1] if len(sys.argv) > 1 else "_site")
