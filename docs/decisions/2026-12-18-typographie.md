# ADR 2026-12-18 — Échelle de tailles, italique réel, signes auto-hébergés

## Statut
Accepté le 2026-12-18 par l'auteur (« go pour la typo »), après l'audit du portail (axe
« Typographie et polices », 11/20). Amende l'ADR 2026-10-23-typographie.md, dont les deux familles
restent : Arimo pour le texte, Sofia Sans Extra Condensed pour les titres.
Point 4 remplacé le 2026-12-19 par l'ADR 2026-12-19-tirets-et-signes.md : les signes sont dessinés en
SVG, les polices de signes retirées.

## Constats de l'audit
- 42 tailles distinctes en Arimo et 39 en Sofia sur 24 pages, dont 29 entre 10 et 16 px : chaque
  CSS reprise des prototypes (carte, Constitution, votes) avait son échelle.
- Champs de saisie en Arial (les `input` n'héritaient pas de la police), touches `kbd` de la carte en
  `monospace` du système.
- Italique de synthèse : Arimo était chargé sans italique (pied de page de chaque page, devise de
  l'accueil).
- ✓ ✕ ▾ ◂ ▸ ◇ ⌘ ↺ ↵ absents des deux polices, ⅔ retiré du sous-ensemble d'Arimo : chaque système
  les dessinait avec sa propre police. « ⌘K » affiché aussi sous Windows.

## Décision
1. **Échelle** : dix tailles en variables (`--fs-1` à `--fs-10`) dans `:root` du gabarit, partagées
   par `css/carte.css`, `css/constitution.css` et `css/votes.css` : 12, 13, 14, 16, 18, 20 px pour le
   texte ; 24, 32, 40, 48 px pour les titres et les chiffres. Toute taille fixe en est une ; 12 px
   est le plancher. Restent hors échelle : les grands titres en `clamp()` (fluides), les tailles en
   `em`, et les règles qui stylent du SVG (leurs unités suivent la `viewBox` du dessin).
2. **Champs et touches** : `input, select, textarea, kbd` héritent de la police du site.
3. **Italique** : Arimo Italic (variable, même sous-ensemble que le romain) est servi en vraie face,
   téléchargé seulement là où un texte est en italique. L'interface n'en a plus : pied de page et
   devise de l'accueil passent en romain ; l'italique reste aux mots étrangers dans un texte.
4. **Signes** : ✓ ✕ ▾ ◂ ▸ ◇ ⌘ (Noto Sans Symbols 2) et ↺ ↵ (Noto Sans Math), réduits à ces signes
   (`fonts/symboles.woff2`, `fonts/fleches.woff2`, 2,4 Ko en tout), déclarés comme faces d'Arimo
   avec `unicode-range` et les mêmes descripteurs que le romain (400 700), sinon le navigateur ne les
   consulte pas. Ils ne se téléchargent que si l'un de ces signes s'affiche. Arimo est ressous-ensemblé
   depuis la même source (Google Fonts, v1.341) avec les fractions U+2150–215F (⅔).
5. **Raccourci de recherche** : « ⌘K » sur Apple, « Ctrl K » ailleurs.
6. **ѣ et l'API dans les titres** : Sofia Sans Extra Condensed ne les a pas, même complète
   (v4.101, 606 signes). Ils s'affichent en Arimo, déclaré en second dans la pile des titres ; la
   règle « toute police doit couvrir ѣ et l'API » vaut pour la pile, pas pour chaque police.

## Mesures (Chrome, 24 pages en anglais et 9 en istočni)
- Tailles distinctes : Arimo 42 → 11, Sofia 39 → 22 (le reste : `clamp()` et `em`).
- Glyphes dessinés par une police du système : 124 → 0 ; nœuds en Arial ou `monospace` : 11 → 0 ;
  nœuds en italique de synthèse : 66 → 0.
- Aucun nouveau texte coupé ni débordement de page (bureau 1366 px, mobile 390 px, 24 pages).

## Conséquences
- Une taille nouvelle s'écrit `var(--fs-N)` ; une valeur en px ou en rem hors échelle est un écart.
- Le fichier unique embarque toutes les faces (4,39 Mo au lieu de 4,20).
- La carte citoyenne exportée n'embarque que la face romaine d'Arimo.
