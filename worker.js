// Vetted CFB Worker: serves the static site (./site), the player-data API (lib/api.mjs) and three small server routes.
//   GET  /api/...      - player-level data, one view at a time (lib/api.mjs); the full files live encrypted in site/_private/
//   /_private/*        - never served to the public (404); the Worker reads those shards itself (lib/store.mjs)
//   POST /api/contact  - contact form (validated, spam-checked, stored in Cloudflare D1)
//   POST /api/role     - anonymous "who are you?" choice (recruit / fan / coach), counts only
//   GET  /inbox        - private page to read messages and role counts (needs the INBOX_KEY secret)
// Setup needed in the Cloudflare dashboard: a D1 database bound as DB, and a secret named INBOX_KEY.
// Until both exist, the routes answer "not configured" and the site shows the X link instead.

import { makeStore } from './lib/store.mjs';
import { ROUTES } from './lib/api.mjs';

const ROLES = new Set(['recruit', 'fan', 'coach', 'skip']);
const SOURCES = new Set(['popup', 'home', 'contact']);
const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow' } });
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// IPv6 visitors usually hold a whole /64 block, so they are counted by that prefix (security review Dec. 24)
export function ipKey(ip) {
  if (!ip.includes(':')) return ip;
  const [h, t] = ip.toLowerCase().split('::'), a = h ? h.split(':') : [], b = t ? t.split(':') : [];
  const g = t === undefined ? a : [...a, ...Array(Math.max(0, 8 - a.length - b.length)).fill('0'), ...b];
  return g.slice(0, 4).map((x) => parseInt(x || '0', 16).toString(16)).join(':') + '::/64';
}
async function ipHash(req) {
  // Only a one-way hash of the visitor's IP is kept, for rate limiting. The IP itself is never stored.
  const ip = ipKey(req.headers.get('cf-connecting-ip') || '');
  const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('vettedcfb:' + ip));
  return [...new Uint8Array(d)].slice(0, 8).map((b) => b.toString(16).padStart(2, '0')).join('');
}
async function ensureTables(db) {
  await db.batch([
    db.prepare('CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, name TEXT, email TEXT, role TEXT, msg TEXT NOT NULL, iph TEXT)'),
    db.prepare('CREATE TABLE IF NOT EXISTS roles (id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, role TEXT NOT NULL, src TEXT, iph TEXT)'),
  ]);
}

