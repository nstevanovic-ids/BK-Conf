#!/usr/bin/env python3
"""
decoupe_polices.py — découpe les polices du portail par alphabet (ADR 2026-12-21-polices-par-alphabet.md).

Les fontes complètes (Arimo romain et italique, Sofia Sans Extra Condensed) sont gardées dans
images-sources/polices/. Ce script écrit dans portail/fonts/ un fichier par alphabet :

    <nom>-latin.woff2      latin et latin étendu, ponctuation, flèches, symboles
    <nom>-api.woff2        alphabet phonétique international et diacritiques combinants
    <nom>-cyrillique.woff2 cyrillique et cyrillique étendu (U+0400–052F)
    <nom>-grec.woff2       grec (U+0370–03FF)
Un alphabet dont la fonte n'a aucun caractère n'a pas de fichier (Sofia n'a pas l'API).

Le gabarit les déclare avec les mêmes unicode-range (constante RANGES) : le navigateur ne
télécharge que les fichiers dont la page affiche au moins un caractère. Une page en anglais ne
charge que le latin ; une page en cyrillique charge le latin (chiffres, ponctuation) et le
cyrillique ; l'API ne part qu'avec la page de l'alphabet ou l'article 129. Le script vérifie que chaque caractère de la fonte complète tombe dans un et un seul
fichier ; scripts/build_portail.py vérifie que le gabarit déclare les mêmes plages.

Usage :
    python scripts/decoupe_polices.py            # écrit les fichiers (fontTools et brotli requis)
    python scripts/decoupe_polices.py --check    # code 1 si un fichier manque ou est plus ancien que sa source
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "images-sources" / "polices"
OUT = ROOT / "portail" / "fonts"

# Fonte complète → préfixe des fichiers publiés.
FONTS = {
    "arimo.woff2": "arimo",
    "arimo-italic.woff2": "arimo-italic",
    "sofia-sans-extra-condensed.woff2": "sofia",
}
# Plages par alphabet, recopiées telles quelles dans les unicode-range du gabarit.
RANGES = {
    "latin": "U+0000-024F,U+1E00-1EFF,U+2000-206F,U+20A0-20CF,U+2100-214F,U+2150-218F,"
             "U+2190-21FF,U+2200-22FF,U+25A0-25FF,U+FB00-FB06",
    # API et diacritiques combinants : seulement la page de l'alphabet et l'article 129.
    "api": "U+0250-02FF,U+0300-036F",
    "cyrillique": "U+0400-052F",
    "grec": "U+0370-03FF",
}


def spans(r: str):
    for part in r.split(","):
        a, _, b = part.strip()[2:].partition("-")
        yield int(a, 16), int(b or a, 16)


def alphabet_of(cp: int):
    hits = [k for k, r in RANGES.items() if any(a <= cp <= b for a, b in spans(r))]
    return hits


def outputs():
    return [OUT / f"{p}-{k}.woff2" for p in FONTS.values() for k in RANGES]


def stale() -> list:
    bad = []
    for src, p in FONTS.items():
        s = SRC / src
        if not s.exists():
            bad.append(f"source absente : {s.relative_to(ROOT)}")
            continue
        for k in RANGES:
            t = OUT / f"{p}-{k}.woff2"
            if not t.exists() or t.stat().st_mtime < s.stat().st_mtime:
                bad.append(str(t.relative_to(ROOT)))
    return bad


def split() -> int:
    from fontTools import subset
    from fontTools.ttLib import TTFont

    OUT.mkdir(parents=True, exist_ok=True)
    for src, p in FONTS.items():
        full = TTFont(SRC / src)
        cps = sorted(full.getBestCmap())
        # Chaque caractère de la fonte dans un et un seul fichier.
        orphan = [f"U+{c:04X}" for c in cps if len(alphabet_of(c)) != 1]
        if orphan:
            print(f"{src} : caractères hors des plages ou dans deux plages : {', '.join(orphan[:20])}",
                  file=sys.stderr)
            return 1
        sizes = []
        for k, r in RANGES.items():
            n = sum(1 for c in cps if alphabet_of(c) == [k])
            t = OUT / f"{p}-{k}.woff2"
            if not n:
                t.unlink(missing_ok=True)
                continue
            opts = subset.Options()
            opts.flavor = "woff2"
            opts.layout_features = ["*"]
            opts.name_IDs = ["*"]
            opts.notdef_outline = True
            sub = subset.Subsetter(opts)
            sub.populate(unicodes=subset.parse_unicodes(r))
            f = TTFont(SRC / src)
            sub.subset(f)
            f.flavor = "woff2"
            f.save(t)
            sizes.append(f"{k} {n} car. {t.stat().st_size // 1024} Ko")
        print(f"{src} ({(SRC / src).stat().st_size // 1024} Ko, {len(cps)} car.) → " + " · ".join(sizes))
    return 0


def template_ranges(tpl: str) -> dict:
    """{fichier: unicode-range} des @font-face du gabarit."""
    out = {}
    for m in re.finditer(r"@font-face\{[^}]*?src:url\('fonts/([\w.-]+\.woff2)'\)[^}]*\}", tpl):
        r = re.search(r"unicode-range:([^;}]+)", m.group(0))
        out[m.group(1)] = r.group(1).strip() if r else None
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--check", action="store_true", help="signale sans écrire")
    args = ap.parse_args()
    if args.check:
        bad = stale()
        for b in bad:
            print("à régénérer :", b, file=sys.stderr)
        return 1 if bad else 0
    return split()


if __name__ == "__main__":
    sys.exit(main())
