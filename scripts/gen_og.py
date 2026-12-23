#!/usr/bin/env python3
"""
gen_og.py — images de partage (Open Graph, 1200 × 630) du portail : portail/images/og/.

  og-default.jpg   aperçu du site : drapeau civil à sa proportion, titre « Balkan Confederation »
  og-<CODE>.jpg    une image par entité (52 États, Brčko, Mostar) : l'image de son film
                   (portail/videos/<CODE>.jpg) quand il existe, sinon son drapeau
  og-<section>.jpg une image par section : photo du portail et titre ; carte des États pour la carte
  og-title-<n>.png, og-art-<n>.png, og-preamble.png   titres et articles de la Constitution : le texte
                   lui-même (portail/data/constitution/idx.en.json), en palette de 48 couleurs

Les pages d'aperçu générées par build_portail.py (adresses sans #, ADR 2026-12-18-partage.md)
pointent vers ces images. Drapeaux tirés des sources de images-sources/drapeaux/ (MAPPING de
encode_drapeaux.py), toujours à leur proportion réelle, jamais recadrés ; lion ailé extrait de
portail/images/wallet-logo.png, jamais redessiné ; polices du portail.

À relancer après un nouveau film d'État, un drapeau changé ou des chiffres changés :
    python scripts/gen_og.py              # toutes les images
    python scripts/gen_og.py DR-10 GV-11  # seulement ces entités (et l'image par défaut)
    python scripts/gen_og.py sections     # les sections ; constitution : titres et articles, à relancer
                                          # après une révision du texte anglais

Demande Pillow et Playwright (Chromium, ou le Chrome du système s'il existe).
"""
import html
import importlib.util
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PORTAIL = ROOT / "portail"
DATA = PORTAIL / "data"
OUT = PORTAIL / "images" / "og"
WORK = ROOT / "_og"                      # fichiers de travail, ignorés par git
W, H = 1200, 630
NAVY, GOLD = "#0A1838", "#DFCC68"
PEOPLE_ADJ = {"slo": "Slovene", "hrv": "Croat", "srb": "Serb", "bos": "Bosniak",
              "cng": "Montenegrin", "mkd": "Macedonian", "bul": "Bulgarian"}
TYPE_EN = {"T": "Territorial State", "F": "Confederal territory", "M": "Confederal autonomous municipality"}

Image.MAX_IMAGE_PIXELS = None            # certaines sources de drapeaux sont très grandes

CSS = """
@font-face{font-family:Arimo;font-weight:400 700;src:url(%(fonts)s/arimo.woff2)}
@font-face{font-family:Sofia;font-weight:400 800;src:url(%(fonts)s/sofia-sans-extra-condensed.woff2)}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1200px;height:630px;overflow:hidden;background:%(navy)s;color:#fff;font-family:Arimo}
.eyebrow{font:700 20px/1 Arimo;letter-spacing:.22em;text-transform:uppercase;color:%(gold)s}
.title{font:800 120px/.88 Sofia;letter-spacing:-.005em}
.sub{font:400 26px/1.4 Arimo;color:rgba(255,255,255,.82)}
.url{font:700 24px/1 Arimo;color:%(gold)s;letter-spacing:.02em}
.brand{display:flex;align-items:center;gap:14px;font:800 30px/1 Sofia}
.brand img{height:44px}
"""

# Titres « fit » : réduits jusqu'à ce qu'aucun mot ne déborde et que le bloc tienne sous data-maxh.
FIT_JS = """() => {
  document.querySelectorAll('.fit').forEach(el => {
    const maxh = +(el.dataset.maxh || 9999);
    let fs = parseFloat(getComputedStyle(el).fontSize), guard = 0;
    const words = el.textContent.split(/\\s+/), probe = document.createElement('span');
    probe.style.cssText = 'position:absolute;visibility:hidden;white-space:nowrap;font:' + getComputedStyle(el).font;
    document.body.appendChild(probe);
    const longest = () => Math.max(...words.map(w => { probe.style.fontSize = fs + 'px'; probe.textContent = w;
      return probe.getBoundingClientRect().width; }));
    while (guard++ < 60 && (longest() > el.clientWidth || el.scrollHeight > maxh)) { fs -= 4; el.style.fontSize = fs + 'px'; }
    probe.remove();
  });
}"""


