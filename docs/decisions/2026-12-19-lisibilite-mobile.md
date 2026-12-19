# ADR 2026-12-19 · Texte et zones à toucher sur mobile

## Statut
Accepté le 2026-12-19 (« Oui fais tout »), suite de l'audit du portail (P3 accessibilité).

## Constat
Relevé sur 17 pages à 390 px de large : textes sous 12 px (numéros d'alinéa du lecteur, 10,5 px, 141
fois sur un article ; devise de l'en-tête mobile, 8,8 px) et liens de moins de 24 px de haut (fils
d'Ariane, « See all », liens d'articles d'Institutions et de Security, 14 à 21 px).

## Décision
- Plancher de 12 px (`--fs-1`) pour tout texte d'interface : numéros d'alinéa du lecteur, devise de
  l'en-tête mobile.
- Zone à toucher de 24 px au moins (WCAG 2.5.8) pour les liens courts hors du texte courant : fils
  d'Ariane, « See all », flèches des cartes, liens d'articles ; marge intérieure de 5 px compensée par
  une marge négative, rien ne bouge.
- Page des votes : le disque d'un petit État garde la surface de sa population ; une zone de prise
  invisible de 24 px l'entoure.
- Liens pris dans une phrase et cases à cocher portées par leur étiquette : exceptions de la règle.

## Effet mesuré
Plus aucun texte sous 12 px ; restent sous 24 px les disques des petits États (zone de prise élargie,
non comptée par la mesure), les cases à cocher (leur étiquette est la cible) et un lien dans une phrase.
L'écart signalé par l'audit sur le lecteur mobile (lien « Votes and majorities » sous la barre, art. 110)
ne se reproduit plus depuis le gabarit commun (ADR 2026-12-19-constitution-gabarit-commun.md).
