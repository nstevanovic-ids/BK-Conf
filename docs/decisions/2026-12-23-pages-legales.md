# ADR 2026-12-23 · Pages légales, contact et Journal raccourci sur l'accueil

## Statut
Accepté le 2026-12-23 (maquette validée par l'auteur).

## Constat
Comparé à admin.ch, le portail n'avait ni mentions légales, ni protection des données hors du formulaire, ni
contact, ni lien vers ses comptes ; les 28 actes du Journal occupaient la moitié de la page d'accueil.

## Décision
- Trois pages, `#/legal`, `#/privacy` et `#/contact`, rangées dans une colonne « This portal » du pied de page,
  sans entrée de navigation (`#/portal` dans `NAV_ORDER`). Aperçus et sitemap comme les autres sections.
- **Le nom de l'auteur n'est pas publié.** Un éditeur non professionnel peut n'indiquer que son hébergeur (loi
  2004-575, art. 1-1, II, rédaction de la loi 2024-449) ; l'hébergeur transmet les demandes de droit de réponse.
- **Responsable du traitement** : `controller` de `portail/data/registre.json`, publié sur `#/privacy`. Vide tant que
  le registre est fermé ; `build_portail.py` refuse une `api` sans `contact` ni `controller`.
- Contact unique : contact@balkanconfederation.com (`registre.json`).
- Textes sous CC BY 4.0 ; drapeaux, blasons et emblèmes : tous droits réservés, sauf éléments du domaine public ou
  sous licence libre.
- Crédits des photos animées dans les films d'États : `portail/data/credits.json`, tenu à jour avec
  `portail/videos/README.md`. Règle le point ouvert de l'ADR 2026-12-18-partage.md.
- Les textes de la notice du formulaire et de la page `#/privacy` sont communs (`PRIV`).
- Accueil : quatre derniers actes, première phrase de chacun (`firstSentence`, après traduction).
- Pied de page : liens X et Instagram (@balkangov) ; pas de bandeau du bas (retiré le 2026-12-19).

## Reste ouvert
- Auteur de la photo de Balčik (DJ-09) : seul « Flickr » est connu.
- Origine des photos de l'accueil et des pages (`portail/images/README.md` ne la donne pas) : non créditées.
- Licence GADM : usage commercial restreint, à vérifier.
