#!/usr/bin/env python3
"""
encode_images.py — version légère des photos du portail, pour les petits écrans.

Pour chaque photo de portail/images/*.jpg et portail/images/peoples/*.jpg (les images de
partage images/og/ restent en JPEG), écrit portail/images/960/<nom>.webp : 960 px de large au
plus, WebP qualité 78. Le portail les propose dans srcset à côté du JPEG d'origine (« 960w » et
« 1920w ») : un téléphone prend le WebP, un grand écran garde le JPEG (ADR 2026-12-19-images-legeres.md).

Une photo ajoutée ou remplacée : relancer ce script. scripts/build_portail.py refuse de construire
le site si une photo n'a pas sa version légère, ou si celle-ci est plus ancienne que la photo.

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
OUT = IMAGES / "960"
WIDTH = 960
QUALITY = 78


def sources():
    """Photos du portail : la racine d'images/ et la galerie des peuples."""
    return sorted(IMAGES.glob("*.jpg")) + sorted((IMAGES / "peoples").glob("*.jpg"))


def target(src: Path) -> Path:
    return OUT / src.relative_to(IMAGES).with_suffix(".webp")


def stale(src: Path) -> bool:
    t = target(src)
    return not t.exists() or t.stat().st_mtime < src.stat().st_mtime


def encode(src: Path) -> int:
    t = target(src)
    t.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert("RGB")
    if im.width > WIDTH:
        im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
    im.save(t, "WEBP", quality=QUALITY, method=6)
    return t.stat().st_size


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--check", action="store_true", help="signale sans écrire")
    args = ap.parse_args()
    todo = [s for s in sources() if stale(s)]
    if args.check:
        for s in todo:
            print(f"version légère absente ou périmée : {target(s).relative_to(ROOT)}", file=sys.stderr)
        return 1 if todo else 0
    before = after = 0
    for s in todo:
        before += s.stat().st_size
        after += encode(s)
    print(f"{len(todo)} photo(s) encodée(s) sur {len(sources())} ; "
          f"{before // 1024} Ko de JPEG → {after // 1024} Ko de WebP 960 px")
    return 0


if __name__ == "__main__":
    sys.exit(main())
