// Test helper: read the encrypted player-level shards in site/_private (engine/bootstrap/privatize.py) from Node tests.
// Needs the data key: VETTED_DATA_KEY or ~/vetted_data_key.txt. Never print what it returns in bulk.
const fs = require('node:fs'), path = require('node:path'), os = require('node:os'), crypto = require('node:crypto');
const SITE = process.env.VETTED_SITE || path.join(__dirname, '..', 'site');
let KEY = null;
const key = () => KEY || (KEY = Buffer.from((process.env.VETTED_DATA_KEY || fs.readFileSync(path.join(os.homedir(), 'vetted_data_key.txt'), 'utf8')).trim(), 'base64'));
function shard(rel, site = SITE) {
  const b = fs.readFileSync(path.join(site, '_private', rel));
  const d = crypto.createDecipheriv('aes-256-gcm', key(), b.subarray(0, 12));
  d.setAAD(Buffer.from(rel)); d.setAuthTag(b.subarray(b.length - 16));
  return Buffer.concat([d.update(b.subarray(12, b.length - 16)), d.final()]);
}
const json = (rel, site) => JSON.parse(shard(rel, site).toString('utf8'));
function table(name, site = SITE) {   // rows exactly as in the old public JSON (see decode_table in privatize.py)
  const h = json(`t/${name}/h.json`, site), buf = Buffer.concat(Array.from({ length: h.parts }, (_, i) => shard(`t/${name}/b${i}.bin`, site)));
  const n = h.n, rows = Array.from({ length: n }, () => []);
  for (const m of h.cols) {
    let vals;
    if (m.t === 'b') vals = Array.from(buf.subarray(m.o, m.o + n), (x) => (x === 2 ? null : x === 1));
    else if (m.t === 'h') vals = Array.from({ length: n }, (_, i) => { const x = buf.readInt16LE(m.o + 2 * i); return x === -32768 ? null : x; });
    else if (m.t === 'i') vals = Array.from({ length: n }, (_, i) => { const x = buf.readInt32LE(m.o + 4 * i); return x === -2147483648 ? null : x; });
    else if (m.t === 'f') vals = Array.from({ length: n }, (_, i) => { const x = buf.readDoubleLE(m.o + 8 * i); return x !== x ? null : x; });
    else if (m.t === 'd') vals = Array.from({ length: n }, (_, i) => { const x = buf.readUInt16LE(m.o + 2 * i); return x === 65535 ? null : m.dict[x]; });
    else {
      const ab = new Set(m.absent || []);
      vals = Array.from({ length: n }, (_, i) => {
        const a = buf.readUInt32LE(m.o + 4 * i), b = buf.readUInt32LE(m.o + 4 * i + 4), s = buf.subarray(m.so + a, m.so + b).toString('utf8');
        return m.t === 's' ? s : ab.has(i) ? undefined : s ? JSON.parse(s) : null;
      });
    }
    vals.forEach((v, i) => { if (v !== undefined) rows[i].push(v); });
  }
  return rows;
}
// convenience views of the old public files
const players = (site) => Object.assign({}, ...Array.from({ length: 256 }, (_, i) => json(`pl/${i}.json`, site)));
const search = (site) => { const X = JSON.parse(fs.readFileSync(path.join(site || SITE, 'idx.json'), 'utf8')); return { s: X.s, g: X.g, p: table('search', site).map((r) => r.slice(0, 12)) }; };
const finder = (pos, site) => table('f_' + pos, site);
module.exports = { shard, json, table, players, search, finder, SITE };
// the Worker's own API code (lib/api.mjs) over these files, for tests that need what a view receives
async function worker(site = SITE) {
  const { makeStore } = await import('../lib/store.mjs'), { ROUTES } = await import('../lib/api.mjs');
  const env = { DATA_KEY: key().toString('base64'), ASSETS: { fetch: async (req) => { const p = path.join(site, decodeURIComponent(new URL(req.url).pathname)); return fs.existsSync(p) ? new Response(fs.readFileSync(p)) : new Response('', { status: 404 }); } } };
  const S = makeStore(env);
  return async (p, params = {}) => ({ ok: true, ...(await ROUTES['/api/' + p](S, env, new URLSearchParams(Object.entries(params).filter(([, v]) => v != null).map(([k, v]) => [k, String(v)])))) });
}
module.exports.worker = worker;
