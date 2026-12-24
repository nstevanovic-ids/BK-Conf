#!/usr/bin/env python3
"""
build_portail.py — assemble le portail.

Deux sorties (ADR docs/decisions/2026-11-23-deploiement-lie.md) :
  (défaut)  build lié : assemble _site/, le site publié sur GitHub Pages (données du lecteur de
            la Constitution comprises, data/constitution/). Le gabarit est copié
            avec la version des données (?v=) et charge data/*.json par page (table DATA_SRC du
            gabarit, socle puis données de la route) ; polices, bibliothèques, images et films
            restent des fichiers. Les données sont copiées d'après une liste blanche : jamais les
            GeoJSON sources de portail/data/ (27 Mo). Le fichier unique y est ajouté comme export,
            dans _site/export/index.html, ses liens vers images/ et videos/ remontant d'un cran.
  --inline  fichier unique : injecte données, bibliothèques, polices et favicon dans le HTML
            (balkanska_konfederacija.html), ouvrable par double-clic (file://), sans serveur.

Le gabarit vit dans portail/index.html, les données dans portail/data/*.json.

Usage :
    python scripts/build_portail.py            # _site/ (build lié + export), comme le déploiement
    python scripts/build_portail.py --inline   # fichier unique à la racine du dépôt
    python scripts/build_portail.py --hote cloudflare   # idem, plus _headers (hebergement/)
    cd _site && python -m http.server 8000     # puis http://localhost:8000
"""
import argparse
import base64
import hashlib
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORTAIL = ROOT / "portail"
TEMPLATE = PORTAIL / "index.html"
DATA = PORTAIL / "data"
OUT_INLINE = ROOT / "balkanska_konfederacija.html"
SITE = ROOT / "_site"

# Données publiées (build lié). Toute donnée que le gabarit charge doit y figurer : le contrôle
# de build_linked() compare cette liste à la table DATA_SRC du gabarit.
DATA_FILES = (
    "peuples.json", "etats.json", "entites-autonomes.json", "alfabet.json", "state_flags.json",
    "flagnotes.json", "geo.json", "stats.json", "opstine.json",
    "videos.json", "credits.json", "votations.json", "i18n.json", "registre.json", "textes.json",
)
# Données générées, chargées par leur page : lecteur de la Constitution (scripts/build_lecteur.py,
# build_carte_marge.py) et carte (scripts/build_carte.py) ; publiées en entier. Valeur : le fichier
# dont l'absence signale un dossier non généré.
DATA_DIRS = {"constitution": "core.json", "carte": "index.json"}
# Dossiers copiés tels quels (sans leurs README) et fichiers de la racine du site.
ASSET_DIRS = ("fonts", "vendor", "images", "videos", "js", "css")
# Code chargé avec sa page (need() du gabarit) ; le fichier unique l'embarque.
CODE_DIRS = ("js", "css")
# Bibliothèques tierces embarquées par le fichier unique, chargées avec leurs pages (d3 : mini-cartes
# des fiches ; d3-force et ses trois dépendances : page des votes ; qrcode : carte citoyenne), dans cet ordre
# (d3-geo s'appuie sur d3-array, d3-force sur d3-dispatch, d3-quadtree et d3-timer). MapLibre
# (vendor/maplibre-gl/, carte) n'est publié qu'en build lié : son worker exige http(s).
VENDOR = ("d3-array.min.js", "d3-geo.min.js", "d3-dispatch.min.js", "d3-quadtree.min.js", "d3-timer.min.js",
          "d3-force.min.js", "qrcode.min.js")
# Amorce du chargement par page (portail/index.html), remplacée par les données en build inline.
BOOT_LINE = "need([...DATA_CORE,...txL()]).then(boot,dataFail);   // build inline : remplacé par les données"
# Version des données (paramètre ?v= des fetch) posée dans le gabarit publié.
DATA_V_LINE = "const DATA_V='';"
COA_LINE = "const COA_HAS=null;"
ADDR_LINE = "const ADDR=(()=>{"
# Hébergeur nommé par les mentions légales (ADR 2026-12-24-hebergement-cloudflare.md) ; --hote le fixe.
HOST_LINE = "const HOST='github';"
HOTES = ("github", "cloudflare")
HOTE = "github"


IMGW_LINE = "const IMG_W=null;"
HERO = "home-hero"   # image d'ouverture de l'accueil, écrite en dur dans le <head> et le premier rendu


def read_template() -> str:
    tpl = TEMPLATE.read_text(encoding="utf-8")
    if tpl.count(HOST_LINE) != 1:
        sys.exit(f"ligne absente du gabarit : {HOST_LINE}")
    return tpl.replace(HOST_LINE, f"const HOST='{HOTE}';")


