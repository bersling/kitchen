#!/usr/bin/env python3
"""Builds the site into public/. Standard library only: python3 build.py"""
import hashlib
import html
import re
import shutil
from pathlib import Path

import draw

ROOT = Path(__file__).parent
OUT = ROOT / "public"
ORDER = ["mikrowelle", "geschirrspueler", "backofen", "kochfeld"]
FIGURES = {"level": draw.fig_level, "knobs": draw.fig_knobs, "filter": draw.fig_filter}

BASE = """<!DOCTYPE html>
<html lang="de-CH">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="style.css?v={css}">
</head>
<body>
<a class="skip" href="#inhalt">Zum Inhalt</a>
{body}
</body>
</html>
"""


# a new stylesheet gets a new address, so no browser mixes an old one with a new page
CSS = hashlib.sha1((ROOT / "static" / "style.css").read_bytes()).hexdigest()[:8]


def load(slug):
    head, steps, parts = re.split(r"^===\n", (ROOT / "pages" / f"{slug}.html").read_text(encoding="utf-8"), flags=re.M)
    page = dict(line.split(": ", 1) for line in head.strip().splitlines())

    def fill(m):
        name = m.group(1)
        return draw.sym(name[4:]) if name.startswith("sym:") else FIGURES[name]()

    steps, parts = (re.sub(r"\{\{([\w:-]+)\}\}", fill, s) for s in (steps, parts))
    return page | {"slug": slug, "steps": steps, "parts": parts}


def footer(extra=""):
    return f"""<footer class="site-footer wrap">
{draw.rule(9)}
<p>{extra}Zusammengefasst aus den Benutzerinformationen von Electrolux, ohne Gewähr. Dies ist keine Seite von Electrolux. Im Zweifel und für alle Sicherheitshinweise gilt das Original.</p>
</footer>"""


def guide(page, pages):
    nav = "".join(f'<a href="{p["slug"]}.html"{" aria-current=page" if p is page else ""}>{p["name"]}</a>' for p in pages)
    pdfs = f'<a class="btn" href="{page["pdf"]}">Ganze Anleitung (PDF)</a>'
    if "pdf2" in page:
        pdfs += f'<a class="btn" href="{page["pdf2"]}">Anleitung Schaltkasten (PDF)</a>'
    body = f"""<nav class="top wrap" aria-label="Geräte"><a href="index.html">Übersicht</a>{nav}</nav>
<main id="inhalt">
<header class="guide-head wrap">
<div><h1 class="display">{page["name"]}</h1>
<p class="model">{page["model"]}</p>
{f'<p>{page["lede"]}</p>' if "lede" in page else ""}</div>
{draw.DEVICES[page["slug"]]().svg(320, 250)}
</header>
<div class="panel">{draw.rule(3)}<div class="wrap"><h2>So geht's</h2>
{page["steps"]}</div></div>
<div class="parts wrap">{page["parts"]}</div>
<div class="actions wrap">{pdfs}</div>
</main>
{footer()}"""
    return BASE.format(css=CSS, title=f'{page["name"]} kurz & knackig'.replace("&", "&amp;"), desc=html.escape(page.get("lede") or page["desc"]), body=body)


def index(pages):
    items = "".join(
        f'<li><a class="pick" href="{p["slug"]}.html"><span class="pick-img">{draw.frame(20 + i)}'
        f'{draw.DEVICES[p["slug"]]().svg(320, 250)}</span><span class="pick-name">{p["name"]}</span>'
        f'<span class="pick-model">{p["model"].split()[1]}</span></a></li>' for i, p in enumerate(pages))
    body = f"""<main id="inhalt" class="wrap">
<header class="home-head"><h1 class="display">Küche</h1><p>Welches Gerät?</p></header>
<ul class="picker">{items}</ul>
</main>
{footer()}"""
    return BASE.format(css=CSS, title="Küche: Anleitungen kurz &amp; knackig", body=body,
                       desc="Kurze Anleitungen für Mikrowelle, Geschirrspüler, Backofen und Kochfeld von Electrolux.")


def icon():
    k = draw.Ink(50)
    k.rect(8, 8, 56, 56)
    k.knob(32, 32, 14, -50, cls="orange")
    svg = k.svg(64, 64).replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ')
    return svg.replace(">", "><style>path{fill:none;stroke:#111;stroke-width:5;stroke-linecap:round}.orange{stroke:#f48024}</style>", 1)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    pages = [load(s) for s in ORDER]
    (OUT / "index.html").write_text(index(pages), encoding="utf-8")
    (OUT / "icon.svg").write_text(icon(), encoding="utf-8")
    for p in pages:
        (OUT / f'{p["slug"]}.html').write_text(guide(p, pages), encoding="utf-8")
    print(f"{len(pages) + 1} Seiten in {OUT}")


if __name__ == "__main__":
    main()
