# ADR 2026-12-19 — Le nom de l'en-tête suit la langue de l'interface

## Statut
Accepté le 2026-12-19 par l'auteur (« Il faut que ça soit aligné sur la langue »). Amende la règle 5 du
glossaire des trois standards (« la marque *Balkanska Konfederacija* ne se traduit pas ») et l'ADR
2026-12-18-partage.md (« L'en-tête du portail garde Balkanska Konfederacija »). La minuscule au second mot
est remplacée le même jour par la majuscule (ADR 2026-12-19-konfederacija-majuscule.md).

## Constat
L'en-tête et le pied de page affichaient « Balkanska Konfederacija » dans les quatre langues, avec une
majuscule à « Konfederacija » que l'orthographe du slovène, du serbe, du croate, du bosniaque, du bulgare et
du macédonien ne met pas (« Балканска конфедерация »). Les titres d'onglet suivaient déjà la langue.

## Décision
- Clé `brand` d'`i18n.json` (en-tête et pied de page) : « Balkan Confederation » en anglais,
  « Balkanska Konfederacija » en zapadni, en središñi et en istočni, cyrillique « Балканска Конфедерация »
  en istočni et en središñi cyrillique. Forme sans article en istočni : c'est un nom isolé, comme
  « Република България » sur un en-tête ; dans une phrase, l'article reste (« Balkanskata Konfederacija »).
- Clé `brand_sub` : la devise « Naš dom » dans les quatre langues (la traduction « Balkan Confederation »
  qui l'occupait en anglais est devenue le nom lui-même).
- Clé `brand_title` (titres d'onglet) : même forme que `brand`.
- La devise *Naš dom* ne se traduit toujours pas.

## Hors champ
Le titre des fichiers de la Constitution (`# … · Balkanska Konfederacija`, non affiché par le lecteur) et
la description d'image du pass Google Wallet gardent leur forme.
