# ADR 2026-12-22 · Inscription en trois étapes, carte dessinée pendant la saisie

## Statut
Accepté le 2026-12-22. Amende la forme du parcours de l'ADR 2026-10-15-parcours-citoyennete.md ; les
règles (art. 37 à 40, art. 102, rattachement par la commune) ne changent pas.

## Constat
- Cinq étapes, avec les règles juridiques en tête de chacune ; la carte n'apparaissait qu'à la fin.
- Saisie perdue au rechargement ; « Edit » obligeait à repasser par toutes les étapes suivantes.
- Skopje absente de l'index (le recensement ne connaît que ses communes) ; Belgrade et Sofia introuvables.
- Erreurs non reliées à leur champ ; barre d'étapes en partie sous l'en-tête sur téléphone.

## Décision
- Trois étapes : Identité ; État et registre ; Carte et déclaration. Le standard du document, prérempli
  selon le registre ou l'État, passe à la troisième.
- Le recto de la carte se remplit pendant la saisie (`regLive`), à côté du formulaire ou au-dessus sur
  téléphone ; le numéro reste `BK-XX-NNNNNN` jusqu'à la délivrance.
- Une ou deux phrases par section ; le détail dans « Learn more ». La conséquence du choix d'un registre (trois ans,
  quinze ans) reste toujours visible.
- Brouillon dans `sessionStorage` : l'onglet seul, jamais la déclaration ni les consentements.
- « Edit » mène au champ et ramène au récapitulatif, en contrôlant les étapes traversées.
- Le focus va au premier champ en erreur, au titre à chaque étape ; `aria-invalid`, `aria-describedby`,
  groupes de choix nommés.
- Index : Skopje (VS-45) ajoutée par `build_stats.py` (`CITIES`) ; Saraj, commune de la ville rattachée
  à VZ-46, garde son entrée. Noms étrangers cherchables (`OP_EXO`), jamais affichés ; « Grad X » masqué
  dans les résultats quand « X » y figure pour le même État.

## Reste ouvert
- Priština, chef-lieu de KM-16, n'est pas une commune de l'État dans l'index (Leposavić, Štrpce, Zubin
  Potok, Zvečan) : question de canon, non tranchée ici.
- Ouverture du registre confédéral (registre/README.md) : le parcours reste en mode prototype.
