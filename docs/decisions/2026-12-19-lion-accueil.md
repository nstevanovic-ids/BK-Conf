# ADR 2026-12-19 · Le lion de l'en-tête ramène à l'accueil

## Statut
Accepté le 2026-12-19 par l'auteur (« Le lion en haut à gauche doit faire revenir à l'accueil. Fais une
petite animation du lion quand on clique dessus »). Amende l'ADR 2026-10-23-glissement-sections.md
(« rien d'autre ne s'anime à l'arrivée ») : l'animation suit un clic, pas une arrivée.

## Décision
- Le lion ailé de l'en-tête et le nom qui le suit forment un seul lien vers `#/home` (nom accessible :
  clé `nav_home` d'i18n.json). Le menu mobile se ferme comme pour tout lien de l'en-tête. Déjà sur
  l'accueil, le clic ramène en haut de la page.
- Au clic, le lion se dresse (0,7 s : agrandi et incliné, puis rebond) sur le soleil d'or à 36 rais du
  drapeau d'État (art. 7 bis), qui paraît, tourne d'un quart de rai et s'efface (0,8 s). Or canonique
  #DFCC68 ; l'en-tête reste immobile, l'animation joue pendant le glissement de page.
- Mouvement réduit : le lion ne bouge pas, le soleil apparaît et s'efface en 0,28 s.
