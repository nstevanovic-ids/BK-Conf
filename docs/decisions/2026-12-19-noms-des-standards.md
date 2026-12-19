# ADR 2026-12-19 · Les standards se nomment dans leur propre langue

## Statut
Accepté le 2026-12-19 par l'auteur (« Bah oui, logique, et dans le choix de langue du site aussi »).
Amende la règle du glossaire des trois standards (« noms officiels invariables : *zapadni standard*,
*središñi standard*, *istočni standard* ») et l'aligne sur l'ADR 2026-11-06-noms-officiels-traduits.md
(organes).

## Constat
*Istočni* et *zapadni* sont des formes serbes, croates et bosniaques. « Oriental » se dit *източен*
(iztočen) en bulgare et *источен* (istočen) en macédonien, où *източни* / *источни* est un pluriel ;
« occidental » se dit *zahodni* en slovène, base du zapadni. Les textes zapadni et istočni employaient
déjà leurs formes dans la phrase (art. 4 : *zahodnem, osredñem in vzhodnem* ; *zapaden, centralen i
iztočen*), mais gardaient ailleurs les noms invariables, et le choix de langue du portail affichait
ZAP et IST partout.

## Décision
- Comme pour les organes, le središñi garde les noms de référence, cités aussi en anglais et en
  français : *zapadni standard*, *središñi standard*, *istočni standard*.
- Le zapadni les nomme *zahodni standard*, *osredñi standard*, *vzhodni standard* ; l'istočni
  *zapaden standart*, *centralen standart*, *iztočen standart*, avec l'article défini dans une phrase
  (*iztočnijat standart*). L'article 128 de chaque texte donne le nom de référence entre parenthèses.
- Choix de langue du portail : chaque standard sous son propre nom. En-tête : EN · ZAH · SRE · ИЗТ
  (l'istočni s'écrit d'abord en cyrillique), avec le nom complet en infobulle (*zahodni standard*,
  *središñi standard*, *източен стандарт*) ; lecteur de la Constitution : EN · ZAH · SRE · СРЕ · ИЗТ ·
  IZT · FR.
- Appliqué : Constitution (`v4.zap.md`, `v4.ist.md` : en-tête du texte, art. 75, 128, 130, 135),
  traductions des pages (`textes.json`), `i18n.json` (`langs`), en-tête du portail, lecteur,
  glossaire et règles de l'interface.

## Hors champ
Les codes internes (`zap`, `sre`, `ist`), qui nomment fichiers, adresses (`/ist-lat`) et
préférences enregistrées, ne changent pas. Les noms d'États (*Zapadna Mizija*, *Istočni Srěm*…) ne sont
pas concernés.