def esc(s):
    return html.escape(str(s), quote=True)


def fmt(n):
    return f"{int(n):,}"


def lion():
    """Lion ailé tiré de wallet-logo.png (or sur azur) : masque de l'or, recoloré en aplat."""
    out = WORK / "lion.png"
    if out.exists():
        return out
    im = Image.open(PORTAIL / "images" / "wallet-logo.png").convert("RGB")
    px = im.load()
    m = Image.new("L", im.size, 0)
    mp = m.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            r, g, b = px[x, y]
            mp[x, y] = max(0, min(255, ((r - b) - 30) * 3))
    m = m.crop(m.getbbox())
    rgb = tuple(int(GOLD[i:i + 2], 16) for i in (1, 3, 5))
    lay = Image.new("RGBA", m.size, rgb + (0,))
    lay.putalpha(m)
    lay.save(out)
    return out


def mapping():
    spec = importlib.util.spec_from_file_location("encode_drapeaux", ROOT / "scripts" / "encode_drapeaux.py")
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(ROOT / "scripts"))
    spec.loader.exec_module(mod)
    return dict(mod.MAPPING)


def flag(src, name):
    """Drapeau à sa proportion réelle : seuls les bords entièrement transparents sont ôtés."""
    out = WORK / f"flag-{name}.png"
    if not out.exists():
        if src.suffix.lower() == ".svg":     # comme encode_drapeaux.py : SVG → PNG par cairosvg
            import io
            import cairosvg
            im = Image.open(io.BytesIO(cairosvg.svg2png(url=str(src), output_width=1600))).convert("RGBA")
        else:
            im = Image.open(src).convert("RGBA")
        bb = im.split()[3].getbbox()
        if bb:
            im = im.crop(bb)
        if im.size[0] > 1600:
            im = im.resize((1600, round(1600 * im.size[1] / im.size[0])), Image.LANCZOS)
        bg = Image.new("RGB", im.size, "white")
        bg.paste(im, mask=im.split()[3])
        bg.save(out)
    with Image.open(out) as im:
        return out, im.size[0] / im.size[1]


def page(body):
    css = CSS % {"fonts": (ROOT / "images-sources" / "polices").as_uri(), "navy": NAVY, "gold": GOLD}   # fontes complètes
    return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>'


def default_page(civil, states, peoples):
    src, r = civil
    fh = 300
    left = 84 + fh * r + 64
    return page(f'''
<div style="position:absolute;left:84px;top:{(H - fh) // 2 - 20}px">
  <img src="{src.as_uri()}" style="height:{fh}px;width:{fh * r:.0f}px;display:block"></div>
<div style="position:absolute;left:{left:.0f}px;right:72px;top:118px;bottom:84px;display:flex;flex-direction:column">
  <div class="eyebrow">Official portal</div>
  <div class="title" style="margin-top:24px;font-size:112px">Balkan<br>Confederation</div>
  <div class="sub" style="margin-top:24px">{states} States, {peoples} constituent peoples</div>
  <div style="margin-top:auto" class="url">balkanconfederation.com</div>
</div>''')


def lines(e, s):
    """Lignes de présentation d'une entité, en anglais."""
    pop = f"{fmt(s['population'])} inhabitants" if s.get("population") else None
    if e["t"] == "T":
        out = [f"State of the {PEOPLE_ADJ[e['p']]} people", f"Chief town {e['ch']}"]
    else:
        out = [html.unescape(e["ch"]).replace(" & ", " and ")]
    return out + ([pop] if pop else [])


