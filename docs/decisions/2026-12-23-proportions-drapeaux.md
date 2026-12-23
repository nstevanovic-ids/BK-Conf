# ADR 2026-12-23 · Aucun drapeau étiré

## Statut
Signalé par l'auteur le 2026-12-23 (Istočna Hercegovina, Zapadna Hercegovina, Istra).

## Contexte
Neuf drapeaux encodés avant le 2026-10-14 avaient été forcés à 600 × 400 : HI-12 (carré à l'origine), HZ-13, IS-14,
BA-01, BN-04, BZ-05, CG-06, CM-07, LG-19. Les sources étaient justes.

## Décision
- Ré-encodés à la proportion de leur source ; `encode_drapeaux.py` garde toujours cette proportion (600 px de large
  au plus) et `--verify` signale un drapeau étiré.
- Fiche d'État : drapeau entier, à sa proportion (`flagSVG(s,true)`). Cadres 3:2 (grille, recherche, carte
  citoyenne) : côtés coupés pour un drapeau plus long, jamais d'étirement ; un drapeau presque carré y est montré
  entier (`flagFit`).
