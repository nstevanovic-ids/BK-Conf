# ADR 2026-12-19 — Le module Constitution suit le gabarit commun du portail

## Statut
Accepté le 2026-12-19 par l'auteur (« La page est toujours très différente des autres » ; choix « Tout le
module »). Amende l'ADR 2026-11-23-lecteur-constitution.md (mise en page reprise de Codex) et l'ADR
2026-11-23-mouvement-lecteur.md (élément partagé, table des titres animée).

## Constat
Après l'ADR 2026-12-19-tirets-et-signes.md, le lecteur gardait la mise en page de son prototype : pas de fil
d'Ariane, surtitre gris, titre de couverture géant en capitales, chiffres romains géants et règle de traits
dans la table des titres, numéros d'articles géants dans une gouttière, aucun panneau. Les autres pages
suivent un même gabarit : fil d'Ariane, surtitre or, titre de taille normale, chapeau, sections à intitulé,
contenus en panneaux ou en listes encadrées.

## Décision
1. **Barre du lecteur** : elle porte le fil d'Ariane du portail (Home › Constitution › Title IV · … · Art. 110),
   à la largeur de la page (1240 px) ; à droite, le choix du texte en boutons du portail (le texte choisi en
   indigo). Le compteur « 134 / 202 » disparaît ; la règle de lecture reste, alignée sur la page.
2. **Accueil** (`#/constitution`) : en-tête commun (`pagehead` : surtitre or « Fundamental law », titre à
   32 px, chapeau, devise, boutons `.btn` du portail) ; préambule sous un intitulé de section, dans un
   panneau ; titres dans une liste encadrée comme le Journal officiel (Title IV · nom · « Art. 100 to 127 » ·
   « 38 articles »). Plus de chiffres romains géants ni de règle de traits.
3. **Page de titre** : surtitre or « Title IV », titre à 32 px, sommaire des articles dans un panneau ;
   chapitres et sections avec le surtitre or et un intitulé de section.
4. **Articles** : plus de gouttière ni de numéro géant ; « Article 110 » en surtitre et l'intitulé à 24 px.
   Les numéros d'alinéas passent dans la colonne du texte (retrait suspendu). Colonne de texte de 42 rem,
   marge de 20 rem ; les instruments de marge dans un panneau, leurs chiffres à 32 px.
5. **Mouvement** : l'élément partagé d'un renvoi suivi vers un autre titre est le surtitre de l'article ; la
   table des titres ne s'anime plus au défilement.

Les fonctions de lecture ne changent pas : sept textes, écriture, renvois et aperçus, fil des renvois,
instruments, recherche, j / k, adresses.

## Conséquences
- Le lecteur réutilise les classes du portail (`pagehead`, `eyebrow`, `lead`, `h2row`, `panel`, `jlist`,
  `btn`) ; une évolution de ces classes s'y applique.
- Sofia Sans Extra Condensed n'y sert plus qu'aux titres et aux chiffres des instruments.