def film_page(e, s, poster, fl, lion_uri):
    src, r = fl
    fh = 120
    return page(f'''
<div style="position:absolute;inset:0;background:url('{poster.as_uri()}') center/cover"></div>
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,24,56,.62) 0%,rgba(10,24,56,0) 24%,rgba(10,24,56,0) 30%,rgba(10,24,56,.88) 66%,{NAVY} 100%)"></div>
<div class="brand" style="position:absolute;left:64px;top:44px"><img src="{lion_uri}"><span>Balkan Confederation</span></div>
<div style="position:absolute;left:64px;right:64px;bottom:56px;display:flex;align-items:flex-end;gap:40px">
  <div style="flex:1;min-width:0">
    <div class="eyebrow">{esc(TYPE_EN[e['t']])} · {esc(e['c'])}</div>
    <div class="title fit" data-maxh="100" style="font-size:104px;margin-top:18px;white-space:nowrap">{esc(e['n'])}</div>
    <div class="sub" style="margin-top:16px;font-size:24px">{' · '.join(esc(x) for x in lines(e, s))}</div>
  </div>
  <img src="{src.as_uri()}" style="height:{fh}px;width:{fh * r:.0f}px;display:block;flex:none;box-shadow:0 0 0 2px rgba(255,255,255,.25)">
</div>''')


def flag_page(e, s, fl, lion_uri):
    src, r = fl
    fh = min(330, 470 / r)
    fw = fh * r
    left = 64 + fw + 56
    return page(f'''
<div class="brand" style="position:absolute;left:64px;top:44px"><img src="{lion_uri}"><span>Balkan Confederation</span></div>
<div style="position:absolute;left:64px;top:150px"><img src="{src.as_uri()}" style="height:{fh:.0f}px;width:{fw:.0f}px;display:block;box-shadow:0 0 0 2px rgba(255,255,255,.12)"></div>
<div style="position:absolute;left:{left:.0f}px;right:64px;top:150px;bottom:56px;display:flex;flex-direction:column">
  <div class="eyebrow">{esc(TYPE_EN[e['t']])} · {esc(e['c'])}</div>
  <div class="title fit" data-maxh="212" style="margin-top:18px">{esc(e['n'])}</div>
  <div class="sub" style="margin-top:18px">{'<br>'.join(esc(x) for x in lines(e, s))}</div>
  <div style="margin-top:auto" class="url">balkanconfederation.com</div>
</div>''')


# Photo de fond de chaque section (portail/images/), position du cadrage.
SECTION_PHOTO = {
    "states": ("home-hero-13", "50% 45%"), "institutions": ("home-assembly", "50% 40%"),
    "council": ("institutions-hall", "50% 45%"), "votes": ("institutions-hall-2", "50% 55%"),
    "security": ("security-armed-forces", "50% 40%"),
    "journal": ("institutions-hall-4", "50% 30%"), "identity": ("identity-people-3", "50% 45%"),
    "autonomy": ("identity-people-2", "50% 40%"),
    "popular-votes": ("participation-crowd", "50% 60%"), "participation": ("home-citizen", "50% 45%"),
    "register": ("home-citizen-4", "50% 45%"), "legal": ("home-closing-2", "50% 50%"),
    "privacy": ("home-closing-2", "50% 50%"), "contact": ("home-closing-4", "50% 50%"),
}
SECTION_TITLE = {"register": "Become a citizen", "identity": "Language, alphabet and symbols",
                 "participation": "Digital citizenship", "council": "Konfederalno Veće"}
SHADE = "linear-gradient(180deg,rgba(10,24,56,.55) 0%,rgba(10,24,56,.05) 30%,rgba(10,24,56,.35) 48%,rgba(10,24,56,.94) 82%)"


def brand(lion_uri):
    return (f'<div class="brand" style="position:absolute;left:64px;top:44px"><img src="{lion_uri}">'
            '<span>Balkan Confederation</span></div>')


def section_page(title, photo, pos, lion_uri):
    src = (PORTAIL / "images" / f"{photo}.jpg").as_uri()
    return page(f'''
<div style="position:absolute;inset:0;background:url('{src}') {pos}/cover"></div>
<div style="position:absolute;inset:0;background:{SHADE}"></div>{brand(lion_uri)}
<div style="position:absolute;left:64px;right:64px;bottom:54px">
  <div class="title fit" data-maxh="230">{esc(title)}</div>
  <div class="url" style="margin-top:22px">balkanconfederation.com</div></div>''')


