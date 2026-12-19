# ADR 2026-12-19 · Passages gardés en latin dans la Constitution cyrillique

## Statut
Accepté le 2026-12-19 (« Oui fais tout »), suite de l'audit du portail.

## Constat
Le lecteur affiche les textes središñi et istočni en cyrillique par conversion lettre à lettre. Les
articles qui décrivent l'alphabet latin unifié devenaient faux : la liste des 32 lettres de l'art. 129
donnait « Е е · Е е », « Нь нь », « Дж дж », « la lettre ě » devenait « буквата е », et les noms
officiels cités dans l'alphabet unifié (« južnoslovenski jezik », noms de référence des standards)
passaient en transcription bulgare (« южнословенски йезик »).

## Décision
- Dans les textes de la Constitution, un passage entre accents graves (`…`) reste en latin quelle que
  soit l'écriture d'affichage : `scripts/build_lecteur.py` le rend en
  `<span class="cx-lt" translate="no">`, que la conversion et la bascule glyphe par glyphe sautent ;
  la recherche et les aperçus le lisent sans les accents graves.
- Balisés dans `v4.sre.md` et `v4.ist.md` : la liste des 32 lettres (art. 129), les lettres citées
  (voyelles, ě, ñ, ļ, x, ç, art. 129 et 130) et leur notation phonétique (/dʒ/…) ; dans `v4.ist.md`, les noms officiels cités entre
  parenthèses à l'art. 128 (*južnoslovenski jezik*, *zapadni standard*, *središñi standard*, *istočni
  standard*). Le texte courant središñi, qui est le standard lui-même, reste converti.
- Même règle que le reste du portail : l'alphabet reste en latin (`translate="no"`).