def headers_file() -> str:
    """_site/_headers : en-têtes HTTP servis par Cloudflare (GitHub Pages n'en permet aucun).
    script-src garde 'unsafe-inline' : le gabarit a des scripts et des gestionnaires dans le HTML."""
    api = json.loads((DATA / "registre.json").read_text(encoding="utf-8")).get("api") or ""
    origin = "/".join(api.split("/")[:3])
    ts = "https://challenges.cloudflare.com"      # Turnstile (formulaires du registre)
    csp = "; ".join((
        "default-src 'none'", f"script-src 'self' 'unsafe-inline' {ts}", "style-src 'self' 'unsafe-inline'",
        "img-src 'self' data: blob:", "font-src 'self' data:", "media-src 'self'",
        "connect-src 'self' data:" + (f" {origin}" if origin else ""), "worker-src 'self' blob:",
        f"frame-src {ts}", "manifest-src 'self'", "base-uri 'self'", "form-action 'self'",
        "frame-ancestors 'none'", "upgrade-insecure-requests"))
    rules = {
        "Content-Security-Policy": csp,
        "Strict-Transport-Security": "max-age=31536000",   # sans includeSubDomains : autodiscover est chez IONOS
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Referrer-Policy": "strict-origin-when-cross-origin",
        "Cross-Origin-Opener-Policy": "same-origin",
        "Permissions-Policy": "camera=(), geolocation=(), microphone=(), payment=(), usb=()",
        "Cache-Control": "public, max-age=600",            # comme GitHub Pages
    }
    return ("/*\n" + "".join(f"  {k}: {v}\n" for k, v in rules.items())
            + "\n# Adresse d'essai : hors des moteurs de recherche\nhttps://:projet.:compte.workers.dev/*\n"
              "  X-Robots-Tag: noindex\n")


def webp_width(path: Path) -> int:
    """Largeur d'un WebP lue dans son en-tête (sans Pillow, absent du workflow Pages)."""
    b = path.read_bytes()[:30]
    if b[:4] != b"RIFF" or b[8:12] != b"WEBP":
        raise ValueError(f"pas un WebP : {path}")
    kind = b[12:16]
    if kind == b"VP8 ":
        return int.from_bytes(b[26:28], "little") & 0x3FFF
    if kind == b"VP8L":
        return (int.from_bytes(b[21:25], "little") & 0x3FFF) + 1
    if kind == b"VP8X":
        return int.from_bytes(b[24:27], "little") + 1
    raise ValueError(f"WebP inconnu ({kind!r}) : {path}")


def imgw_line() -> str:
    """Largeur de la grande version WebP de chaque photo (images/1920/), pour srcset."""
    widths = {str(f.relative_to(PORTAIL / "images" / "1920").with_suffix("")): webp_width(f)
              for f in sorted((PORTAIL / "images" / "1920").rglob("*.webp"))}
    return "const IMG_W=" + json.dumps(widths, separators=(",", ":")) + ";"


def check_photos(tpl: str) -> int:
    """Chaque photo a ses deux versions WebP ; l'image d'ouverture est annoncée à sa largeur réelle."""
    srcs = sorted((PORTAIL / "images").glob("*.jpg")) + sorted((PORTAIL / "images" / "peoples").glob("*.jpg"))
    missing = [str((PORTAIL / "images" / w / f.relative_to(PORTAIL / "images")).with_suffix(".webp")
                   .relative_to(PORTAIL))
               for f in srcs for w in ("960", "1920")
               if not (PORTAIL / "images" / w / f.relative_to(PORTAIL / "images")).with_suffix(".webp").exists()]
    if missing:
        print("photos sans leurs versions WebP (lancer python scripts/encode_images.py) :", missing, file=sys.stderr)
        return 1
    w = webp_width(PORTAIL / "images" / "1920" / f"{HERO}.webp")
    lit = re.findall(r"images/1920/home-hero\.webp (\d+)w|'\+x\+' (\d+)w", tpl)
    found = {int(a or b) for a, b in lit}
    if len(lit) != 2 or found != {w}:
        print(f"image d'ouverture : largeur annoncée {sorted(found)} dans le gabarit, réelle {w} px", file=sys.stderr)
        return 1
    return 0


def coa_line() -> str:
    """Blasons publiés (images/coa-<CODE>.webp) : la fiche d'État ne demande que ceux-là."""
    codes = sorted(f.stem[4:] for f in (PORTAIL / "images").glob("coa-*.webp"))
    return "const COA_HAS=" + json.dumps(codes) + ";"
ROOT_FILES = ("favicon.ico", "apple-touch-icon.png")
# Code qui n'a de sens qu'en ligne : le moteur MapLibre de la carte (le fichier unique garde la silhouette).
GL_ONLY = ("carte-gl.js",)
# Partage (ADR docs/decisions/2026-12-18-partage.md) : adresse publique, nom public, images d'aperçu
# (scripts/gen_og.py), pages d'aperçu des adresses sans # et leurs descriptions, en anglais.
SITE_URL = "https://balkanconfederation.com"
BRAND = "Balkan Confederation"
OG_DIR = PORTAIL / "images" / "og"
PEOPLE_ADJ = {"slo": "Slovene", "hrv": "Croat", "srb": "Serb", "bos": "Bosniak",
              "cng": "Montenegrin", "mkd": "Macedonian", "bul": "Bulgarian"}