def map_page(title, lion_uri):
    """Silhouette des entités (carte de marge du lecteur), sans couleur de peuple."""
    m = json.load(open(DATA / "constitution" / "map.json", encoding="utf-8"))
    d = "".join(e["d"] for e in m["e"].values() if e.get("d"))
    return page(f'''{brand(lion_uri)}
<svg style="position:absolute;right:36px;top:118px" width="820" height="450" viewBox="0 0 {m['w']} {m['h']}">
<path d="{d}" fill="{GOLD}" stroke="{NAVY}" stroke-width="2" stroke-linejoin="round"/></svg>
<div style="position:absolute;left:64px;width:330px;bottom:54px"><div class="title fit" data-maxh="330" style="font-size:104px">{esc(title)}</div>
<div class="url" style="margin-top:22px;white-space:nowrap">balkanconfederation.com</div></div>''')


def alphabet_page(lion_uri):
    """Les 32 lettres dans les deux écritures, à la même taille (docs/alfabet/cyrillique-confederal.md)."""
    cyr = dict(zip("AÃBCČĆDĐEĚFGHIJKLĻMNÑOPRSŠTUVXZŽ", "АЪБЦЧЋДЂЕѢФГХИЈКЛЉМНЊОПРСШТУВЏЗЖ"))
    al = [a["glyph"] for a in json.load(open(DATA / "alfabet.json", encoding="utf-8"))]
    al = sorted((g for g in al if g in cyr), key=list(cyr).index)
    if len(al) != 32:
        raise SystemExit("alfabet.json : 32 lettres attendues")
    cell = "".join(f'<span style="display:block;width:67px;margin-bottom:20px"><b style="color:#fff">{g}</b><br>{cyr[g]}</span>' for g in al)
    return page(f'''{brand(lion_uri)}
<div style="position:absolute;left:64px;right:64px;top:128px;display:flex;flex-wrap:wrap;color:{GOLD};font:800 66px/1 Sofia,Arimo;text-align:center">{cell}</div>
<div style="position:absolute;left:64px;right:64px;bottom:44px;display:flex;justify-content:space-between;align-items:flex-end">
<div class="title" style="font-size:78px">One alphabet, 32 letters</div><div class="url">balkanconfederation.com</div></div>''')


def flag_section(title, civil, lion_uri):
    src, ratio = civil
    fh = min(300, 520 / ratio)
    return page(f'''{brand(lion_uri)}
<img src="{src.as_uri()}" style="position:absolute;left:64px;top:{(H - fh) / 2 + 18:.0f}px;height:{fh:.0f}px;width:{fh * ratio:.0f}px">
<div style="position:absolute;left:{64 + fh * ratio + 56:.0f}px;right:56px;top:{(H - fh) / 2 + 18:.0f}px;height:{fh:.0f}px;display:flex;flex-direction:column">
<div class="title fit" data-maxh="230">{esc(title)}</div><div class="url" style="margin-top:auto">balkanconfederation.com</div></div>''')


def text_page(eyebrow, big, head, text, lion_uri):
    """Titre ou article de la Constitution : le texte fait l'image."""
    return page(f'''{brand(lion_uri)}
<div style="position:absolute;left:64px;right:64px;top:138px;bottom:54px;display:flex;flex-direction:column">
  <div class="eyebrow">{esc(eyebrow)}</div>
  <div style="font:800 60px/1 Sofia;color:{GOLD};margin-top:20px">{esc(big)}</div>
  <div class="title fit" data-maxh="190" style="font-size:92px;line-height:.94;margin-top:8px">{esc(head)}</div>
  <div class="sub" style="margin-top:22px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden">{esc(text)}</div>
  <div class="url" style="margin-top:auto">balkanconfederation.com</div>
</div>''')


def section_jobs(lion_uri, civil):
    sys.path.insert(0, str(ROOT / "scripts"))
    from build_portail import SHARE_SECTIONS
    out = []
    for route, title, _ in SHARE_SECTIONS:
        title = SECTION_TITLE.get(route, title)
        if route == "map":
            out.append(("og-map", map_page("The map of the 52 States", lion_uri)))
        elif route == "alphabet":
            out.append(("og-alphabet", alphabet_page(lion_uri)))
        elif route == "symbols":
            out.append(("og-symbols", flag_section("Symbols and heraldry", civil, lion_uri)))
        elif route == "constitution":
            core = json.load(open(DATA / "constitution" / "core.json", encoding="utf-8"))
            out.append(("og-constitution", text_page(
                "Balkan Confederation", f"{sum(len(t['a']) for t in core['toc'])} articles, {len(core['toc'])} titles",
                "The Constitution", "Read it in English and in the three regional standards.", lion_uri)))
        else:
            out.append((f"og-{route}", section_page(title, *SECTION_PHOTO[route], lion_uri)))
    return out


