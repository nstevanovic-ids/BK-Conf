# ADR 2026-12-28 · La Constitution suit l'écriture de l'interface

## Statut
Accepté le 2026-12-28, retour de l'auteur : « une partie n'est pas en cyrillique quand on est en
cyrillique ». Amende la décision 6 de l'ADR 2026-11-23-lecteur-constitution.md.

## Constat
En središñi cyrillique, les menus et les titres de page étaient en cyrillique, mais le préambule, la
liste des titres et les articles restaient en latin : la bascule Lat / Ћир ne touchait que l'interface.

## Décision
- Le texte dans la langue de l'interface s'ouvre dans l'écriture de l'interface et suit la bascule de
  l'en-tête, sur la page comme d'une page à l'autre.
- Un texte d'un autre standard s'ouvre toujours dans son écriture première (središñi latin, istočni
  cyrillique). La barre du lecteur change l'écriture du texte seul.
- L'adresse porte l'écriture quand elle diffère de celle de l'interface (`/sre`, `/sre-cyr`, `/ist-lat`).
- Les suffixes d'articles passent aussi en cyrillique, dans le texte comme dans la marge : бис, тер,
  кватер, квинквиес, сексиес, септиес, октиес (`CYR_SUF`, gabarit et `scripts/textes.py`).
- Restent en latin : alphabet, lettres et noms officiels cités (ADR 2026-12-19-latin-garde.md).
