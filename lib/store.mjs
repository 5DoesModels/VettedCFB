// Private data store for the Worker (Dec. 23, 2026). Reads the encrypted shards that engine/bootstrap/privatize.py writes
// to site/_private/, through the static-assets binding (never public: worker.js answers 404 on /_private/*).
// Shard = nonce(12) + AES-256-GCM(data, aad = shard path). Parsed shards are cached per isolate in a Map, so a warm Worker
// never parses the same shard twice. Binary tables (t/<name>/) are column arrays read in place: no JSON parse at all.

const td = new TextDecoder();
const NULL_I = -2147483648;

export function makeStore(env) {
  let keyP = null;
  const key = () => keyP || (keyP = (async () => {
    if (!env.DATA_KEY) throw new Error('DATA_KEY secret is not set');
    const raw = Uint8Array.from(atob(env.DATA_KEY.trim()), (c) => c.charCodeAt(0));
    return crypto.subtle.importKey('raw', raw, 'AES-GCM', false, ['decrypt']);
  })());
  async function bytes(rel) {
    const r = await env.ASSETS.fetch(new Request('https://assets.local/_private/' + rel));
    if (!r.ok) throw new Error('missing shard ' + rel);
    const b = new Uint8Array(await r.arrayBuffer());
    return new Uint8Array(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: b.subarray(0, 12), additionalData: new TextEncoder().encode(rel) }, await key(), b.subarray(12)));
  }
  return { bytes };
}

// module-level cache: survives between requests in the same isolate
const CACHE = new Map();
function cached(k, f) {
  let p = CACHE.get(k);
  if (!p) { p = f(); CACHE.set(k, p); p.catch(() => CACHE.delete(k)); }
  return p;
}

export const shardJSON = (S, rel) => cached('j:' + rel, async () => JSON.parse(td.decode(await S.bytes(rel))));

export function table(S, name) {
  return cached('t:' + name, async () => {
    const h = await shardJSON(S, `t/${name}/h.json`);
    const parts = await Promise.all(Array.from({ length: h.parts }, (_, i) => S.bytes(`t/${name}/b${i}.bin`)));
    const len = parts.reduce((a, p) => a + p.length, 0), buf = new Uint8Array(len);
    let o = 0; for (const p of parts) { buf.set(p, o); o += p.length; }
    return new Table(h, buf.buffer);
  });
}

// Column reader. Types match privatize.py: b bool, h int16, i int32, f float64, d dictionary string, s string, j JSON.
export class Table {
  constructor(h, buf) {
    this.n = h.n; this.cols = h.cols.map((m) => {
      const c = { t: m.t };
      if (m.t === 'b') c.a = new Uint8Array(buf, m.o, this.n);
      else if (m.t === 'h') c.a = new Int16Array(buf, m.o, this.n);
      else if (m.t === 'i') c.a = new Int32Array(buf, m.o, this.n);
      else if (m.t === 'f') c.a = new Float64Array(buf, m.o, this.n);
      else if (m.t === 'd') { c.a = new Uint16Array(buf, m.o, this.n); c.dict = m.dict; }
      else { c.off = new Uint32Array(buf, m.o, this.n + 1); c.bytes = new Uint8Array(buf, m.so, c.off[this.n]); c.absent = m.absent && m.absent.length ? new Set(m.absent) : null; }
      return c;
    });
  }
  get(ci, i) {
    const c = this.cols[ci];
    switch (c.t) {
      case 'b': { const v = c.a[i]; return v === 2 ? null : v === 1; }
      case 'h': { const v = c.a[i]; return v === -32768 ? null : v; }
      case 'i': { const v = c.a[i]; return v === NULL_I ? null : v; }
      case 'f': { const v = c.a[i]; return v !== v ? null : v; }
      case 'd': { const v = c.a[i]; return v === 65535 ? null : c.dict[v]; }
      case 's': return td.decode(c.bytes.subarray(c.off[i], c.off[i + 1]));
      default: { if (c.absent && c.absent.has(i)) return undefined; const s = td.decode(c.bytes.subarray(c.off[i], c.off[i + 1])); return s ? JSON.parse(s) : null; }
    }
  }
  // the row as it was in the public JSON (absent trailing fields dropped)
  row(i, upto = this.cols.length) {
    const r = [];
    for (let c = 0; c < upto; c++) { const v = this.get(c, i); if (v !== undefined) r.push(v); }
    return r;
  }
  // a numeric column as Float64Array (NaN = null), and a dictionary column's codes (65535 = null); built once per isolate
  num(ci) {
    const c = this.cols[ci];
    if (!c.num) { const a = new Float64Array(this.n); for (let i = 0; i < this.n; i++) { const v = this.get(ci, i); a[i] = v == null ? NaN : +v; } c.num = a; }
    return c.num;
  }
  code(ci, value) { const c = this.cols[ci]; return c.t === 'd' ? c.dict.indexOf(value) : -2; }
  // a whole string column as one string plus its offsets (for substring search over ASCII text)
  text(ci) {
    const c = this.cols[ci];
    if (!c.txt) c.txt = td.decode(c.bytes);
    return { s: c.txt, off: c.off };
  }
}

// FNV-1a over UTF-16 code units (same as name_bucket() in privatize.py)
export function nameBucket(name, buckets = 256) {
  let h = 2166136261;
  for (let i = 0; i < name.length; i++) { h ^= name.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; }
  return h % buckets;
}