def constitution_jobs(lion_uri):
    core = json.load(open(DATA / "constitution" / "core.json", encoding="utf-8"))
    idx = json.load(open(DATA / "constitution" / "idx.en.json", encoding="utf-8"))
    out = [("og-preamble", text_page("Constitution of the Balkan Confederation", "Preamble", core["pre"]["en"]["paras"][0].rstrip(","),
                                       core["pre"]["en"]["paras"][1], lion_uri))]
    for t in core["toc"]:
        nums = [idx[f"art-{a}"][0] for a in t["a"]]
        out.append((f"og-{t['id']}", text_page("Constitution of the Balkan Confederation", f"Title {t['num']}", t["name"][0],
                                               f"Articles {nums[0]} to {nums[-1]}", lion_uri)))
        for a in t["a"]:
            num, head, text = idx[f"art-{a}"]
            out.append((f"og-art-{a}", text_page(f"Constitution · Title {t['num']}", f"Article {num}", head,
                                                 text.replace("`", ""), lion_uri)))
    return out


def main(only):
    from playwright.sync_api import sync_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(exist_ok=True)
    etats = json.load(open(DATA / "etats.json", encoding="utf-8"))
    stats = json.load(open(DATA / "stats.json", encoding="utf-8"))
    peoples = json.load(open(DATA / "peuples.json", encoding="utf-8"))
    flags = mapping()
    lion_uri = lion().as_uri()
    civil = flag(ROOT / "images-sources" / "symboles" / "BK-Civil-Flag.png", "civil")
    n_states = sum(1 for e in etats if e["t"] in ("T", "F"))
    jobs = [("og-default", default_page(civil, n_states, len(peoples)))]
    if not only or "sections" in only:
        jobs += section_jobs(lion_uri, civil)
    if not only or "constitution" in only:
        jobs += constitution_jobs(lion_uri)
    for e in etats:
        if only and e["c"] not in only:
            continue
        fl = flag(ROOT / "images-sources" / "drapeaux" / flags[e["c"]], e["c"])
        poster = PORTAIL / "videos" / f"{e['c']}.jpg"
        s = stats.get(e["c"], {})
        jobs.append((f"og-{e['c']}", film_page(e, s, poster, fl, lion_uri) if poster.exists()
                     else flag_page(e, s, fl, lion_uri)))
    with sync_playwright() as p:
        exe = "/usr/bin/google-chrome" if Path("/usr/bin/google-chrome").exists() else None
        br = p.chromium.launch(executable_path=exe, args=["--allow-file-access-from-files"])
        pg = br.new_page(viewport={"width": W, "height": H})
        for name, doc in jobs:
            hp = WORK / f"{name}.html"
            hp.write_text(doc, encoding="utf-8")
            pg.goto(hp.as_uri(), wait_until="load")
            pg.evaluate("document.fonts.ready.then(() => true)")
            pg.evaluate(FIT_JS)
            pg.wait_for_timeout(100)
            png = WORK / f"{name}.png"
            pg.screenshot(path=str(png))
            im = Image.open(png).convert("RGB")
            if name.startswith(("og-title-", "og-art-", "og-preamble", "og-alphabet", "og-constitution")):   # aplats et texte : palette
                im.quantize(48, dither=Image.Dither.NONE).save(OUT / f"{name}.png", optimize=True)
            else:
                im.save(OUT / f"{name}.jpg", quality=84, optimize=True, progressive=True)
        br.close()
    kb = sum(next(OUT.glob(f"{n}.*")).stat().st_size for n, _ in jobs) // 1024
    print(f"{len(jobs)} images → {OUT.relative_to(ROOT)}/ ({kb} kB)")
    return 0


if __name__ == "__main__":
    sys.exit(main(set(sys.argv[1:])))
