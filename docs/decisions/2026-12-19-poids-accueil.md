# ADR 2026-12-19 · Accueil allégé, blasons sans requête inutile

## Statut
Accepté le 2026-12-19 (« Ok continuons sur l'amélioration du site ») : priorités P1 de l'audit du
18 décembre (performance et robustesse).

## Constat
L'accueil pesait 13,7 Mo au premier chargement (Lighthouse mobile : 67/100, LCP 45,8 s) : les 21
variantes tournantes de l'image d'ouverture et les 21 photos de la galerie des peuples partaient
d'emblée, `loading="lazy"` ne retenant pas une image placée dans le premier écran, et l'image
d'ouverture elle-même portait `loading="lazy"`. Chaque fiche d'État demandait `images/coa-<CODE>.webp`
alors que dix blasons seulement existent : 42 erreurs 404.

## Décision
- L'image d'ouverture de l'accueil part en priorité (`fetchpriority="high"`, préchargée dès le
  `<head>` sur l'accueil) ; les autres images restent paresseuses.
- Les variantes tournantes (images d'en-tête de section, galerie des peuples) n'ont plus de `src` :
  `armRot` demande la deuxième quand l'image de base est arrivée et que le cadre approche de l'écran,
  puis chaque suivante quand la précédente entre en scène (un cycle de 7 s pour la charger). En
  mouvement réduit, les variantes restent cachées et ne sont jamais demandées.
- `scripts/build_portail.py` écrit dans le gabarit la liste des blasons publiés (`COA_HAS`, d'après
  `images/coa-*.webp`) ; la fiche n'affiche la carte « Coat of arms », et ne demande l'image, que pour
  ces États. Gabarit servi tel quel : `COA_HAS=null`, comportement d'avant.

## Effet mesuré
Lighthouse 12.8, profil mobile, build lié servi avec compression : accueil 13 674 Ko → 1 696 Ko,
63 → 16 requêtes, performance 67 → 77, LCP 45,8 s → 5,9 s (le reste est le temps de rendu de
l'application) ; aucune erreur 404 sur les fiches.