# Sections publiques : route, titre (celui de l'onglet du portail), description.
SHARE_SECTIONS = (
    ("states", "States & territories",
     "The {states} States of the Balkan Confederation, {territorial} territorial States and {fed} confederal "
     "territories, with their flags, chief towns and key figures."),
    ("map", "Map of the Confederation",
     "Interactive map of the Balkan Confederation: {states} States, {mun_conf} confederal autonomous "
     "municipalities and {municipalities} municipalities."),
    ("institutions", "Institutions of the Confederation",
     "The institutions of the Balkan Confederation: the Kongres, the Narodni Sabor, the Konfederalno Veće, "
     "the Ustavni Sud and the confederal bodies."),
    ("council", "Konfederalno Veće",
     "The Konfederalno Veće, the executive of the Balkan Confederation: seven councillors, one for each "
     "constituent people."),
    ("votes", "Votes and majorities",
     "How the Balkan Confederation decides: the seven national delegations, the double key and every "
     "majority, played case by case."),
    ("security", "Security and Defence",
     "Security and defence of the Balkan Confederation: the armed forces, the Žandarmerija, the "
     "Konfederalni Istražni Biro and the intelligence agency."),
    ("constitution", "Constitution",
     "The Constitution of the Balkan Confederation: a preamble and {articles} articles in {titles} titles, in "
     "English and in the three regional standards."),
    ("journal", "Official Journal",
     "The Official Journal of the Balkan Confederation: laws and revisions of the Constitution, by date."),
    ("identity", "Language, alphabet & symbols",
     "The common language, the alphabet and the symbols of the Balkan Confederation."),
    ("alphabet", "South Slavic Latin alphabet, v3",
     "The South Slavic Latin alphabet, version 3: 32 letters, with ě, ñ, ļ and ã, and its Cyrillic "
     "counterpart."),
    ("symbols", "Symbols & heraldry of the Confederation",
     "The symbols of the Balkan Confederation: the winged lion, the civil flag, the State flag and the "
     "motto Naš dom, Our home."),
    ("autonomy", "Autonomous communities",
     "The {autonomous} autonomous entities within the States of the Balkan Confederation."),
    ("popular-votes", "Popular votes",
     "Popular votes in the Balkan Confederation: the next vote, the four voting Sundays of the year, initiatives, "
     "referendums and the double majority."),
    ("participation", "Confederal digital citizenship",
     "Confederal digital citizenship: how to become a citizen of the Balkan Confederation and take part."),
    ("register", "Become a citizen",
     "Become a citizen of the Balkan Confederation: your State follows from your municipality of origin, "
     "diaspora included."),
    ("legal", "Legal notice",
     "Legal notice of the portal of the Balkan Confederation: publisher, host, authentic texts, reuse and credits."),
    ("privacy", "Data protection",
     "What the portal of the Balkan Confederation records, why, and the rights of visitors and citizens."),
    ("contact", "Contact",
     "Write to the Balkan Confederation: one address for every request, and its public accounts."),
)
# Types de décision de la page des votes (slug de portail/js/regles.js) : titre, description.
SHARE_VOTES = (
    ("ordinary-law", "Ordinary law", "How an ordinary law is adopted: the majority of the Kongres, the quorum and the alarm."),
    ("consent", "Consent of the delegations", "Decisions that need the national delegations: five of seven, and the double key."),
    ("urgent-law", "Urgent law", "How an urgent law is adopted by the Kongres and the national delegations."),
    ("amendment", "Amendment of the Constitution", "Every majority an amendment of the Constitution must pass, one after the other."),
    ("entrenched", "Entrenched guarantees", "The guarantees that only the seven national delegations together can revise."),
    ("popular-initiative", "Popular initiative", "How a popular initiative is adopted: the majority of the people and of the States."),
    ("eight-states", "Initiative of eight States", "When eight States put a proposal forward, and why no single people can do it alone."),
    ("twelve-states", "Referendum of twelve States", "When twelve States call a referendum, and why no single people can do it alone."),
    ("council", "Decision of the Konfederalno Veće", "How the seven councillors decide: consensus, or four who hold the double key, or five."),
)
SHARE_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">
<meta name="theme-color" content="#1f2742">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{brand}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{alt}">
<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@balkangov">
<script>(function(h){{location.replace('/'+location.search+(h.indexOf('#/')===0?h:'#/{route}'));}})(location.hash);</script>
</head>
<body style="font:16px/1.5 Arial,sans-serif;background:#1f2742;color:#fff;padding:48px">
<p><a href="/#/{route}" style="color:#DFCC68">{title}</a></p>
</body>
</html>
"""
# Adresse inconnue (Pages sert 404.html) : une route connue est rouverte avec #, le reste va à l'accueil.
NOT_FOUND_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Page not found · {brand}</title>
<meta name="robots" content="noindex">
<script>
(function () {{
  var routes = {routes};
  var p = location.pathname.replace(/^\\/+|\\/+$/g, '').replace(/^BK-Conf(\\/|$)/i, '').split('/');
  var first = (p[0] || '').toLowerCase();
  if (first === 'state' && p[1]) p[1] = p[1].toUpperCase();
  var route = routes.indexOf(first) >= 0 ? [first].concat(p.slice(1)).join('/') : 'home';
  location.replace('/' + location.search + (location.hash.indexOf('#/') === 0 ? location.hash : '#/' + route));
}})();
</script>
</head>
<body style="font:16px/1.5 Arial,sans-serif;background:#1f2742;color:#fff;padding:48px">
<p>Page not found. <a href="/" style="color:#DFCC68">{brand}, official portal</a></p>
</body>
</html>
"""


