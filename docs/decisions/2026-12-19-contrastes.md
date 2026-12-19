# ADR 2026-12-19 · Contrastes du texte

## Statut
Accepté le 2026-12-19 : priorité P1 de l'audit du 18 décembre (accessibilité).

## Décision
- Gris secondaire `--ink-3` : #676c7c en thème clair (au moins 4,5:1 sur `--bg`, `--surface` et
  `--surface-2`), #959cb0 en thème sombre (5:1 au moins) ; même gris sombre pour la carte
  (`--ca-ink3`). Ancien gris : #878d9b, 3,2:1.
- Or du texte : nouvelle variable `--gold-ink`, #8a6610 en thème clair (5,1:1), l'or habituel en thème
  sombre ; tout texte en or sur fond clair (surtitres, sous-titres, liens « See all », catégories du
  Journal, liens d'articles) la prend. `--gold` (#b88a14) reste aux filets, bordures et aplats ; l'or pâle
  reste au texte sur fond toujours sombre (en-tête, pied, bandeaux).
- Titres du pied de page en `h2` (même aspect) : l'ordre des titres ne saute plus de `h1` à `h5`.

## Effet mesuré
Lighthouse accessibilité : 100 sur l'accueil, deux fiches d'État et un titre de la Constitution
(93 à 96 avant), aucun texte sous 4,5:1.
