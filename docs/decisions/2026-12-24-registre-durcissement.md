# ADR 2026-12-24 — Registre : durcissement avant l'ouverture

## Statut
Proposé le 2026-12-24, après l'audit de sécurité demandé par l'auteur ; accepté à la fusion de la PR.
Le registre n'est pas encore ouvert : aucune donnée réelle n'est concernée.

## Constats
1. `/v1/stats` donnait en direct les totaux par registre national. Avec peu d'inscrits, un total qui
   augmente d'une unité révèle le registre de la personne qui vient de s'inscrire (RGPD art. 9).
2. Le champ du prénom acceptait une adresse web, reprise dans un e-mail envoyé à n'importe quelle
   adresse depuis le domaine officiel : un tiers pouvait s'en servir pour l'hameçonnage.
3. Un lien d'accès valait 400 jours, et un nouveau lien n'annulait pas les anciens.
4. Le workflow confiait les secrets à des actions désignées par une étiquette mobile (`@v3`) ;
   `wrangler` dépendait de paquets signalés par `npm audit` (cinq alertes).

## Décision
1. **Statistiques** : un relevé par nuit (`stats_snapshot`, migration 0003), jamais en direct. La
   répartition par registre paraît à partir de cent citoyens majeurs, à la dizaine inférieure (« < 10 »
   au-dessous), renouvelée après trente jours et vingt inscriptions au moins.
2. **E-mails** : aucun texte saisi vers une adresse non confirmée (confirmation, passation à 18 ans) ;
   un nom contenant un point suivi d'un mot est refusé (« J. R. », « J.R. » et « J.-P. » restent admis).
3. **Liens d'accès** : 90 jours ; ouvrir un nouveau lien annule les précédents. L'annulation a lieu à
   l'ouverture, non à la demande : sinon un tiers qui connaît l'adresse déconnecterait le titulaire.
4. **Déploiement** : actions figées sur l'empreinte d'une version, permissions réduites à la lecture,
   dépendances mises à jour (aucune alerte).

## Limites connues
- Les totaux par État restent exacts, et les numéros de carte se suivent par État : la vérification
  publique permet d'estimer le nombre d'inscrits d'un État. Cela ne révèle aucun registre national.
- `/v1/access` répond un peu plus lentement pour une adresse inscrite (envoi de l'e-mail).
- Les quotas par IP comptent une adresse IPv6 entière, non son préfixe.
- L'identité reste déclarative : une adresse, une carte. À traiter avant toute votation qui engage.