def build_inline(out: Path = OUT_INLINE, asset_base: str = "") -> int:
    """Fichier unique. asset_base préfixe les liens restés relatifs (images, films, icône) :
    '' pour un fichier posé à côté de images/ et videos/, '../' pour _site/export/."""
    src = read_template()
    if src.count(COA_LINE) != 1:
        print(f"ligne absente du gabarit : {COA_LINE}", file=sys.stderr)
        return 1
    src = src.replace(COA_LINE, coa_line())
    if src.count(ADDR_LINE) != 1:
        print(f"ligne absente du gabarit : {ADDR_LINE}", file=sys.stderr)
        return 1
    src = src.replace(ADDR_LINE, "var BK_INLINE=1;\n" + ADDR_LINE)   # fichier unique : adresses en # seulement
    if src.count(IMGW_LINE) != 1:
        print(f"ligne absente du gabarit : {IMGW_LINE}", file=sys.stderr)
        return 1
    src = src.replace(IMGW_LINE, imgw_line())
    peuples = json.loads((DATA / "peuples.json").read_text())
    states = json.loads((DATA / "etats.json").read_text())
    aut = json.loads((DATA / "entites-autonomes.json").read_text())
    alpha = json.loads((DATA / "alfabet.json").read_text())
    flags = json.loads((DATA / "state_flags.json").read_text())
    flagnotes = json.loads((DATA / "flagnotes.json").read_text())
    geo = json.loads((DATA / "geo.json").read_text())
    stats = json.loads((DATA / "stats.json").read_text(encoding="utf-8"))
    opstine = json.loads((DATA / "opstine.json").read_text(encoding="utf-8"))
    # Films d'États (scripts/encode_video.py) : manifeste optionnel ; les fichiers
    # vidéo restent liés (videos/…), copiés à côté par le déploiement Pages.
    i18n = json.loads((DATA / "i18n.json").read_text(encoding="utf-8"))
    # Texte des pages dans les trois standards (ADR 2026-10-26-traduction-pages.md).
    textes = json.loads((DATA / "textes.json").read_text(encoding="utf-8"))
    credits_ = json.loads((DATA / "credits.json").read_text(encoding="utf-8"))   # crédits de #/legal
    vfile = DATA / "videos.json"
    videos = json.loads(vfile.read_text(encoding="utf-8")) if vfile.exists() else {}
    if asset_base:
        videos = {c: {k: (asset_base + v if isinstance(v, str) and v.startswith("videos/") else v)
                      for k, v in vd.items()} for c, vd in videos.items()}
    registre = json.loads((DATA / "registre.json").read_text(encoding="utf-8"))
    # Lecteur de la Constitution : sommaire (CORE) et fichiers chargés par portail/js/constitution.js
    # (titres, aperçus, carte de marge), sous leur chemin relatif à data/constitution/.
    cdir = DATA / "constitution"
    core = json.loads((cdir / "core.json").read_text(encoding="utf-8"))
    cx_data = {str(f.relative_to(cdir)): json.loads(f.read_text(encoding="utf-8"))
               for f in sorted(cdir.rglob("*.json")) if not f.name.startswith(("core.", "full."))}
    cx_full = {l: json.loads((cdir / f"full.{l}.json").read_text(encoding="utf-8")) for l in ("en", "zap", "sre", "ist")}
    # Carte (#/map) : l'index et sa silhouette ; ni communes ni MapLibre (son worker exige http(s)) :
    # dans le fichier unique, la carte reste en SVG (CA_EXPORT).
    carte = json.loads((DATA / "carte" / "index.json").read_text(encoding="utf-8"))
    communes = json.loads((DATA / "carte" / "communes.json").read_text(encoding="utf-8"))
    code = [PORTAIL / "vendor" / lib for lib in VENDOR] + \
        [f for d in CODE_DIRS for f in sorted((PORTAIL / d).glob("*")) if f.suffix in (".js", ".css") and f.name not in GL_ONLY]

    # Replace the bootstrap loader with inline assignment.
    inline_js = (
        f"PEUPLES={json.dumps(peuples, ensure_ascii=False)};\n"
        f"STATES={json.dumps(states, ensure_ascii=False)};\n"
        f"AUT={json.dumps(aut, ensure_ascii=False)};\n"
        f"ALPHA={json.dumps([[a['glyph'], a['ipa'], a['type']] for a in alpha], ensure_ascii=False)};\n"
        f"STATE_FLAGS={json.dumps(flags, ensure_ascii=False)};\n"
        f"FLAGNOTE={json.dumps(flagnotes, ensure_ascii=False)};\n"
        f"GEO={json.dumps(geo, ensure_ascii=False)};\n"
        f"STATS={json.dumps(stats, ensure_ascii=False)};\n"
        f"OPSTINE={json.dumps(opstine['m'], ensure_ascii=False, separators=(',', ':'))};\n"
        f"VIDEOS={json.dumps(videos, ensure_ascii=False, separators=(',', ':'))};\n"
        f"CREDITS={json.dumps(credits_, ensure_ascii=False, separators=(',', ':'))};\n"
        f"VT={{...VT,...{json.dumps(json.loads((DATA / 'votations.json').read_text(encoding='utf-8')), ensure_ascii=False)}}};\n"
        f"I18N={json.dumps(i18n, ensure_ascii=False, separators=(',', ':'))};\n"
        f"TX={json.dumps(textes, ensure_ascii=False, separators=(',', ':'))};\n"
        f"REGISTRE={{...REGISTRE,...{json.dumps(registre, ensure_ascii=False)}}};\n"
        f"CORE={json.dumps(core, ensure_ascii=False, separators=(',', ':'))};\n"
        f"CARTE={json.dumps(carte, ensure_ascii=False, separators=(',', ':'))};\nvar CA_EXPORT=1;\n"
        # recherche : les communes (elles mènent à leur État, la commune n'existant qu'en ligne)
        f"COMMUNES={json.dumps(communes['m'], ensure_ascii=False, separators=(',', ':'))};\n"
        f"var CX_DATA={json.dumps(cx_data, ensure_ascii=False, separators=(',', ':'))};\n"
        # recherche : aperçus et texte des articles, dans les quatre langues de l'interface
        + "".join(f"CIDX.{l}=CX_DATA['idx.{l}.json'];\n" for l in ("en", "zap", "sre", "ist"))
        + f"CFULL={json.dumps(cx_full, ensure_ascii=False, separators=(',', ':'))};\n" +
        # toutes les données sont là : chaque clé du chargement par page est marquée chargée
        "Object.keys(DATA_SRC).forEach(k=>{DATA_P[k]=Promise.resolve();});\n"
        + "".join(f"DATA_P[{json.dumps(f.parent.name + '/' + f.name)}]=Promise.resolve();\n" for f in code) +
        "boot();\n"
    )
    # Pas de préchargement dans le fichier unique (tout y est) ; DATA_V y reste vide.
    a, z = src.find("<!--préchargement:début-->"), src.find("<!--préchargement:fin-->")
    if a < 0 or z < a:
        sys.exit("bloc de préchargement absent du gabarit")
    src = src[:a] + "<script>const DATA_V='';</script>" + src[z + len("<!--préchargement:fin-->"):]
    # Le chargement du socle est remplacé par les données injectées (une seule occurrence).
    if src.count(BOOT_LINE) != 1:
        sys.exit(f"ligne d'amorce absente du gabarit : {BOOT_LINE}")
    src = src.replace(BOOT_LINE, inline_js)
    # Bibliothèques et code de page (lecteur, moteur) : scripts avant le script principal, qui les
    # appelle dès le premier rendu ; feuilles de style dans <head>. Ils ne font que se définir au
    # chargement ; chaque clé est marquée chargée (inline_js).
    tag = "<!--code:inline-->"
    esc_end = lambda t: t.replace("</script", "<\\/script")   # noqa: E731
    js = "".join("<script>\n" + esc_end(f.read_text(encoding="utf-8")) + "\n</script>\n"
                 for f in code if f.suffix == ".js")
    css = "".join(f"<style>\n{f.read_text(encoding='utf-8')}\n</style>\n" for f in code if f.suffix == ".css")
    if src.count(tag) != 1 or "</head>" not in src:
        sys.exit("ancre absente du gabarit (<!--code:inline--> ou </head>)")
    src = src.replace(tag, js, 1).replace("</head>", css + "</head>", 1)
    # Embed the OFL font files (Arimo, Sofia Sans Extra Condensed) as base64 so the
    # single file is fully self-contained (font url(fonts/...) -> data URI).
    fonts_dir = PORTAIL / "fonts"
    # Toutes les faces du gabarit : Arimo romain et italique, Sofia, un fichier par alphabet.
    woffs = sorted(set(re.findall(r"url\('fonts/([\w.-]+\.woff2)'\) format\('woff2'\)", src)))
    for need in ("arimo-latin.woff2", "sofia-latin.woff2"):
        if need not in woffs:
            sys.exit(f"police absente du template : {need}")
    for woff in woffs:
        fp = fonts_dir / woff
        ref = f"url('fonts/{woff}') format('woff2')"
        if not fp.exists():
            sys.exit(f"police absente du dépôt : {woff}")
        b64 = base64.b64encode(fp.read_bytes()).decode("ascii")
        src = src.replace(ref, f"url(data:font/woff2;base64,{b64}) format('woff2')")
    # Favicon inliné en data URI : le fichier unique reste self-contained (file://).
    # apple-touch-icon.png reste un lien relatif, copié à côté par le déploiement Pages.
    ico = PORTAIL / "favicon.ico"
    if ico.exists():
        b64 = base64.b64encode(ico.read_bytes()).decode("ascii")
        src = src.replace('href="favicon.ico"', f'href="data:image/x-icon;base64,{b64}"', 1)
    # Liens restés relatifs (images, icône) : préfixés pour un export posé hors de la racine.
    if asset_base:
        for head, tail in (('href="', 'apple-touch-icon.png"'), ('src="', 'images/'), ('`', 'images/')):
            if head + tail not in src:
                sys.exit(f"lien relatif attendu absent du template : {head + tail}")
            src = src.replace(head + tail, head + asset_base + tail)
        left = re.findall(r"""[`"'(=](?:images|videos)/""", src)
        if left:
            sys.exit(f"lien relatif non préfixé dans l'export : {left[:3]}")

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(src, encoding="utf-8")
    kb = len(src.encode("utf-8")) // 1024
    print(f"Build inline → {out.relative_to(ROOT)} ({kb} kB)")
    return 0


