# ADR 2026-12-21 · Polices découpées par alphabet, photos en WebP à leur largeur réelle

## Statut
Accepté le 2026-12-21 (« Vas-y ») : suite de l'audit du 21 décembre, axe performance. Amende le
découpage des fichiers de l'ADR 2026-10-23-typographie.md (mêmes polices, même couverture) et
l'ADR 2026-12-19-images-legeres.md (une deuxième version WebP par photo).

## Constat
- Sortir le script principal du HTML ne raccourcit pas l'affichage de l'image d'ouverture : le
  premier rendu gagne 0,4 s (simulation Lighthouse), mais le LCP ne bouge pas. Sous débit mobile
  lent, l'image (80 Ko) arrive au bout de 2 s parce qu'elle partage la connexion avec les polices
  (195 Ko), le HTML et les données.
- Arimo (124 Ko) et Sofia Sans Extra Condensed (70 Ko) tenaient chacune en un seul fichier : latin,
  API, grec et cyrillique, téléchargés sur chaque page quelle que soit la langue.
- `srcset` annonçait toutes les grandes photos à 1920 px, quelle que soit leur largeur réelle (500 à
  2000 px), et la grande version était le JPEG d'origine : sur un écran de 1366 px, l'accueil chargeait
  les JPEG (191 Ko pour l'image d'ouverture).

## Décision
- Un fichier par alphabet, `scripts/decoupe_polices.py` : `<police>-latin.woff2` (latin et latin
  étendu, ponctuation, flèches, symboles), `-api.woff2` (API et diacritiques combinants),
  `-cyrillique.woff2`, `-grec.woff2`, découpés depuis les fontes complètes gardées dans
  `images-sources/polices/`. Le gabarit les déclare avec le même `unicode-range` : le navigateur ne
  télécharge un fichier que si la page affiche un de ses caractères. Le script vérifie que chaque
  caractère de la fonte tombe dans un seul fichier ; `build_portail.py` vérifie que le gabarit déclare
  chaque fichier avec la plage de son alphabet.
- Préchargement : les fichiers latins dès le `<head>` ; les fichiers cyrilliques aussi quand
  l'interface s'ouvre en cyrillique (istočni par défaut, središñi au choix).
- La carte citoyenne exportée embarque les faces d'Arimo avec leur `unicode-range`.
- Chaque photo a deux versions WebP, `images/960/` et `images/1920/` (largeur d'origine, 1920 px au
  plus, qualité 76), `scripts/encode_images.py`. `build_portail.py` écrit leur largeur réelle dans la
  table `IMG_W` du gabarit ; `srcset` propose la petite (960w) et la grande à sa largeur ; une photo de
  960 px au plus n'en propose qu'une. Le JPEG reste la source de vérité et le `src` de repli. Le build
  refuse une photo sans ses deux versions, et une image d'ouverture annoncée à une autre largeur que la
  sienne dans le `<head>` et le premier rendu.

## Effet mesuré
Build lié servi avec compression, comparé au build de `main` (Lighthouse 12.8) :
- Polices d'une page en anglais : 195 Ko → 95 Ko (arimo-latin 56, sofia-latin 39). Le bouton « ИЗТ »
  du choix de langue et les entrées cyrilliques du Journal ajoutent arimo-cyrillique (31 Ko) sur la
  plupart des pages. Page en cyrillique : 195 Ko → 147 Ko. L'API (28 Ko) ne part qu'avec les pages
  qui l'affichent (alphabet, titre V de la Constitution).
- Mobile : Constitution 93 → 97, LCP 3,2 s → 2,6 s, 361 → 265 Ko ; votes 89 → 94, LCP 3,6 s → 3,0 s,
  416 → 319 Ko ; fiche DR-10 86 → 88, LCP 3,8 s → 3,2 s.
- Accueil mobile : score inchangé à la simulation (81 à 82, LCP 4,8 à 5,0 s) ; sous débit mobile réel
  (Chrome bridé, 1,6 Mbit/s, processeur ×4), l'image d'ouverture s'affiche à 1,9 s au lieu de 2,2 s.
- Accueil sur ordinateur : 1 602 Ko → 1 166 Ko, image d'ouverture 191 Ko (JPEG) → 130 Ko (WebP).
- Aucun changement d'affichage : Arimo et Sofia dessinent toujours 100 % des glyphes (33 routes) ;
  DOM identique entre le site et le fichier unique.

## Conséquences
- Dépôt : +13 Mo de WebP (`images/1920/`), les JPEG restent.
- Une fonte remplacée ou mise à jour : la déposer dans `images-sources/polices/`, relancer
  `python scripts/decoupe_polices.py` ; `gen_og.py` et `gen_wallet_images.py` lisent les fontes complètes ; une plage ajoutée à `RANGES` se reporte dans le gabarit.
- Une photo ajoutée : `python scripts/encode_images.py`. Une nouvelle image d'ouverture : corriger sa
  largeur dans le `<head>` et le premier rendu (le build signale l'écart).
