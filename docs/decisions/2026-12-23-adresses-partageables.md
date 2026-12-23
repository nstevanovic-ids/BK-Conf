# ADR 2026-12-23 · Une adresse et un aperçu par page partagée

## Statut
Accepté le 2026-12-23 par l'auteur (« il faut que l'aperçu soit adapté à la page partagée »). Complète l'ADR
2026-12-18-partage.md.

## Contexte
Les pages d'aperçu existaient (`/state/DA-08/`), mais la barre du navigateur montrait `/#/state/DA-08`. Les
réseaux ignorent ce qui suit le `#`, et l'adresse canonique était toujours l'accueil : tout lien copié depuis
le site donnait l'aperçu de l'accueil.

## Décision
- La barre montre l'adresse sans # (`/state/DA-08/`), par `ADDR` (gabarit) : `pushState` et `popstate`. Le code
  et les liens gardent leurs routes `#/…` ; jamais de `location.hash` ni de `history.replaceState` direct après le
  premier rendu, mais `ADDR.hash()`, `go`, `replace`, `url`, `href`.
- Une route plus fine que sa page d'aperçu la garde comme chemin et porte le reste après le # :
  `/votes/consent/#/votes/consent/map`. Aucune adresse affichée ne répond 404.
- Pages personnelles (`citizen`, `confirm`, `card`, `access`, `verify`, `minor`, `dashboard`) : à la racine,
  derrière le # ; un jeton n'est jamais envoyé à l'hébergeur.
- Lien copié ou ouvert ailleurs (appui long, clic droit, nouvel onglet) : adresse sans #, posée au geste.
  L'adresse canonique suit la page (menu « Partager » des navigateurs mobiles).
- `<base>` posé à la première adresse sans # : les fichiers gardent leurs chemins relatifs.
- Pages d'aperçu : sections, neuf types de décision, préambule, onze titres, 202 articles, 54 fiches et 54 vues de
  carte. Le build refuse si les listes d'`ADDR` et de `SHARE_SECTIONS` / `SHARE_VOTES` divergent.
- Images par `gen_og.py` : une par section, titre et article (le texte fait l'image). `gen_og.py constitution`
  après une révision du texte anglais, `gen_og.py sections` après un changement de section.
- Fichier unique (`/export/`, `file://`) : adresses en # comme avant (`BK_INLINE`).

## Limites
Aperçus en anglais seulement : la langue du visiteur n'est pas dans l'adresse. Les anciens liens en `#/…` ouvrent
toujours la bonne page ; collés dans une messagerie, ils gardent l'aperçu de l'accueil.
