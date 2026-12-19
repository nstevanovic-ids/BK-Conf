# ADR 2026-12-19 · Photos légères, drapeau seul sur la fiche, image d'ouverture sans attente

## Statut
Accepté le 2026-12-19 (« Oui fais tout »), suite de l'audit du portail (P2 performance).

## Décision
- **Photos** : chaque JPEG de `portail/images/` et de `images/peoples/` a sa version légère
  `images/960/<nom>.webp` (960 px, WebP qualité 78), écrite par `scripts/encode_images.py` et versionnée
  (le build Pages n'a pas Pillow). Le portail propose les deux dans `srcset` (« 960w » et « 1920w »,
  `sizes` 100vw pour les images pleine largeur, moitié de l'écran au-delà de 960 px sinon) : un
  téléphone prend le WebP, un grand écran garde le JPEG d'origine. `build_portail.py` refuse une photo
  sans version légère. Les images de partage (`images/og/`) restent en JPEG.
- **Drapeau de la fiche** : `build_portail.py` écrit `data/flags/<CODE>.json` (le drapeau d'un État) ;
  la fiche ne charge que le sien. La grille des États, la page des symboles, la recherche et la carte
  citoyenne gardent `state_flags.json` ; le fichier unique a tous les drapeaux, rien à charger.
- **Image d'ouverture** : un court script placé juste après `#app` peint l'image de l'accueil dès le HTML ;
  au premier rendu, l'application garde ce nœud déjà peint (aucune nouvelle peinture, aucun clignement).
  Préchargement avec `imagesrcset` sur l'accueil.

## Effet mesuré
Lighthouse 12.8 mobile, build lié : accueil 1 696 Ko → 1 012 Ko (13 674 Ko avant le lot précédent) ;
fiche DR-10 2 518 Ko → 1 988 Ko, performance 70 → 85, LCP 6,5 s → 3,8 s ; fiche LK-20 1 022 Ko → 494 Ko,
performance 71 → 84. Le LCP simulé de l'accueil reste à 5,3 s : Lighthouse compte l'exécution du script
principal, en ligne dans la page, avant la peinture ; le sortir en script différé serait l'étape suivante.