async function contact(req, env) {
  if (!env.DB) return json({ ok: false, reason: 'not_configured' }, 503);
  let b; try { b = await req.json(); } catch { return json({ ok: false, reason: 'bad_request' }, 400); }
  // Spam checks: a hidden field people never fill in, and a minimum time on the page before sending.
  if (b.website) return json({ ok: true });
  if (!(Number(b.t) >= 3000)) return json({ ok: false, reason: 'too_fast' }, 400);
  const msg = String(b.msg || '').trim(), email = String(b.email || '').trim(), name = String(b.name || '').trim();
  const role = ['fan', 'recruit', 'coach', 'media', 'other'].includes(b.role) ? b.role : 'other';
  if (msg.length < 2 || msg.length > 4000) return json({ ok: false, reason: 'message_length' }, 400);
  if (email && (email.length > 200 || !/^\S+@\S+\.\S+$/.test(email))) return json({ ok: false, reason: 'email' }, 400);
  if (name.length > 100) return json({ ok: false, reason: 'name_length' }, 400);
  if ((msg.match(/https?:\/\//g) || []).length > 3) return json({ ok: false, reason: 'links' }, 400);
  await ensureTables(env.DB);
  const iph = await ipHash(req);
  const recent = await env.DB.prepare("SELECT COUNT(*) AS n FROM messages WHERE iph = ? AND at > datetime('now','-1 hour')").bind(iph).first();
  if (recent && recent.n >= 5) return json({ ok: false, reason: 'rate_limited' }, 429);
  await env.DB.prepare("INSERT INTO messages (at, name, email, role, msg, iph) VALUES (datetime('now'), ?, ?, ?, ?, ?)").bind(name, email, role, msg, iph).run();
  return json({ ok: true });
}

async function role(req, env) {
  if (!env.DB) return json({ ok: false, reason: 'not_configured' }, 503);
  let b; try { b = await req.json(); } catch { return json({ ok: false }, 400); }
  if (!ROLES.has(b.role)) return json({ ok: false }, 400);
  const src = SOURCES.has(b.src) ? b.src : 'popup';
  await ensureTables(env.DB);
  const iph = await ipHash(req);
  const dup = await env.DB.prepare("SELECT COUNT(*) AS n FROM roles WHERE iph = ? AND role = ? AND at > datetime('now','-1 day')").bind(iph, b.role).first();
  if (!dup || dup.n === 0) await env.DB.prepare("INSERT INTO roles (at, role, src, iph) VALUES (datetime('now'), ?, ?, ?)").bind(b.role, src, iph).run();
  return json({ ok: true });
}

async function inbox(req, env) {
  const url = new URL(req.url), key = url.searchParams.get('key') || '';
  const page = (body, status = 200) => new Response(`<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex,nofollow"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Vetted CFB inbox</title><style>body{font:16px/1.5 system-ui,sans-serif;max-width:900px;margin:24px auto;padding:0 16px;color:#14213D;background:#F6F3EC}h1,h2{font-family:Oswald,system-ui}table{border-collapse:collapse;width:100%;background:#fff}td,th{border:1px solid #DDD7C8;padding:6px 8px;text-align:left;vertical-align:top}th{background:#14213D;color:#fff}.m{white-space:pre-wrap}</style>${body}`,
    { status, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow' } });
  if (!env.INBOX_KEY || !env.DB) return page('<h1>Inbox not set up yet</h1><p>Add the D1 database binding (DB) and the INBOX_KEY secret in Cloudflare.</p>', 503);
  if (key.length < 10 || key !== env.INBOX_KEY) return page('<h1>Not allowed</h1>', 401);
  await ensureTables(env.DB);
  const roles = (await env.DB.prepare('SELECT role, src, COUNT(*) AS n FROM roles GROUP BY role, src ORDER BY n DESC').all()).results;
  const days = (await env.DB.prepare("SELECT date(at) AS d, role, COUNT(*) AS n FROM roles WHERE at > datetime('now','-30 day') GROUP BY d, role ORDER BY d DESC").all()).results;
  const msgs = (await env.DB.prepare('SELECT at, name, email, role, msg FROM messages ORDER BY id DESC LIMIT 200').all()).results;
  const total = roles.reduce((a, r) => a + r.n, 0), byRole = {};
  roles.forEach((r) => { byRole[r.role] = (byRole[r.role] || 0) + r.n; });
  return page(`<h1>Vetted CFB inbox</h1>
  <h2>Who's visiting (from the "Who are you?" buttons)</h2><p>${total} answers in total. Each visitor counts once per role per day; no names or IP addresses are stored.</p>
  <table><tr><th>Role</th><th>Answers</th><th>Share</th></tr>${Object.entries(byRole).sort((a, b) => b[1] - a[1]).map(([k, n]) => `<tr><td>${esc(k)}</td><td>${n}</td><td>${total ? Math.round((100 * n) / total) : 0}%</td></tr>`).join('')}</table>
  <h3>By where they clicked</h3><table><tr><th>Role</th><th>Where</th><th>Answers</th></tr>${roles.map((r) => `<tr><td>${esc(r.role)}</td><td>${esc(r.src)}</td><td>${r.n}</td></tr>`).join('')}</table>
  <h3>Last 30 days</h3><table><tr><th>Day</th><th>Role</th><th>Answers</th></tr>${days.map((r) => `<tr><td>${esc(r.d)}</td><td>${esc(r.role)}</td><td>${r.n}</td></tr>`).join('')}</table>
  <h2>Messages (${msgs.length})</h2><table><tr><th>When (UTC)</th><th>From</th><th>Role</th><th>Message</th></tr>${msgs.map((m) => `<tr><td>${esc(m.at)}</td><td>${esc(m.name || '(no name)')}<br>${m.email ? `<a href="mailto:${esc(m.email)}">${esc(m.email)}</a>` : '(no email)'}</td><td>${esc(m.role)}</td><td class="m">${esc(m.msg)}</td></tr>`).join('')}</table>`);
}

// Per-visitor limit for the data API: 300 requests a minute (above any person browsing, far below bulk copying).
// shortcut: in-memory per isolate, so it is best effort (each Cloudflare location and isolate counts separately); a KV or
// Durable Object counter would be exact, upgrade if scraping shows up in the analytics.
const LIMIT = 300, WINDOW = 60_000, HITS = new Map();
function limited(iph) {
  const now = Date.now(), h = HITS.get(iph);
  if (!h || now - h.t >= WINDOW) { HITS.set(iph, { t: now, n: 1 }); if (HITS.size > 5000) for (const [k, v] of HITS) if (now - v.t >= WINDOW) HITS.delete(k); return false; }
  return ++h.n > LIMIT;
}
// Daily allowance per visitor (JC Dec. 24: stop bulk extraction without affecting normal visitors). Free: uses the existing D1
// database. Each answer costs 1 unit plus 1 per 10 rows returned (1 per 5 full player records), charged after the answer.
// A heavy browsing session (36 views, security review) is about 10% of the allowance; copying the 78,495-row signee list
// takes one visitor more than a week. Counts are batched per isolate (one D1 write per 25 units or per minute); if D1 is
// unavailable the limiter fails open so visitors never lose the site.
const DAILY = 1000, PER_RECORD = new Set(['/api/players', '/api/wall']);
const QUOTA = new Map();   // iph -> {day, known, pending, t}
export function unitCost(path, body) {
  const p = body && body.p, rows = Array.isArray(p) ? p.length : p && typeof p === 'object' ? Object.keys(p).length : 0;
  return 1 + Math.floor(rows / (PER_RECORD.has(path) ? 5 : 10));
}
async function overDaily(env, iph, cost) {   // cost 0: only check; otherwise record the cost
  if (!env.DB) return false;
  const day = new Date().toISOString().slice(0, 10), now = Date.now();
  let q = QUOTA.get(iph);
  if (!q || q.day !== day) { q = { day, known: 0, pending: 0, t: 0 }; QUOTA.set(iph, q); if (QUOTA.size > 5000) QUOTA.clear(); }
  const max = Number(env.DAILY_UNITS) || DAILY;   // DAILY_UNITS only for tests
  if (!cost) return q.known + q.pending >= max;
  q.pending += cost;
  if (q.pending >= 25 || now - q.t > 60_000) {
    const add = q.pending; q.pending = 0; q.t = now;
    try {
      if (!overDaily.ready) { await env.DB.prepare('CREATE TABLE IF NOT EXISTS quota (day TEXT NOT NULL, iph TEXT NOT NULL, units INTEGER NOT NULL, PRIMARY KEY (day, iph))').run(); overDaily.ready = 1; }
      const r = await env.DB.prepare('INSERT INTO quota (day, iph, units) VALUES (?, ?, ?) ON CONFLICT(day, iph) DO UPDATE SET units = units + excluded.units RETURNING units').bind(day, iph, add).first();
      if (r) q.known = r.units;
    } catch (e) { q.known += add; console.log('quota write failed', String(e)); }   // fail open: keep counting locally
  }
  return false;
}
const apiJSON = (body, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { 'content-type': 'application/json', 'cache-control': status === 200 ? 'public, max-age=300' : 'no-store', 'x-robots-tag': 'noindex, nofollow' } });
let STORE = null;
async function dataApi(req, env, route) {
  if (req.method !== 'GET') return apiJSON({ ok: false }, 405);
  const iph = await ipHash(req);
  if (limited(iph)) return apiJSON({ ok: false, reason: 'rate_limited' }, 429);   // first, so rejected requests count too
  // the site's own pages send this header; plain copying scripts that don't are turned away (cheap filter, not security)
  if (req.headers.get('x-vetted') !== '1') return apiJSON({ ok: false, reason: 'forbidden' }, 403);
  if (await overDaily(env, iph, 0)) return apiJSON({ ok: false, reason: 'daily_limit' }, 429);
  if (!STORE) STORE = makeStore(env);
  try {
    const path = new URL(req.url).pathname, body = await route(STORE, env, new URL(req.url).searchParams), cost = unitCost(path, body);
    await overDaily(env, iph, cost);
    const r = apiJSON({ ok: true, ...body }); r.headers.set('x-units', String(cost)); return r;
  }
  catch (e) { return e.status === 400 ? apiJSON({ ok: false, reason: 'bad_request' }, 400) : apiJSON({ ok: false, reason: 'server_error' }, 500); }
}

export default {
  async fetch(req, env) {
    const { pathname } = new URL(req.url);
    // case-insensitive and encoded spellings too: nothing under _private is ever served to the public
    let dp = pathname; try { dp = decodeURIComponent(pathname); } catch { /* keep raw */ }
    if (/^\/+_private(\/|$)/i.test(dp)) return new Response('Not found', { status: 404, headers: { 'x-robots-tag': 'noindex, nofollow' } });
    if (ROUTES[pathname]) return dataApi(req, env, ROUTES[pathname]);
    try {
      if (pathname === '/api/contact') return req.method === 'POST' ? await contact(req, env) : json({ ok: false }, 405);
      if (pathname === '/api/role') return req.method === 'POST' ? await role(req, env) : json({ ok: false }, 405);
      if (pathname === '/inbox') return await inbox(req, env);
    } catch (e) {
      return json({ ok: false, reason: 'server_error' }, 500);   // never expose internals
    }
    return env.ASSETS.fetch(req);
  },
};
