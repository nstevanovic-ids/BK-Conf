# ADR 2026-12-19 · Konfederacija prend toujours la majuscule

## Statut
Accepté le 2026-12-19 par l'auteur (« majuscule pour les K de Konfederacija, toujours »). Amende l'ADR
2026-12-19-marque-selon-langue.md, qui mettait une minuscule au second mot du nom dans les trois standards.

## Constat
Le mot *Konfederacija* prenait déjà la majuscule seul (« Konfederacija », « Konfederacijata », 155 emplois
dans l'interface), mais une minuscule dans le nom complet (« Balkanska konfederacija », « Ustav Balkanske
konfederacije »), selon l'orthographe des langues sud-slaves. La Constitution elle-même donnait le nom
officiel avec la majuscule (art. 1 : « (Balkanska Konfederacija) »).

## Décision
- *Konfederacija* prend toujours la majuscule : dans le nom complet comme seule, à toutes les formes
  fléchies (*Balkanske Konfederacije*, *Balkanskoj Konfederaciji*, *Balkansko Konfederacijo*), avec l'article
  istočni (*Balkanskata Konfederacija*), dans l'apposition (« Balkanske Konfederacije, Konfederacije 52
  država »), et dans les deux écritures (*Балканска Конфедерация*, *Конфедерацията*), même là où
  l'orthographe de la langue mettrait une minuscule.
- *Balkanska* garde sa majuscule de premier mot ; l'adjectif *konfederalni* n'est pas concerné.
- Appliqué partout : en-tête, pied de page et titres d'onglet (`i18n.json`), traductions des pages
  (`textes.json`), textes zapadni, središñi et istočni de la Constitution (`v4.zap.md`, `v4.sre.md`,
  `v4.ist.md`, données du lecteur régénérées), glossaire, table de l'interface et exemples du cyrillique
  confédéral.

## Hors champ
Les identifiants de comptes (`balkanska.konfederacija`) et le nom de fichier de l'export
(`balkanska_konfederacija.html`), en minuscules par nature.
