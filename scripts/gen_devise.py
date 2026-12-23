#!/usr/bin/env python3
"""
gen_devise.py — tracés de la devise dans les deux écritures, pour l'arrivée de l'accueil
(portail/js/arrivee.js, ADR docs/decisions/2026-12-23-arrivee-accueil.md).

Les lettres sont découpées dans un aplat, sur un canvas : des tracés, et non du texte, pour ne pas
attendre les polices et garder partout le « д » à la bulgare, forme par défaut de Sofia. Source :
images-sources/polices/sofia-sans-extra-condensed.woff2, graisse 700. Repère : 1000 unités par
cadratin, ligne de base à 0, y vers le bas.

Usage : python scripts/gen_devise.py   (demande fonttools, brotli et uharfbuzz ; en local seulement)
Écrit le bloc entre les deux repères « tracés » de portail/js/arrivee.js.
"""
import io
import json
import re
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "images-sources" / "polices" / "sofia-sans-extra-condensed.woff2"
OUT = ROOT / "portail" / "js" / "arrivee.js"
WORDS = ("Naš", "dom", "Naš dom", "Наш", "дом", "Наш дом")


def main():
    font = instancer.instantiateVariableFont(TTFont(FONT), {"wght": 700})
    font.flavor = None
    buf = io.BytesIO()
    font.save(buf)
    hbf = hb.Font(hb.Face(buf.getvalue()))
    glyphs, order, k = font.getGlyphSet(), font.getGlyphOrder(), 1000 / font["head"].unitsPerEm
    out = {}
    for word in WORDS:
        b = hb.Buffer()
        b.add_str(word)
        b.guess_segment_properties()
        hb.shape(hbf, b)
        pen, x = SVGPathPen(glyphs, ntos=lambda v: str(round(v))), 0
        for info, pos in zip(b.glyph_infos, b.glyph_positions):
            glyphs[order[info.codepoint]].draw(TransformPen(pen, (k, 0, 0, -k, (x + pos.x_offset) * k, 0)))
            x += pos.x_advance
        out[word] = [round(x * k), pen.getCommands()]
    block = "/*tracés:début*/const G=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";/*tracés:fin*/"
    src = OUT.read_text(encoding="utf-8")
    new, n = re.subn(r"/\*tracés:début\*/.*?/\*tracés:fin\*/", lambda _: block, src, flags=re.S)
    if n != 1:
        raise SystemExit("repères « tracés » introuvables dans portail/js/arrivee.js")
    OUT.write_text(new, encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)} : {len(out)} tracés, {len(block)} caractères")


if __name__ == "__main__":
    main()
