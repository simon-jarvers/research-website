"""python mach_seite.py: writes final/index.html with the words of block/texte.js as plain HTML in both languages"""

import json, subprocess, os, html

B = os.environ.get("BLOCK", "block")
T = json.loads(
    subprocess.check_output(
        ["node", "--input-type=module", "-e", f"import('{os.path.abspath(B)}/texte.js').then(t=>console.log(JSON.stringify(t)))"]
    )
)
e = html.escape


def wort(i, tag, x):
    s = ""
    for l in ("de", "en"):
        w = x[l]
        s += (
            f'<div lang="{l}"><{tag}>{e(w[0]).replace("Mango-Maracuja","Mango-<br>Maracuja") if tag=="h2" else e(w[0])}</{tag}>'
            + "".join(f'<p{" class=klein" if k else ""}>{e(p)}</p>' for k, p in enumerate(w[1:]))
            + "</div>"
        )
    return f'<section class="wort">{s}</section>'


W = [wort(0, "h1", T["anfang"])] + [wort(i, "h2", x) for i, x in enumerate(T["texte"])] + [wort(9, "h2", T["ende"])]
farben = [T["blau"]] + [x["flut"] for x in T["texte"]] + [T["blau"]]
open("final/index.html", "w").write(
    """<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><title>Vegane handgemachte Pralinen</title>
<meta name="description" content="Vegane handgemachte Pralinen, Weihnachten 2026: Spekulatius, Mango-Maracuja, Kaffee, Himbeere, Nougat und Marzipan.">
<meta name="claude:search" content="Praline scroll film in final quality: a gift bag of vegan Christmas pralines opens, each praline breaks apart beside its German or English description, then all drop back into the bag. Landscape and phone versions, scrubbed by scrolling.">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#a9cdf0">
<link rel="preload" href="hanken-grotesk.woff2" as="font" type="font/woff2" crossorigin>
<style>
@font-face{font-family:"Hanken Grotesk";src:url(hanken-grotesk.woff2) format("woff2");font-weight:100 900;font-display:swap}
:root{--ink:#24110a;color-scheme:light}*{box-sizing:border-box}
body{margin:0;color:var(--ink);background:#86b4e5;font:500 15px/1.4 "Hanken Grotesk",system-ui,sans-serif;overflow-x:clip}
#film{position:relative;height:2660vh}#buehne{position:sticky;top:0;height:100vh;height:100lvh;overflow:clip}#mass{position:absolute;height:100vh;height:100svh;width:0;visibility:hidden}
#grund{position:absolute;inset:0;width:100%;height:100%}#bild{position:absolute}
#worte{position:absolute;left:0;top:0;transform-origin:0 0;pointer-events:none}
.wort{position:absolute;left:50%;top:50%;transform-origin:0 0;visibility:hidden}.wort>div{display:grid;gap:16px;transform:translateY(-50%)}
.hoch .wort:first-child>div,.hoch .wort:last-child>div{translate:0 16px}
html[lang=de] .wort [lang=en],html[lang=en] .wort [lang=de]{display:none}
.wort h1,.wort h2,.wort p{margin:0}.wort h1,.wort h2{font-size:62px;font-weight:750;letter-spacing:-.035em;line-height:.96;text-wrap:balance}.wort p{font-size:20px;line-height:1.4;text-wrap:pretty}.wort h1{white-space:pre-line}.wort h1~p{line-height:1.05}.wort .klein{font-size:17px}
#leiste{position:fixed;right:max(12px,env(safe-area-inset-right));top:max(12px,env(safe-area-inset-top));display:flex;gap:6px;transition:opacity .25s}
button{font:inherit;font-weight:650;color:var(--ink);background:#ffffffd9;border:0;border-radius:999px;min-height:44px;min-width:44px;padding:0 16px;cursor:pointer}button:hover{background:#fff}:focus-visible{outline:3px solid var(--ink);outline-offset:2px}
@media(max-aspect-ratio:9/10){#leiste{top:auto;bottom:max(12px,env(safe-area-inset-bottom))}}
body.still #leiste:not(:focus-within){opacity:0;pointer-events:none}
#stand{align-self:center;font-weight:650;padding:0 6px}#stand:empty{display:none}
@media(prefers-reduced-motion:reduce){#leiste{transition:none}}
</style><noscript><style>#film,#buehne{height:auto}.wort{position:static;visibility:visible;padding:24px}.wort>div{transform:none}#worte{position:static}#leiste,canvas{display:none}</style></noscript></head><body>
<main id="film"><i id="mass"></i><div id="buehne"><canvas id="grund"></canvas><canvas id="bild"></canvas><div id="worte">
"""
    + "\n".join(W)
    + """
</div></div></main>
<div id="leiste"><span id="stand" role="status"></span><button type="button" id="spiel">Abspielen</button><button type="button" id="sprache" lang="en">English</button></div>
<script>const FARBEN="""
    + json.dumps(farben)
    + """</script><script type="module" src="film.js"></script>
</body></html>
"""
)
