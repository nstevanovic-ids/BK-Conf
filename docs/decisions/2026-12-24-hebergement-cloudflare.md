# ADR 2026-12-24 — Hébergement du portail sur Cloudflare

## Statut
Proposé le 2026-12-24, après l'audit de sécurité ; accepté à la fusion de la PR. La bascule du domaine
est une étape distincte, sur accord explicite de l'auteur. Elle amendera l'ADR 2026-12-18-domaine.md.

## Contexte
- Le site obtient D (30/100) à Mozilla Observatory : GitHub Pages ne permet aucun en-tête HTTP.
- Le DNS de `www` et la vérification du domaine portent le nom du compte GitHub de l'auteur, qui ne
  doit pas être publié.
- Placer le proxy de Cloudflare devant GitHub Pages a été écarté : GitHub ne peut souvent plus
  renouveler son certificat, et le site tomberait au bout de trois mois environ.

## Décision
1. **Cloudflare Workers, fichiers statiques** (`hebergement/`) : le même `_site/`, sans changement
   d'adresse ni de contenu. Offre gratuite.
2. **En-têtes** écrits par le build (`_site/_headers`, `--hote cloudflare`) : CSP, HSTS, nosniff,
   anti-iframe, Referrer-Policy, COOP, Permissions-Policy. L'API du registre s'ajoute à la CSP quand
   `registre.json` a une `api`.
3. **Films** : Worker réservé à `/videos/*.mp4`, qui répond aux requêtes partielles (Safari).
4. **Mentions légales** : l'hébergeur nommé suit le build (`HOST` du gabarit) ; les deux hébergements
   peuvent donc coexister pendant l'essai, chacun avec la bonne mention.
5. **Déploiement** par `.github/workflows/cloudflare.yml`, inactif sans `PORTAIL_CLOUDFLARE` = `true`.

## Limites
- La CSP garde `'unsafe-inline'` pour les scripts : le gabarit a des scripts et une cinquantaine de
  gestionnaires dans le HTML. Elle bloque les domaines étrangers et l'encadrement, pas une injection.
  Les sortir du HTML serait un chantier à part.
- HSTS sans `includeSubDomains` : `autodiscover` est servi par IONOS.
