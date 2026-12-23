# ADR 2026-12-23 · Page des votations, calendrier calculé, logos des réseaux

## Statut
Maquette validée par l'auteur le 2026-12-23, avec deux demandes : des dates dynamiques, des logos vectoriels sans cadre.

## Constat
L'accueil annonce la démocratie directe, mais aucune page ne disait sur quoi ni quand voter (comparaison avec admin.ch).

## Décision
- Page `#/popular-votes`, « Popular votes » (`js/votations.js`, `css/votations.css`) : prochain vote, quatre prochains
  dimanches, trois voies vers le vote (art. 121 à 123 bis), double majorité à manipuler, en cours, qui vote. Elle ne
  remplace pas `#/votes` (« Votes and majorities »), vers laquelle elle renvoie.
- Aucun scrutin inventé : le premier objet est l'acceptation de la Constitution (art. 151), date à fixer.
- **Dates calculées**, jamais écrites : 2e dimanche de mars, 2e de juin, dernier de septembre, dernier de novembre
  (`rule` de `data/votations.json`). Le portail montre les quatre prochains, avec le nombre de jours ; un dimanche passé
  sort le lendemain, page ouverte comprise (`vtTick`). `overrides` porte les dates que le Konfederalno Veće arrête pour
  une année (art. 124 bis). Le build refuse une date qui n'est pas un dimanche.
- Un objet daté devient le « prochain vote » ; le lendemain, il passe aux votes passés, avec son `result`.
- Menu : « Votes » entre ; « Security » sort et se range sous Institutions (route `#/security` inchangée). Huit entrées.
- Accueil : bloc « Next vote » sous l'image d'ouverture.
- Mention : les votes sont consultatifs jusqu'à l'entrée en vigueur (docs/plateforme/decidim.md).
- Logos X et Instagram : tracés de Simple Icons (CC0), jamais redessinés, sans cadre ; pied de page et Contact.

## Reste ouvert
- Seuils de signatures du lancement, proportionnels aux inscrits (decidim.md, § 5) : à ajouter à l'ouverture du registre.
- Année d'élection du Kongres (1er dimanche d'octobre, art. 104) : le dimanche de septembre tombe une à deux semaines avant ;
  à déplacer par `overrides` au besoin.
