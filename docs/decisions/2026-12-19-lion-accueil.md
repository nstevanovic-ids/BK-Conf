# ADR 2026-12-19 · Le lion de l'en-tête ramène à l'accueil

## Statut
Accepté le 2026-12-19 par l'auteur (« Le lion en haut à gauche doit faire revenir à l'accueil. Fais une
petite animation du lion quand on clique dessus »). Amende l'ADR 2026-10-23-glissement-sections.md
(« rien d'autre ne s'anime à l'arrivée ») : l'animation suit un clic, pas une arrivée.

## Décision
- Le lion ailé de l'en-tête et le nom qui le suit forment un seul lien vers `#/home` (nom accessible :
  clé `nav_home` d'i18n.json). Le menu mobile se ferme comme pour tout lien de l'en-tête. Déjà sur
  l'accueil, le clic ramène en haut de la page.
- Au clic, une lumière d'or (#DFCC68) s'allume derrière le lion et s'éteint, en 0,9 s ; le lion ne bouge
  pas : c'est un symbole de l'État, sans mouvement ni effet. L'en-tête reste immobile, la lumière joue
  pendant le glissement de page. Un fondu sans mouvement, identique en mouvement réduit.
- Écarté le même jour par l'auteur : un lion qui se dresse et rebondit sur un soleil à rais tournant
  (« pas d'animation grotesque, on parle d'un symbole d'État »).
