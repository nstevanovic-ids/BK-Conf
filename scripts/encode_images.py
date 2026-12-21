#!/usr/bin/env python3
"""
encode_images.py — versions WebP des photos du portail, petite et grande.

Pour chaque photo de portail/images/*.jpg et portail/images/peoples/*.jpg (les images de
partage images/og/ restent en JPEG), écrit :

    portail/images/960/<nom>.webp   960 px de large au plus, qualité 78 (téléphones)
    portail/images/1920/<nom>.webp  largeur d'origine, 1920 px au plus, qualité 76 (grands écrans)

Le portail les propose dans srcset avec leur largeur réelle (table IMG_W écrite au build) ; le
JPEG d'origine reste la source de vérité et l'attribut src de repli (ADR 2026-12-19-images-legeres.md
et 2026-12-21-polices-par-alphabet.md).

Une photo ajoutée ou remplacée : relancer ce script. scripts/build_portail.py refuse de construire
le site si une photo n'a pas ses deux versions.

Usage :
    python scripts/encode_images.py            # écrit les versions manquantes ou périmées
    python scripts/encode_images.py --check    # signale sans écrire (code 1 si quelque chose manque)
"""
import argparse
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "portail" / "images"
SIZES = {960: 78, 1920: 76}   # largeur maximale → qualité WebP


def sources():
    """Photos du portail : la racine d'images/ et la galerie des peuples."""
    return sorted(IMAGES.glob("*.jpg")) + sorted((IMAGES / "peoples").glob("*.jpg"))


def target(src: Path, width: int) -> Path:
    return IMAGES / str(width) / src.relative_to(IMAGES).with_suffix(".webp")


def stale(src: Path) -> list:
    return [w for w in SIZES
            if not target(src, w).exists() or target(src, w).stat().st_mtime < src.stat().st_mtime]


def encode(src: Path, widths) -> int:
    n = 0
    im0 = Image.open(src).convert("RGB")
    for w in widths:
        t = target(src, w)
        t.parent.mkdir(parents=True, exist_ok=True)
        im = im0
        if im.width > w:
            im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save(t, "WEBP", quality=SIZES[w], method=6)
        n += t.stat().st_size
    return n


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--check", action="store_true", help="signale sans écrire")
    args = ap.parse_args()
    todo = {s: stale(s) for s in sources()}
    todo = {s: w for s, w in todo.items() if w}
    if args.check:
        for s, ws in todo.items():
            for w in ws:
                print(f"version WebP absente ou périmée : {target(s, w).relative_to(ROOT)}", file=sys.stderr)
        return 1 if todo else 0
    before = after = 0
    for s, ws in todo.items():
        before += s.stat().st_size
        after += encode(s, ws)
    print(f"{len(todo)} photo(s) encodée(s) sur {len(sources())} ; "
          f"{before // 1024} Ko de JPEG → {after // 1024} Ko de WebP")
    return 0


if __name__ == "__main__":
    sys.exit(main())