def _copytree(src: Path, dst: Path) -> None:
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("README.md", ".*"))


def _attr(s: str) -> str:
    return (s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;"))


def _article(a: str) -> str:
    """'7bis' → '7 bis' (numéros d'articles du sommaire)."""
    return re.sub(r"(\d)([a-z])", r"\1 \2", a)


def share_pages() -> list:
    """Pages d'aperçu des adresses sans # : (chemin, route, titre, description, image, texte alternatif)."""
    etats = json.loads((DATA / "etats.json").read_text(encoding="utf-8"))
    stats = json.loads((DATA / "stats.json").read_text(encoding="utf-8"))
    core = json.loads((DATA / "constitution" / "core.json").read_text(encoding="utf-8"))
    autonomes = json.loads((DATA / "entites-autonomes.json").read_text(encoding="utf-8"))
    n = {
        "territorial": sum(e["t"] == "T" for e in etats), "fed": sum(e["t"] == "F" for e in etats),
        "mun_conf": sum(e["t"] == "M" for e in etats), "autonomous": len(autonomes),
        "municipalities": f"{sum((s or {}).get('municipalities') or 0 for s in stats.values()):,}",
        "articles": sum(len(t["a"]) for t in core["toc"]), "titles": len(core["toc"]),
    }
    n["states"] = n["territorial"] + n["fed"]
    default = (f"{SITE_URL}/images/og/og-default.jpg", "Civil flag of the Balkan Confederation beside its name")

    def og(name, alt):
        """Image d'aperçu d'une page (scripts/gen_og.py), à défaut celle du site."""
        for ext in ("jpg", "png"):
            if (OG_DIR / f"og-{name}.{ext}").exists():
                return f"{SITE_URL}/images/og/og-{name}.{ext}", alt
        print(f"Aperçu : pas d'image pour {name} (scripts/gen_og.py), image par défaut", file=sys.stderr)
        return default

    pages = []
    for route, title, desc in SHARE_SECTIONS:
        pages.append((route, route, f"{title} · {BRAND}", desc.format(**n), *og(route, title)))
    for slug, title, desc in SHARE_VOTES:
        pages.append((f"votes/{slug}", f"votes/{slug}", f"{title} · Votes and majorities · {BRAND}", desc,
                      *og("votes", "Votes and majorities")))
    idx = json.loads((DATA / "constitution" / "idx.en.json").read_text(encoding="utf-8"))
    for t in core["toc"]:
        name, first, last = t["name"][0], _article(t["a"][0]), _article(t["a"][-1])
        path = f"constitution/{t['id']}"
        pages.append((path, path, f"Title {t['num']} · {name} · Constitution · {BRAND}",
                      f"Title {t['num']} of the Constitution of the Balkan Confederation, {name}: "
                      f"Articles {first} to {last} ({len(t['a'])} articles).", *og(t["id"], f"Title {t['num']}, {name}")))
        for a in t["a"]:
            num, head, text = idx[f"art-{a}"]
            text = " ".join(re.sub(r"[`*_]", "", text).split())
            if len(text) > 200:
                text = text[:200].rsplit(" ", 1)[0].rstrip(" ,;:.") + "…"
            pages.append((f"{path}/art-{a}", f"{path}/art-{a}", f"Art. {num} · {head} · Constitution · {BRAND}", text,
                          *og(f"art-{a}", f"Article {num}, {head}")))
    pages.append(("constitution/preamble", "constitution/preamble", f"Preamble · Constitution · {BRAND}",
                  "The preamble of the Constitution of the Balkan Confederation.",
                  *og("preamble", "Preamble of the Constitution")))
    for e in etats:
        c, s = e["c"], stats.get(e["c"]) or {}
        pop = f"{s['population']:,} inhabitants" if s.get("population") else ""
        mun = s.get("municipalities")
        if e["t"] == "T":
            desc = (f"{e['n']} ({c}), territorial State of the {PEOPLE_ADJ[e['p']]} people in the Balkan "
                    f"Confederation. Chief town {e['ch']}"
                    + (f"; {pop}" if pop else "")
                    + (f", {mun} municipalit{'y' if mun == 1 else 'ies'}" if mun else "") + ".")
        else:
            kind = "confederal territory" if e["t"] == "F" else "confederal autonomous municipality"
            role = (e["ch"].replace("&amp;", "and").replace("&", "and")).lower()
            desc = f"{e['n']} ({c}), {kind} of the Balkan Confederation: {role}." + (f" {pop}." if pop else "")
        img = og(c, f"{e['n']}, {c}, with its flag")
        pages.append((f"state/{c}", f"state/{c}", f"{e['n']} · {BRAND}", desc, *img))
        pages.append((f"map/{c}", f"map/{c}", f"{e['n']} on the map · {BRAND}", desc, *img))
    return pages


def build_share(tpl: str) -> int:
    """Pages d'aperçu des adresses sans #, 404.html, robots.txt et sitemap.xml dans _site/."""
    if not (OG_DIR / "og-default.jpg").exists():
        print("Image de partage absente : portail/images/og/og-default.jpg (scripts/gen_og.py)", file=sys.stderr)
        return 1
    block = re.search(r"const ROUTES=\{(.*?)\n\};", tpl, re.S)
    routes = sorted(set(re.findall(r"'([\w-]+)':\[v", block.group(1))) | {"state"}) if block else []
    if not routes:
        print("Table ROUTES introuvable dans le gabarit", file=sys.stderr)
        return 1
    # les adresses que le gabarit affiche (ADDR) ont toutes leur page d'aperçu, et réciproquement
    for const, wanted in (("SECTIONS", SHARE_SECTIONS), ("VOTES_T", SHARE_VOTES)):
        m = re.search(rf"const {const}=\[(.*?)\]", tpl, re.S)
        if not m or set(re.findall(r"'([\w-]+)'", m.group(1))) != {x[0] for x in wanted}:
            print(f"ADDR.{const} (gabarit) et les pages d'aperçu du build ne listent pas les mêmes adresses", file=sys.stderr)
            return 1
    pages = share_pages()
    for path, route, title, desc, image, alt in pages:
        if path.split("/")[0] not in routes:
            print(f"Page d'aperçu sans route du portail : {path}", file=sys.stderr)
            return 1
        out = SITE / path / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(SHARE_PAGE.format(title=_attr(title), desc=_attr(desc), url=f"{SITE_URL}/{path}/",
                                         image=image, alt=_attr(alt), brand=BRAND, route=route),
                       encoding="utf-8")
    (SITE / "404.html").write_text(NOT_FOUND_PAGE.format(brand=BRAND, routes=json.dumps(routes)),
                                   encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n",
                                     encoding="utf-8")
    urls = [f"{SITE_URL}/"] + [f"{SITE_URL}/{p[0]}/" for p in pages]   # Pages ajoute la barre finale
    (SITE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    print(f"Partage → {len(pages)} pages d'aperçu, 404.html, robots.txt, sitemap.xml ({len(urls)} adresses)")
    return 0


# Aucun cadratin (—) dans un texte public (ADR 2026-12-19-tirets-et-signes.md) : ni dans les données
# publiées, ni dans les chaînes du gabarit et du code de page (commentaires exceptés). Le demi-cadratin (–)
# reste aux intervalles, aux scores et aux noms de routes.
def check_tirets() -> int:
    bad = []
    files = [DATA / f for f in DATA_FILES] + [fp for d in DATA_DIRS for fp in sorted((DATA / d).rglob("*.json"))]
    for fp in files:
        n = fp.read_text(encoding="utf-8").count("\u2014")
        if n:
            bad.append(f"{fp.relative_to(ROOT)} ({n})")
    for fp in [TEMPLATE] + sorted((PORTAIL / "js").glob("*.js")):
        s = re.sub(r"/\*.*?\*/|<!--.*?-->", "", fp.read_text(encoding="utf-8"), flags=re.S)
        n = re.sub(r"(?m)^\s*//.*$", "", s).count("\u2014")
        if n:
            bad.append(f"{fp.relative_to(ROOT)} ({n})")
    if bad:
        print("Cadratin (—) dans un texte public :", ", ".join(bad), file=sys.stderr)
        return 1
    return 0


def check_registre() -> int:
    """Registre ouvert (`api`) : l'adresse de contact et le responsable du traitement sont publiés sur
    #/privacy (ADR 2026-12-23-pages-legales.md)."""
    r = json.loads((DATA / "registre.json").read_text(encoding="utf-8"))
    missing = [k for k in ("contact", "controller") if r.get("api") and not r.get(k)]
    if missing:
        print("registre.json : `api` sans", " ni ".join(missing), file=sys.stderr)
        return 1
    return 0


def check_votations() -> int:
    """Votations (ADR 2026-12-23-votations.md) : quatre dates par an, tous des dimanches (art. 124 bis)."""
    v = json.loads((DATA / "votations.json").read_text(encoding="utf-8"))
    bad = [f"année {y} : quatre dates attendues" for y, ds in v["overrides"].items() if len(ds) != 4]
    if len(v["rule"]) != 4:
        bad.append("rule : quatre dimanches attendus")
    dates = [d for ds in v["overrides"].values() for d in ds] + [i["date"] for i in v["items"] if i["date"]]
    for d in dates:
        try:
            if date.fromisoformat(d).weekday() != 6:
                bad.append(f"{d} n'est pas un dimanche")
        except ValueError:
            bad.append(f"date illisible : {d}")
    if bad:
        print("votations.json :", " ; ".join(bad), file=sys.stderr)
    return 1 if bad else 0


def check_polices(tpl: str) -> int:
    """Un fichier par alphabet (scripts/decoupe_polices.py) : chaque face du gabarit existe dans
    portail/fonts/ et déclare la plage de son alphabet ; chaque fichier découpé est déclaré."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import decoupe_polices as dp
    faces = dp.template_ranges(tpl)
    bad = [f"{f} absent de portail/fonts/" for f in faces if not (PORTAIL / "fonts" / f).exists()]
    for f, r in faces.items():
        m = re.fullmatch(r"(.+)-(" + "|".join(dp.RANGES) + r")\.woff2", f)
        if m and r != dp.RANGES[m.group(2)]:
            bad.append(f"{f} : unicode-range différente de decoupe_polices.RANGES")
        elif not m and r is not None:
            bad.append(f"{f} : unicode-range sans alphabet")
    for fp in dp.outputs():
        if fp.exists() and fp.name not in faces:
            bad.append(f"{fp.name} découpé mais pas déclaré dans le gabarit")
    if bad:
        print("Polices :", "; ".join(bad), file=sys.stderr)
        return 1
    return 0


def build_linked() -> int:
    """_site/ : gabarit, données de la liste blanche, fichiers, export du fichier unique."""
    tpl = read_template()
    # Chaque fichier de la table DATA_SRC du gabarit doit être publié, et réciproquement.
    fetched = set(re.findall(r":\['([\w.-]+\.json)',d=>", tpl))
    if fetched != set(DATA_FILES):
        print("Liste blanche et gabarit divergent :",
              "non publiés", sorted(fetched - set(DATA_FILES)) or "–",
              "; publiés sans être chargés", sorted(set(DATA_FILES) - fetched) or "–", file=sys.stderr)
        return 1
    missing = [f for f in DATA_FILES if not (DATA / f).exists()]
    missing += [f"{d}/{f}" for d, f in DATA_DIRS.items() if not (DATA / d / f).exists()]
    missing += [d for d in ASSET_DIRS if not (PORTAIL / d).is_dir()]
    missing += [f for f in ROOT_FILES if not (PORTAIL / f).exists()]
    if missing:
        print("Fichiers manquants :", ", ".join(missing), file=sys.stderr)
        return 1
    if check_tirets() or check_polices(tpl):
        return 1

    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / "data").mkdir(parents=True)
    # Version des données : empreinte des fichiers publiés, ajoutée aux adresses des fetch(), pour
    # qu'un gabarit nouveau ne lise pas des données restées dans le cache (max-age=600 sur Pages).
    h = hashlib.sha256()
    for f in DATA_FILES:
        h.update(f.encode() + b"\0" + (DATA / f).read_bytes())
        shutil.copy2(DATA / f, SITE / "data" / f)
    for d in DATA_DIRS:
        for fp in sorted((DATA / d).rglob("*.json")):
            h.update(str(fp.relative_to(DATA)).encode() + b"\0" + fp.read_bytes())
        _copytree(DATA / d, SITE / "data" / d)
    for d in CODE_DIRS:   # le code de page porte la même version que les données
        for fp in sorted((PORTAIL / d).glob("*")):
            h.update(f"{d}/{fp.name}".encode() + b"\0" + fp.read_bytes())
    for line in (DATA_V_LINE, COA_LINE, IMGW_LINE):
        if tpl.count(line) != 1:
            print(f"ligne absente du gabarit : {line}", file=sys.stderr)
            return 1
    tpl = tpl.replace(COA_LINE, coa_line()).replace(IMGW_LINE, imgw_line())
    (SITE / "index.html").write_text(
        tpl.replace(DATA_V_LINE, f"const DATA_V='?v={h.hexdigest()[:10]}';"), encoding="utf-8")
    # Un drapeau par fichier (data/flags/<CODE>.json) : la fiche d'État ne charge que le sien
    # (ADR 2026-12-19-images-legeres.md) ; la grille et la page des symboles gardent state_flags.json.
    fdir = SITE / "data" / "flags"
    fdir.mkdir(parents=True, exist_ok=True)
    for code, uri in json.loads((DATA / "state_flags.json").read_text(encoding="utf-8")).items():
        (fdir / f"{code}.json").write_text(json.dumps(uri), encoding="utf-8")
    # Chaque photo a ses deux versions WebP (scripts/encode_images.py), proposées dans srcset.
    if check_photos(tpl):
        return 1
    for d in ASSET_DIRS:
        _copytree(PORTAIL / d, SITE / d)
    for f in ROOT_FILES:
        shutil.copy2(PORTAIL / f, SITE / f)
    rc = build_share(tpl)
    if rc:
        return rc
    rc = build_inline(SITE / "export" / "index.html", asset_base="../")
    if rc:
        return rc

    if HOTE == "cloudflare":
        (SITE / "_headers").write_text(headers_file(), encoding="utf-8")

    data_kb = sum(f.stat().st_size for f in (SITE / "data").rglob("*.json")) // 1024
    print(f"Build lié → {SITE.relative_to(ROOT)}/ (index.html "
          f"{(SITE / 'index.html').stat().st_size // 1024} kB, data/ {data_kb} kB en "
          f"{len(DATA_FILES)} fichiers et {', '.join(d + '/' for d in DATA_DIRS)}, export/index.html)")
    print("Servir avec :  cd _site && python -m http.server 8000   puis http://localhost:8000")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inline", action="store_true", help="fichier unique à la racine du dépôt")
    ap.add_argument("--hote", choices=HOTES, default="github", help="hébergeur du site publié")
    args = ap.parse_args()
    global HOTE
    HOTE = args.hote
    if check_registre() or check_votations():
        return 1
    if args.inline and check_tirets():
        return 1
    return build_inline() if args.inline else build_linked()


if __name__ == "__main__":
    sys.exit(main())
