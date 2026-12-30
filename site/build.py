"""Builds the website into a folder: the pages, the live demo and the example models.   python site/build.py _site"""
import base64, pathlib, re, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path.insert(0, str(ROOT)); from arderica import page
URL, REPO, KOFI = "https://arderica.site/", "https://github.com/moussamed06/Arderica", "https://ko-fi.com/moussamed"
NAV = [("index", "Demo"), ("guide", "How to use"), ("tools", "Tools"), ("data", "Open data"), ("about", "About")]
ALSO = [("Kerogenix", "A free guide for petroleum engineering students", "https://www.kerogenix.site/", "kerogenix.svg"), ("LearnKernel", "What to learn in 17 fields of programming", "https://www.learnkernel.site/", "learnkernel.svg")]
def build(out):
    out = pathlib.Path(out); shutil.rmtree(out, ignore_errors=True); (out / "demo").mkdir(parents=True)
    app = page.page(examples="../examples/")
    fonts = re.findall(r'@font-face\{[^}]*?base64,([^)"\']+)[^}]*\}', app); (out / "font.woff2").write_bytes(base64.b64decode(fonts[0]))
    (out / "demo/index.html").write_text(app, encoding="utf-8")
    face = '@font-face{font-family:"Atkinson Hyperlegible Next";font-weight:200 800;font-display:swap;src:url(font.woff2) format("woff2")}\n'
    (out / "style.css").write_text(face + (HERE / "style.css").read_text(encoding="utf-8"), encoding="utf-8"); [shutil.copy(HERE / f, out) for f in ("demo.js", "story.js", "install.ps1", "install.sh", "arderica.ico")]
    shutil.copytree(HERE / "img", out / "img"); shutil.copytree(ROOT / "examples", out / "examples")
    for f in ("favicon.svg", "app-icon-180.png", "social.png"): shutil.copy(ROOT / "brand" / f, out)
    logo = re.sub(r'\sfill="[^"]*"|\s(?:width|height)="[^"]*"', "", (ROOT / "brand/logo.svg").read_text(encoding="utf-8")).strip()
    theme = re.search(r'<script id="theme">.*?</script>', app, re.S)[0]; icon = re.search(r'<button id="lights".*?(<svg.*?</svg>)', app)[1]
    def pair(m):   # every picture has a light and a dark version, and some have a taller one for phones
        if not (HERE / "img" / (re.search(r'src="img/(\w+)', m[0])[1] + "-dark.webp")).exists(): return m[0].replace("<img ", '<img loading="lazy" ')
        out = ""
        for c, e in (("lt", ".webp"), ("dk", "-dark.webp")):
            i = m[0].replace("<img ", f'<img class="{c}" loading="lazy" ').replace(".webp", e); phone = re.search(r'src="img/(\w+)', m[0])[1] + "-phone" + e
            out += f'<picture><source media="(max-width:700px)" srcset="img/{phone}">{i}</picture>' if (HERE / "img" / phone).exists() else i
        return out
    def label(m):   # on a phone every table row becomes a card, so each value carries the name of its column
        names = re.findall(r"<th[^>]*>(.*?)</th>", m[0])
        def row(q): k = iter(names); return re.sub(r"<td", lambda _: f'<td data-l="{next(k)}"', q[0])
        return re.sub(r"<tr><td.*?</tr>", row, m[0], flags=re.S)
    fold = lambda m: f'{m[1]}<details open><summary>On this page</summary>{m[2]}</details></aside>'
    also = '<section class="also" aria-labelledby="also"><h2 id="also">By the same creator</h2><div>' + "".join(f'<a href="{u}"><img src="img/{i}" width="48" height="48" loading="lazy" alt=""><span><b>{n}</b>{t}</span></a>' for n, t, u, i in ALSO) + "</div></section>"
    for name, _ in NAV:
        title, about, body = (HERE / "pages" / f"{name}.html").read_text(encoding="utf-8").split("\n", 2); href = lambda n: "./" if n == "index" else f"{n}.html"
        text = re.sub(r"(<aside[^>]*>)(.*?)</aside>", fold, re.sub(r"<table>.*?</table>", label, re.sub(r"<img [^>]*>", pair, body.replace("{REPO}", REPO).replace("{KOFI}", KOFI)), flags=re.S), flags=re.S)
        links = "".join(f'<a href="{href(n)}"{" aria-current=page" if n == name else ""}>{t}</a>' for n, t in NAV)
        (out / f"{name}.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><meta name="description" content="{about}">
<link rel="canonical" href="{URL}{"" if name == "index" else name + ".html"}"><link rel="icon" href="favicon.svg"><link rel="apple-touch-icon" href="app-icon-180.png"><meta property="og:title" content="{title}"><meta property="og:description" content="{about}"><meta property="og:image" content="{URL}social.png"><meta name="twitter:card" content="summary_large_image"><link rel="stylesheet" href="style.css">{theme}</head><body>
<a class="skip" href="#main">Skip to the text</a><header><div class="wrap"><a class="logo" href="./" aria-label="Arderica, first page">{logo}</a><nav aria-label="Pages">{links}<a class="gh" href="{REPO}">GitHub</a></nav><button data-switch aria-label="Change light or dark colours">{icon}<span>Dark</span></button></div></header>
<main id="main">{text}</main><script>if(matchMedia("(max-width:900px)").matches)document.querySelectorAll("aside details").forEach(d=>d.open=false);if(navigator.clipboard)document.querySelectorAll("pre").forEach(p=>{{const t=p.textContent,b=document.createElement("button"),d=document.createElement("div");d.className="copy";p.before(d);d.append(p,b);b.textContent="Copy";b.setAttribute("aria-live","polite");b.onclick=()=>navigator.clipboard.writeText(t).then(()=>{{b.textContent="Copied";setTimeout(()=>b.textContent="Copy",1500)}},()=>{{}})}})</script>
<footer><div class="wrap"><p>Arderica is free software under the <a href="{REPO}/blob/main/LICENSE">Apache-2.0 licence</a>, with its <a href="{REPO}">source on GitHub</a>. It is an early version, and no petroleum engineer has reviewed the tools yet. Do not base decisions on them alone.</p><p>This site has no cookies and no visitor tracking. Eclipse, Intersect and Petrel are trademarks of SLB, which has no part in this project.</p><div class="give"><img src="img/kofi-qr.svg" width="128" height="128" loading="lazy" alt="QR code: opens ko-fi.com/moussamed"><div><p>Arderica is free. If it helps you, you can support it.</p><a class="btn alt" href="{KOFI}">Support on Ko-fi</a><p>Or scan the code with your phone.</p></div></div>{also}</div></footer></body></html>""", encoding="utf-8")
if __name__ == "__main__": build(sys.argv[1] if len(sys.argv) > 1 else "_site")
