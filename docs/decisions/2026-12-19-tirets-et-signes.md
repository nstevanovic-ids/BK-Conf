# ADR 2026-12-19 — Aucun cadratin dans un texte public, signes de l'interface en SVG

## Statut
Accepté le 2026-12-19, sur la remarque de l'auteur après la fusion de la PR #96 : « Dans la page
constitution il y a toujours des cadratins et des polices particulières ». Applique la règle proposée
par l'audit du 18 décembre (axe « Rédaction : tirets », 12/20). Remplace le point 4 de l'ADR
2026-12-18-typographie.md (signes en Noto Sans Symbols 2 et Noto Sans Math).

## Constat
- Le lecteur affichait 86 à 106 cadratins par texte de la Constitution (88 en anglais, 105 en istočni) :
  listes d'États, de villes-États, de municipalités et d'entités autonomes (« Bosanska Krajina (BA-01) —
  Bosniak people »), capitales, organes entre parenthèses, standards, devise, incises. Les traductions
  istočni de l'interface en portaient 70 (blasons, notes), le gabarit 4 dans des cases vides.
- Les listes non numérotées de la Constitution (art. 109, droit de consentement) avaient un
  demi-cadratin pour puce.
- Les signes ✓ ✕ ◂ ▸ ↺ des instruments de marge, dessinés en Noto au trait fin à côté d'un texte gras,
  se lisaient comme une autre police.

## Décision
1. **Aucun cadratin (—) dans un texte public**, dans les cinq textes de la Constitution comme dans
   l'interface. Correction de forme seulement, sans changement de fond ni de version (le texte reste la
   version 4.16) :
   - listes d'États, de villes-États, de municipalités et d'entités autonomes : virgule
     (« Bosanska Krajina (BA-01), Bosniak people ») ;
   - capitales : deux-points (« **Sarajevo**: political capital ») ; standards régionaux : deux-points ;
   - organes entre parenthèses : virgule (« Confederal Council, executive organ ») ;
   - devise : « Naš dom · Our home », comme sur le reste du portail ; titre du document : « · » ;
   - istočni : le tiret d'ellipse tombe (« v sredata srebãren lavrov venec », « a Lašva kãm
     Vrhbosna ») ; une apposition prend la virgule ; une incise passe entre parenthèses ; deux phrases
     de la Constitution retrouvent leur verbe (« tozi v Sarajevo se oboznačava kato KPSI-S », « a BK-95
     oboznačava… »).
   L'annexe de transition du texte français de travail (hors lecteur) garde ses cadratins.
2. **Demi-cadratin (–)** réservé aux intervalles de dates ou de nombres (« 1804–1813 »), aux scores et aux
   noms de routes. Puce des listes de la Constitution : « • ». Valeur en attente : « · », comme les
   données en attente des fiches d'États. Case sans objet : ligne omise (communes d'une ville-État) ou
   champ vide (narodnost non déclarée sur la carte citoyenne).
3. **Contrôle** : `scripts/build_portail.py` refuse un cadratin dans les données publiées, les données
   du lecteur et de la carte, et les chaînes du gabarit et du code de page (commentaires exceptés). Le
   déploiement échoue avant d'en publier un.
4. **Signes de l'interface en SVG** (`ico()` du gabarit, partagé par la carte, les marges et les
   votes) : ✓ ✕ – ↺ ▾ ◂ ▸ ◇ ⌘ ↵, au trait (2 sur une grille de 16), à la couleur du texte, 1 em.
   La coche des étapes de l'inscription est une image CSS. Les polices de signes sont retirées
   (`symboles.woff2`, `fleches.woff2`, `OFL-Noto.txt`) : le portail n'affiche plus que Arimo et
   Sofia Sans Extra Condensed.
5. **Module Constitution** : un intervalle d'articles s'écrit en toutes lettres (« Art. 1 to 7 bis »,
   « do » en zapadni, središñi et istočni, « à » en français), sans demi-cadratin. Sofia Sans Extra
   Condensed y reste aux titres (couverture, titres, articles) et aux chiffres ; la devise, la première
   phrase du préambule et les intitulés « Preamble » et « Titles » passent en Arimo, comme sur le reste du
   portail. Deux demi-cadratins employés comme tiret dans le texte istočni deviennent des virgules.
6. Les étiquettes d'état sous les alinéas du lecteur (« 5 / 7 ✓ ») sont un élément `.cx-bd` et non
   plus un `::after` lu dans `data-mk`, pour porter ces signes.

## Conséquences
- Toute chaîne nouvelle, traduction comprise, s'écrit sans cadratin ; le build le vérifie.
- Un signe nouveau s'ajoute à `ico()` ; aucun caractère de symbole hors d'Arimo.
- Les cinq textes de la Constitution ont été modifiés ensemble, puis `build_constitution.py` relancé.
