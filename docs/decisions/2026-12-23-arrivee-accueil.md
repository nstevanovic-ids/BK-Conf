# ADR 2026-12-23 · Arrivée de l'accueil : entrer par le nom

## Statut
Accepté le 2026-12-23 par l'auteur, sur maquette (trois directions ; « je préfère le B »). Remplace l'ouverture
de l'accueil (photo assombrie, titre à gauche, devise sur filet d'or, deux boutons), jugée « trop bateau ».
Amende les ADR 2026-10-23-glissement-sections.md (une animation d'arrivée, sur l'accueil seulement),
2026-12-19-lion-accueil.md (clic sur le lion en haut de l'accueil) et 2026-12-19-images-legeres.md
(l'image d'ouverture est couverte tant que la porte est fermée).

## Décision
- **La porte** : sous l'en-tête, un aplat de la couleur de l'en-tête couvre l'écran ; la devise y est découpée
  et laisse voir le paysage. « Enter » (ou un clic sur les lettres) fait passer à travers le premier fût de la
  première lettre, en 1,7 s, jusqu'à la photo entière : « 52 states. One home. », deux actions.
- **Deux écritures à égalité** : « Naš dom » et « Наш дом » ensemble, même taille, dans toutes les langues de
  l'interface ; l'ordre alterne à chaque arrivée (`localStorage`, `bk-ecriture`). N'afficher que le latin est
  discriminant. Même règle pour la devise en pied d'accueil.
- **« д » à la bulgare** (forme par défaut de Sofia) dans la devise de l'accueil, dans toutes les langues : c'est
  la forme manuscrite, lue aussi en serbe. Ailleurs, le središñi garde les formes `ss01`.
- **Nombres en chiffres** sur l'accueil (52, 7) ; « One home » reste en lettres.
- **Une fois par visite** : entré, le visiteur retrouve la photo jusqu'à la fermeture de l'onglet
  (`sessionStorage`, `bk-entree`). Le défilement n'est jamais bloqué. Le lion, déjà en haut de l'accueil,
  referme la porte ; plus bas, il ramène en haut comme avant.
- **Mouvement réduit** : ni entrée des lettres ni traversée, la photo paraît aussitôt.

## Technique
- `portail/js/arrivee.js` (`ARR`), chargé avec la route `home` et préchargé dès le `<head>` ; styles dans le
  gabarit, puisque le premier rendu en dépend. Canvas 2D posé sur la photo, redessiné seulement pendant un
  mouvement ou un changement de taille. Lettres en tracés, écrits par `scripts/gen_devise.py`.
- Image d'ouverture : phare de Varna (`home-hero.jpg`, tirée du film CM-07) ; l'ancienne devient
  `home-hero-23.jpg` et reste dans la rotation, visible aussi à travers les lettres.

## Écarté
Les communes en lumières vues de nuit (A) ; six paysages d'une mer à l'autre (C).
