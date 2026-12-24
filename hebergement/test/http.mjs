// Contrôle HTTP du portail hébergé chez Cloudflare. Local : `npm run build && npm run dev`, puis
// `npm test`. En ligne : BASE=https://… npm test
import { readFileSync } from 'node:fs';
const BASE = (process.env.BASE || 'http://127.0.0.1:8790').replace(/\/$/, '');
let fails = 0;
const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };
const get = (p, headers = {}, o = {}) => fetch(BASE + p, { headers, redirect: 'manual', ...o });
const secured = r => /frame-ancestors 'none'/.test(r.headers.get('content-security-policy') || '')
  && /max-age=31536000/.test(r.headers.get('strict-transport-security') || '')
  && r.headers.get('x-content-type-options') === 'nosniff' && r.headers.get('x-frame-options') === 'DENY'
  && r.headers.get('referrer-policy') === 'strict-origin-when-cross-origin';

let r = await get('/'); ok(r.status === 200 && secured(r), 'accueil : 200 et en-têtes de sécurité');
ok(r.headers.get('cache-control') === 'public, max-age=600', 'cache de dix minutes : ' + r.headers.get('cache-control'));
const html = await r.text(); ok(html.includes("const HOST='cloudflare'"), 'hôte déclaré : Cloudflare');
for (const p of ['/state/DA-08/', '/constitution/title-4/', '/popular-votes/', '/export/', '/js/carte.js', '/data/etats.json', '/robots.txt', '/sitemap.xml']) {
  r = await get(p); ok(r.status === 200 && secured(r), p + ' : 200, en-têtes'); await r.arrayBuffer();
}
r = await get('/state/DA-08'); ok([301, 307, 308].includes(r.status) && r.headers.get('location').endsWith('/state/DA-08/'), 'adresse sans barre finale redirigée');
r = await get('/nimporte-quoi'); ok(r.status === 404 && secured(r) && (await r.text()).includes('Page not found'), 'adresse inconnue : 404.html');
r = await get('/_headers'); ok(r.status === 404, '_headers non servi');

const V = '/videos/BN-04.mp4', src = readFileSync(new URL('../../portail' + V, import.meta.url)), N = src.length;
const bytes = async x => Buffer.from(await x.arrayBuffer());
r = await get(V); ok(r.status === 200 && r.headers.get('accept-ranges') === 'bytes' && (await bytes(r)).equals(src) && secured(r), 'film entier : 200, en-têtes');
r = await get(V, { Range: 'bytes=0-1' }); ok(r.status === 206 && r.headers.get('content-range') === `bytes 0-1/${N}` && (await bytes(r)).equals(src.subarray(0, 2)), 'sonde de Safari 0-1 : 206');
r = await get(V, { Range: 'bytes=1000-' }); ok(r.status === 206 && (await bytes(r)).equals(src.subarray(1000)), 'fin de film : 206');
r = await get(V, { Range: 'bytes=-500' }); ok(r.status === 206 && (await bytes(r)).equals(src.subarray(N - 500)), '500 derniers octets : 206');
r = await get(V, { Range: `bytes=${N}-` }); ok(r.status === 416 && r.headers.get('content-range') === `bytes */${N}`, 'hors du film : 416');
r = await get(V, { Range: 'bytes=0-1', 'If-Range': '"autre"' }); ok(r.status === 200, 'film modifié entre-temps : fichier entier'); await r.arrayBuffer();
r = await get('/videos/ZZ-99.mp4'); ok(r.status === 404, 'film inexistant : 404');
console.log(fails ? `${fails} ÉCHEC(S)` : 'TOUT PASSE');
process.exit(fails ? 1 : 0);
