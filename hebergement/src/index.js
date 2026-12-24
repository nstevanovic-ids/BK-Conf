// Films des États (/videos/*.mp4) : requêtes partielles.
// Les fichiers statiques de Cloudflare ignorent l'en-tête Range et renvoient toujours le fichier
// entier (200) ; Safari (iPhone, iPad, Mac) ne lit un film que si le serveur répond 206. Les films
// pèsent moins de 5 Mo : le découpage se fait en mémoire.
export function parseRange(h, size) {
  const m = /^bytes=(\d*)-(\d*)$/.exec((h || '').trim());
  if (!m || (!m[1] && !m[2])) return null;                       // absent, multiple ou illisible : fichier entier
  if (!m[1]) { const n = Math.min(+m[2], size); return n ? [size - n, size - 1] : false; }
  const a = +m[1], b = m[2] ? Math.min(+m[2], size - 1) : size - 1;
  if (m[2] && +m[2] < a) return null;
  return a < size ? [a, b] : false;                               // false : hors du fichier (416)
}

export default {
  async fetch(req, env) {
    const range = req.headers.get('Range');
    const inner = new Headers(req.headers);
    inner.delete('Range');
    inner.delete('If-Range');
    const res = await env.ASSETS.fetch(new Request(req.url, { method: req.method, headers: inner }));
    if (res.status !== 200) return res;
    const h = new Headers(res.headers);
    h.set('Accept-Ranges', 'bytes');
    const cond = req.headers.get('If-Range');                     // fichier changé depuis : tout renvoyer
    if (!range || req.method !== 'GET' || (cond && cond !== res.headers.get('ETag')))
      return new Response(res.body, { status: 200, headers: h });
    const buf = await res.arrayBuffer();
    const r = parseRange(range, buf.byteLength);
    h.delete('Content-Length');
    if (r === null) return new Response(buf, { status: 200, headers: h });
    if (r === false) {
      h.set('Content-Range', `bytes */${buf.byteLength}`);
      return new Response(null, { status: 416, headers: h });
    }
    h.set('Content-Range', `bytes ${r[0]}-${r[1]}/${buf.byteLength}`);
    return new Response(buf.slice(r[0], r[1] + 1), { status: 206, headers: h });
  },
};
