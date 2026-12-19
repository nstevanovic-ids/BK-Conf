# ADR 2026-12-19 · Carte : moteur mis en place par étapes, libellés mesurés d'un coup

## Statut
Accepté le 2026-12-19 (« Oui fais tout »), suite de l'audit du portail (P3 performance de la carte).

## Constat
Profil de `#/map` (processeur ralenti 4 fois) : en plus de l'évaluation de MapLibre, deux fonctions du
portail forçaient une mise en page par libellé (créer, ajouter, lire `offsetWidth`, retirer) :
`placeLabels` (silhouette SVG, 289 ms) et `size` (libellés MapLibre, 185 ms) ; `fmtN` recréait un
formateur de nombres à chaque appel (56 à 94 ms).

## Décision
- `CAGL.create` cède la main entre ses étapes (module chargé, géométries décodées, carte créée, sources
  ajoutées) : `scheduler.yield()` ou `setTimeout(0)` ; la page reste réactive entre deux, et une page
  quittée en cours de route libère la carte.
- Libellés : toutes les variantes sont posées, mesurées en une seule mise en page, puis placées
  (`placeLabels` de la silhouette, `measure` avant chaque disposition MapLibre). Gain aussi à chaque
  déplacement de la carte.
- `fmtN` garde un `Intl.NumberFormat` par langue (même résultat que `toLocaleString`).

## Non retenu
Charger MapLibre seulement au premier geste (et non plus au repos) retirerait l'essentiel du blocage
restant au chargement (évaluation et démarrage de MapLibre, 0,6 à 0,8 s sur mobile simulé), mais le
reporterait sur le premier geste du visiteur. Décision à prendre par l'auteur.

## Effet mesuré
Lighthouse mobile, `#/map` : blocage total 2 060 ms → 1 650 à 1 950 ms selon les passages ; les deux
fonctions de mesure ne figurent plus dans le profil.
