# ADR 2026-12-23 · Menu mobile : ouverture et fermeture animées

## Statut
Demandé par l'auteur le 2026-12-23 (« une petite animation du menu burger, rapide »). Complète l'ADR
2026-10-24-etats-en-tete-mobile.md.

## Décision
- Les trois traits deviennent la croix (220 ms) ; un seul SVG, plus deux icônes échangées.
- Le menu se déroule sous la barre de 56 px (240 ms), ses lignes suivent à 14 ms d'écart ; il se renroule en 190 ms.
  La barre ne bouge pas ; la page reste visible et immobile dessous.
- Un second appui pendant le mouvement repart de là où il en est. Lien suivi : le menu se renroule pendant que la
  page glisse. Mouvement réduit : immédiat, comme avant.
- `toggleMenu` : classe `closing` pendant la fermeture, `open` retirée à la fin.
