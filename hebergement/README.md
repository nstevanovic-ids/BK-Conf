# Hébergement du portail sur Cloudflare

Le portail est un site statique (`_site/`, écrit par `scripts/build_portail.py --hote cloudflare`),
servi par Cloudflare Workers. Décision : `docs/decisions/2026-12-24-hebergement-cloudflare.md`.

- `wrangler.toml` : fichiers publiés, page 404, films confiés au Worker.
- `src/index.js` : requêtes partielles des films (`/videos/*.mp4`), exigées par Safari.
- `_site/_headers` : en-têtes de sécurité, écrits par le build (`headers_file()`), jamais à la main.

## Essai en local

```bash
cd hebergement
npm ci
npm run build
npm run dev        # http://127.0.0.1:8790
npm test           # 21 contrôles HTTP
```

## Mise en service

Jusqu'à l'étape 4, `balkanconfederation.com` reste servi par GitHub Pages, sans changement.

### 1. Secrets et variable GitHub (*Settings* > *Secrets and variables* > *Actions*)
- Secrets `CLOUDFLARE_API_TOKEN` (modèle « Edit Cloudflare Workers ») et `CLOUDFLARE_ACCOUNT_ID`,
  les mêmes que pour le registre (`registre/README.md`).
- Variable `PORTAIL_CLOUDFLARE` = `true`.

### 2. Essai
*Actions* > *Deploy portal to Cloudflare* > *Run workflow*. Le journal donne l'adresse d'essai
`https://balkan-confederation.<compte>.workers.dev` (hors des moteurs de recherche), à contrôler par
`BASE=https://… npm test`, puis sur un iPhone pour les films.

### 3. Zone DNS
Ajouter le domaine à Cloudflare (offre gratuite), puis comparer chaque enregistrement au panneau IONOS.
À garder à l'identique, **sans proxy** (nuage gris) : MX, SPF, DKIM (deux), `autodiscover`, `_dmarc`.
Réglages de la zone :
- *Always Use HTTPS* activé, TLS 1.2 au minimum ;
- *Web Analytics* automatique et *Email Address Obfuscation* désactivés : ils ajoutent un script aux
  pages, et le portail déclare ne mesurer aucune audience.

### 4. Bascule
1. Chez IONOS, remplacer les serveurs DNS par ceux de Cloudflare ; attendre la zone *Active*.
   Les adresses de GitHub, recopiées sans proxy, tiennent le site pendant ce temps.
2. Retirer les A, AAAA et `www` de GitHub ; dans `wrangler.toml`, activer `routes` et passer
   `workers_dev` à `false` ; déployer.
3. Redirection de `www` vers le domaine nu (*Rules* > *Redirect Rules*, 301, chemin conservé), avec un
   enregistrement `www` en proxy.
4. `BASE=https://balkanconfederation.com npm test`, envoi et réception d'un e-mail de contact.

Retour en arrière : remettre les A, AAAA et `www` de GitHub, sans proxy.

### 5. Après quelques jours
DNSSEC (enregistrement DS chez IONOS), CAA, DMARC plus strict ; puis arrêt de GitHub Pages et retrait de
la vérification GitHub. Les anciens liens `github.io` cessent alors de rediriger.
