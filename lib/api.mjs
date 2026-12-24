// Player-data API (Dec. 23, 2026). Each GET /api/... answers only what one view displays: one class, one player, one
// coach's list, the visible page of a filtered list (filtered and sorted here, with the same rules the page used to apply
// to the whole file), or the top 7 search matches. Hard cap: 200 player rows per response, 60 player records per lookup.
// Filters and sorts below are ports of the page code in site/index.html; the function named in each comment is the original.
import { shardJSON, table, nameBucket } from './store.mjs';

const MAXROWS = 200, MAXIDS = 60, B = 256;
const POSK = ['QB', 'RB', 'WR', 'TE', 'OL', 'DL', 'EDGE', 'LB', 'DB'];
const EXP_MIN = 5;
export const searchNorm = (x) => String(x || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/['’]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
const cap = (v, d = 30) => Math.max(0, Math.min(MAXROWS, Number.isFinite(+v) && v !== '' && v != null ? Math.floor(+v) : d));
const off = (v) => Math.max(0, Number.isFinite(+v) ? Math.floor(+v) : 0);
const int = (v, d) => (v === null || v === undefined || v === '' || !Number.isFinite(+v) ? d : Math.floor(+v));
const bad = (reason) => { const e = new Error(reason); e.status = 400; throw e; };

// public idx.json (school and position lists, coach names, FBS list): small, read once per isolate
let IDXP = null;
const idx = (env) => IDXP || (IDXP = env.ASSETS.fetch(new Request('https://assets.local/idx.json')).then((r) => r.json()).catch((e) => { IDXP = null; throw e; }));

// player tags for [name, year, school] triples: both 'n|y|s' and 'n|y' when present (tagKey in index.html)
async function tagsFor(S, triples) {
  const out = {}, by = new Map();
  for (const t of triples) { if (!t || typeof t[0] !== 'string') continue; const b = nameBucket(t[0], B); if (!by.has(b)) by.set(b, []); by.get(b).push(t); }
  await Promise.all([...by].map(async ([b, list]) => {
    const T = await shardJSON(S, `tg/${b}.json`);
    for (const [n, y, s] of list) { const k = n + '|' + y; if (T[k]) out[k] = T[k]; if (s && T[k + '|' + s]) out[k + '|' + s] = T[k + '|' + s]; }
  }));
  return out;
}
async function records(S, ids) {
  const p = {}, by = new Map();
  for (const id of ids) { const b = id % B; if (!by.has(b)) by.set(b, []); by.get(b).push(id); }
  await Promise.all([...by].map(async ([b, list]) => { const P = await shardJSON(S, `pl/${b}.json`); for (const id of list) if (P[id]) p[id] = P[id]; }));
  return p;
}
const ids = (v, max) => [...new Set(String(v || '').split(',').filter((x) => /^\d{1,7}$/.test(x)).map(Number))].slice(0, max);

// ---------- player records (T(i) in the page) ----------
async function players(S, q) {
  const list = ids(q.get('ids'), MAXIDS), p = await records(S, list);
  return { p, tags: await tagsFor(S, Object.values(p).map((t) => [t.n, t.y, t.sg])) };
}
// home card wall: positions in the overachiever pool, chosen by the page's own shuffle (wallTags)
async function wall(S, q) {
  const pool = await shardJSON(S, 'wall.json');
  const pos = String(q.get('i') || '').split(',').filter((x) => /^\d+$/.test(x)).map(Number).filter((i) => i < pool.length).slice(0, 8);
  const p = await records(S, pos.map((i) => +pool[i]));
  return { ids: pos.map((i) => +pool[i]), p, tags: await tagsFor(S, Object.values(p).map((t) => [t.n, t.y, t.sg])) };
}

// ---------- signee index (search.json rows; column 12 is the normalized name) ----------
function matches(T, q, cb) {   // every row whose normalized name contains q, in file order
  const { s, off: o } = T.text(12);
  let i = s.indexOf(q), lo = 0;
  while (i >= 0) {
    let a = lo, b = T.n - 1;   // row containing offset i
    while (a < b) { const m = (a + b + 1) >> 1; if (o[m] <= i) a = m; else b = m - 1; }
    if (i + q.length <= o[a + 1]) { cb(a); lo = a + 1; i = s.indexOf(q, o[a + 1]); } else { lo = a; i = s.indexOf(q, i + 1); }
  }
}
const SR = (T, i) => T.row(i, 12);
async function search(S, q) {
  const qq = searchNorm(q.get('q'));
  if (qq.length < 3) return { p: [] };
  const T = await table(S, 'search'), { s: txt, off: o } = T.text(12), pick = T.num(5), yr = T.num(1), pl = [], sc = new Map();
  matches(T, qq, (i) => {
    const n = txt.slice(o[i], o[i + 1]), sp = n.indexOf(' '), last = sp < 0 ? '' : n.slice(sp + 1);
    pl.push(i); sc.set(i, (n === qq ? 0 : 4) + (last.startsWith(qq) || n.startsWith(qq) ? 0 : 2) + (pick[i] ? 0 : 1));
  });
  pl.sort((a, b) => sc.get(a) - sc.get(b) || ((pick[a] || 999) - (pick[b] || 999)) || yr[b] - yr[a]);
  return { p: pl.slice(0, 7).map((i) => SR(T, i)) };
}
// players list (drawPlayers): filters, sort, total and one page. Table search_ord holds the three sort orders (privatize.py),
// so a list walks a presorted order; a name search sorts its few matches by their position in that order.
const ORDER = { dev: 0, new: 1, pick: 2 };
function ranks(T, ci) { const c = T.cols[ci]; if (!c.rank) { const r = new Int32Array(T.n); for (let k = 0; k < T.n; k++) r[c.a[k]] = k; c.rank = r; } return c.rank; }
async function plist(S, q) {
  const [T, O] = await Promise.all([table(S, 'search'), table(S, 'search_ord')]), n = cap(q.get('n')), o = off(q.get('off'));
  const qq = searchNorm(q.get('q')), sch = int(q.get('s'), -1), pos = int(q.get('pos'), -1), stv = q.get('st') === '' || q.get('st') == null ? -1 : int(q.get('st'), -1);
  const y0 = int(q.get('y0'), 2002), y1 = int(q.get('y1'), 2026), home = q.get('home') || '', out = q.get('out') || '', signed = q.get('scope') === 'signed', sort = q.get('sort') || 'dev';
  const Y = T.num(1), G = T.num(2), SI = T.num(3), LI = T.num(4), PK = T.num(5), ST = T.num(6), TRN = T.num(8), RD = T.num(9), HC = T.cols[7].a, hc = home ? T.code(7, home) : -1;
  if (home && hc < 0) return { total: 0, p: [], tags: {} };
  const ok = (i) => (sch < 0 || SI[i] === sch || (!signed && LI[i] === sch)) && Y[i] >= y0 && Y[i] <= y1 && (pos < 0 || G[i] === pos) && (stv < 0 || ST[i] === stv) && (!home || HC[i] === hc) &&
    (!out || (out === 'd' && PK[i]) || (out === 'r1' && RD[i] === 1) || (out === 't' && TRN[i]) || (out === 'u' && !PK[i]));
  const oc = ORDER[sort === 'dev' && !qq ? 'dev' : sort === 'new' ? 'new' : 'pick'], rows = [];
  let total = 0, page;
  if (qq) { matches(T, qq, (i) => { if (ok(i)) rows.push(i); }); const r = ranks(O, oc); rows.sort((a, b) => r[a] - r[b]); total = rows.length; page = rows.slice(o, o + n); }
  else { const perm = O.cols[oc].a; for (let k = 0; k < T.n; k++) { const i = perm[k]; if (ok(i)) { if (total >= o && total < o + n) rows.push(i); total++; } } page = rows; }
  page = page.map((i) => SR(T, i));
  return { total, p: page, tags: await tagsFor(S, page.map((r) => [r[0], r[1]])) };
}
// signing class (classPage and the class-table rows on coach cards)
async function cls(S, env, q) {
  const X = await idx(env), si = X.s.indexOf(q.get('s') || ''), y = int(q.get('y'), 0);
  if (si < 0 || !y) return { p: [], o: null };
  const T = await table(S, 'search'), yc = T.cols[1].a, sc = T.cols[3].a, L = [];
  let prev = false, next = false;
  for (let i = 0; i < T.n; i++) if (sc[i] === si) { if (yc[i] === y) L.push(i); else if (yc[i] === y - 1) prev = true; else if (yc[i] === y + 1) next = true; }
  if (!L.length) return { p: [], o: null };
  const o = { y, si, n: 0, dr: 0, r1: 0, tr: 0, pae: 0, st: [0, 0, 0, 0, 0, 0] };
  const p = L.map((i) => SR(T, i));
  for (const r of p) { o.n++; if (r[9]) o.dr++; if (r[9] === 1) o.r1++; if (r[8]) o.tr++; o.pae += r[10] || 0; o.st[Math.min(5, r[6] || 0)]++; }
  const by = await shardJSON(S, 'cls_by.json'), a = by[y] || [];
  let band = null;
  if (a.length >= 20) { const v = o.pae / o.n, f = a.filter((x) => x < v).length / a.length; band = f >= 0.75 ? 'top quarter' : f < 0.25 ? 'bottom quarter' : 'middle half'; }
  return { p, o, band, prev, next };
}
// recruiting map: one state's signees for a school or a coach's classes (heatState)
async function heat(S, env, q) {
  const X = await idx(env), T = await table(S, 'search'), st = q.get('st') || '', L = [];
  if (!st) bad('state');
  const sc = T.code(7, st), HC = T.cols[7].a, Y = T.num(1), SI = T.num(3), PK = T.num(5);
  if (sc >= 0 && q.get('ks') != null) {
    const ks = new Set(String(q.get('ks')).split(',').slice(0, 60));
    for (let i = 0; i < T.n; i++) if (HC[i] === sc && ks.has(Y[i] + '|' + X.s[SI[i]])) L.push(i);
  } else if (sc >= 0) {
    const si = X.s.indexOf(q.get('s') || ''), recent = q.get('recent') === '5';
    for (let i = 0; i < T.n; i++) if (SI[i] === si && HC[i] === sc && (!recent || Y[i] >= 2022)) L.push(i);
  }
  L.sort((a, b) => (PK[a] || 9999) - (PK[b] || 9999) || Y[b] - Y[a]);
  return { n: L.length, dr: L.filter((i) => T.get(9, i)).length, p: L.slice(0, 80).map((i) => SR(T, i)) };
}
// one player's card (showPlayer): his record if he has one, else his Find-a-Program row
async function player(S, env, q) {
  const n = q.get('n') || '', y = int(q.get('y'), 0), g = q.get('g') || '', X = await shardJSON(S, `pn/${nameBucket(n, B)}.json`), e = X[n + '|' + y];
  if (!e) return { ic: null, t: null, f: null, tags: {} };
  const ix = (await idx(env)).g, si = e.s.find((r) => !g || ix[r[0]] === g), ic = si ? si[1] : null;
  const pid = e.p.find((r) => !g || r[1] === g), t = pid ? (await records(S, [pid[0]]))[pid[0]] : null;
  let f = null;
  if (!t && (POSK.includes(g) || g === 'ATH') && e.f[g] != null) f = (await table(S, 'f_' + g)).row(e.f[g]);
  const tg = t ? [[t.n, t.y, t.sg]] : f ? [[f[0], f[1], f[6]]] : [];
  return { ic, t, f, tags: await tagsFor(S, tg) };
}

// ---------- Find a Program (finderGroups, drawFinder, pcCompareCohort, askPosition) ----------
const POSALL = [...POSK, 'ATH'];
async function finderSource(S, pos) {
  const list = pos ? [pos] : POSALL;
  if (!list.every((p) => POSALL.includes(p))) bad('pos');
  return Promise.all(list.map((p) => table(S, 'f_' + p)));
}
// columns (f/*.json rows): 0 name, 1 class, 2 stars, 4 state, 6 signing school, 7 last school, 8 points, 9 expected, 10 pick,
// 11 draft year, 12 round, 13 moves, 14 coach, 15 still in college. Filters read typed columns; rows are built only for output.
const KEYID = new Map(), KEYS = [];   // school name -> small integer, shared by every position table
const keyId = (k) => { let v = KEYID.get(k); if (v === undefined) { v = KEYS.length; KEYS.push(k); KEYID.set(k, v); } return v; };
function fprep(T) {
  if (T._f) return T._f;
  const gk = new Int32Array(T.n); for (let i = 0; i < T.n; i++) { const k = T.get(7, i); gk[i] = k ? keyId(k) : -1; }
  const m = T.cols[13], same = new Uint8Array(T.n), mv = new Uint8Array(T.n);
  for (let i = 0; i < T.n; i++) { same[i] = T.get(6, i) === T.get(7, i) ? 1 : 0; mv[i] = m.off[i + 1] - m.off[i] > 2 ? 1 : 0; }   // '[]' = no moves
  return (T._f = { gk, Y: T.num(1), ST: T.num(2), P8: T.num(8), E9: T.num(9), PK: T.num(10), DY: T.num(11), RD: T.num(12), CO: T.num(14), IC: T.num(15), same, mv });
}
function finderFilter(env, X, Ts, q) {   // finderGroups: rows0 = filters; rows = finished at the signing school
  const star = q.get('star') || '', state = q.get('state') || '', y0 = int(q.get('y0'), 2002), y1 = int(q.get('y1'), 2023), fcs = q.get('fcs') === '1', coach = q.get('coach') === '1';
  const fbs = new Set([...X.fbs, 'Army', 'Navy', 'Air Force']), total = Ts.reduce((a, T) => a + T.n, 0), st = new Uint8Array(total), si = new Int32Array(total);
  let n0 = 0, len = 0;
  for (let t = 0; t < Ts.length; t++) {
    const T = Ts[t];
    const F = fprep(T), lastDict = T.cols[7].dict, okLast = lastDict ? lastDict.map((v) => fbs.has(v)) : null, L7 = T.cols[7].a, S4 = T.cols[4], sc = state ? T.code(4, state) : -1;
    for (let i = 0; i < T.n; i++) {
      if ((star && F.ST[i] !== +star) || F.Y[i] < y0 || F.Y[i] > y1) continue;
      if (state && (S4.t === 'd' ? S4.a[i] !== sc : T.get(4, i) !== state)) continue;
      if (!fcs && !(okLast ? L7[i] !== 65535 && okLast[L7[i]] : fbs.has(T.get(7, i)))) continue;
      n0++; if (F.same[i]) { st[len] = t; si[len++] = i; }
    }
  }
  return { n0, sel: { Fs: Ts.map((T) => T._f), Ts, st, si, len }, coach };   // selected rows as (table, row) pairs in two typed arrays
}
const fIP = (F, i) => !!(F.IC[i] && !F.PK[i]);
function groups(X, sel, coach, want = null) {   // want: also collect that one group's rows (finderRows)
  const m = coach ? X.cn.length : KEYS.length, n = new Float64Array(m), d = new Float64Array(m), p = new Float64Array(m), e = new Float64Array(m), ge = new Float64Array(m), first = new Float64Array(m), order = [], rows = [];
  const wid = want == null ? -2 : coach ? X.cn.indexOf(want) : KEYID.has(want) ? KEYID.get(want) : -2;
  for (let j = 0; j < sel.len; j++) {
    const F = sel.Fs[sel.st[j]], i = sel.si[j], k = coach ? (F.CO[i] >= 0 ? F.CO[i] : -1) : F.gk[i]; if (k < 0 || (coach && !X.cn[k])) continue;
    if (!n[k]) order.push(k);
    n[k]++; if (F.DY[i]) d[k]++; if (F.E9[i] === F.E9[i] && !fIP(F, i)) { p[k] += F.P8[i] || 0; e[k] += F.E9[i]; ge[k]++; }   // || 0: a null in the page's sum counted as 0
    if (F.DY[i] && F.RD[i] === 1) first[k]++; if (k === wid) rows.push([sel.Ts[sel.st[j]], i]);
  }
  const g = new Map(order.map((k) => [coach ? X.cn[k] : KEYS[k], { n: n[k], d: d[k], p: p[k], e: e[k], ge: ge[k], first: first[k] }]));
  return { g, rows };
}
async function finder(S, env, q) {
  const X = await idx(env), Ts = await finderSource(S, q.get('pos') || '');
  const { n0, sel, coach } = finderFilter(env, X, Ts, q), { g } = groups(X, sel, coach);
  const progs = [...g].map(([k, a]) => ({ k, n: a.n, d: a.d, p: a.p, e: a.e, ge: a.ge, first: a.first, v: a.p - a.e, low: a.ge > 0 && a.e < EXP_MIN }));
  let dn = 0, mv = 0;
  for (let j = 0; j < sel.len; j++) { const F = sel.Fs[sel.st[j]], i = sel.si[j]; if (F.DY[i]) dn++; if (F.mv[i]) mv++; }
  const res = { n0, n: sel.len, nTr: n0 - sel.len, dn, mv, progs };
  if (!coach) {   // drawFinder: coaches who developed these players (top 5 / bottom 3)
    const cg = new Map();
    for (let j = 0; j < sel.len; j++) {
      const T = sel.Ts[sel.st[j]], F = sel.Fs[sel.st[j]], i = sel.si[j], c = F.CO[i]; if (!(F.E9[i] === F.E9[i]) || fIP(F, i) || !(c >= 0)) continue;
      let a = cg.get(c); if (!a) cg.set(c, a = { n: 0, d: 0, p: 0, e: 0, best: null, bp: 0 });
      a.n++; if (F.DY[i]) { a.d++; if (!a.best || F.PK[i] < a.bp) { a.best = [T, i]; a.bp = F.PK[i]; } } a.p += F.P8[i] || 0; a.e += F.E9[i];
    }
    const L = [...cg].sort((x, y) => x[0] - y[0]).filter(([, a]) => a.n >= 2).map(([k, a]) => ({ k: X.cn[+k], n: a.n, d: a.d, v: a.p - a.e, best: a.best ? [a.best[0].get(0, a.best[1]), a.best[0].get(10, a.best[1])] : null }));
    res.cg = { gd: L.slice().sort((a, b) => b.v - a.v).filter((x) => x.v > 0).slice(0, 5), bd: L.slice().sort((a, b) => a.v - b.v).filter((x) => x.v < 0).slice(0, 3), any: L.length > 0 };
  }
  return res;
}
const FINDER_SHOWN = [0, 1, 5, 6, 8, 9, 10, 11, 12, 13, 15];   // columns the player table shows (progRow); others go out as null
async function finderRows(S, env, q) {
  const X = await idx(env), Ts = await finderSource(S, q.get('pos') || '');
  const { sel, coach } = finderFilter(env, X, Ts, q), { rows } = groups(X, sel, coach, q.get('k') || '');
  const L = rows.sort(([T, i], [U, j]) => (T._f.PK[i] || 999) - (U._f.PK[j] || 999) || U._f.Y[j] - T._f.Y[i]);
  const page = L.slice(off(q.get('off')), off(q.get('off')) + cap(q.get('n'), MAXROWS)).map(([T, i]) => T.row(i).map((v, c) => (FINDER_SHOWN.includes(c) ? v : null)));
  return { total: L.length, p: page, tags: await tagsFor(S, page.map((r) => [r[0], r[1], r[6]])) };
}

// ---------- leaderboards by position (drawLB): per-program sums ----------
async function lb(S, q) {
  const p = q.get('pos') || '', st = q.get('star') || '';
  if (p && !POSK.includes(p)) bad('pos'); if (st && !'02345'.includes(st)) bad('star');
  const [T, P] = await Promise.all([table(S, 'lb'), shardJSON(S, 'lb_p.json')]);
  const gi = p ? POSK.indexOf(p) : -1, y0 = int(q.get('y0'), 2002) - 2002, y1 = int(q.get('y1'), 2023) - 2002, g = {};
  const c = T.cols.map((x) => x.a);   // all numeric columns: prog, position, stars, year, n, drafted, first round, points, expected
  for (let i = 0; i < T.n; i++) {
    if ((gi >= 0 && c[1][i] !== gi) || (st !== '' && c[2][i] !== +st) || c[3][i] < y0 || c[3][i] > y1) continue;
    const k = P[c[0][i]], a = g[k] || (g[k] = [0, 0, 0, 0, 0]); for (let j = 0; j < 5; j++) a[j] += c[4 + j][i];
  }
  return { g };
}

// ---------- JUCO and transfer finders (drawJ, drawTR) ----------
async function rowsOf(S, nm) {
  const m = await shardJSON(S, `${nm}/meta.json`);
  const parts = await Promise.all(Array.from({ length: m.parts }, (_, i) => shardJSON(S, `${nm}/r${i}.json`)));
  return { m, rows: [].concat(...parts) };
}
const best3 = (L) => L.slice().sort((x, y) => (y[4] - y[5]) - (x[4] - x[5])).slice(0, 3).map((r) => r[8]);
async function juco(S, q) {
  const { m, rows: R } = await rowsOf(S, 'juco'), lo = int(q.get('y0'), 2002), hi = int(q.get('y1'), 2023), jP = q.get('pos') || '', jS = q.get('star') || '', by = q.get('mode') === 'coaches' ? 1 : 0;
  const jok = (r) => !jS || r[11] === +jS, sel = (r) => r[0] >= lo && r[0] <= hi && (!jP || r[3] === jP) && jok(r);
  const g = new Map();
  for (const r of R) {
    if (!sel(r) || r[10] === 0) continue; if (!by && !r[9]) continue;
    const k = by ? m.C[r[2]] : m.S[r[1]]; if (!k) continue;
    let a = g.get(k); if (!a) g.set(k, a = [0, 0, 0, 0, 0, []]); a[0]++; a[1] += r[6]; a[2] += r[7]; a[3] += r[4]; a[4] += r[5]; if (r[8] >= 0) a[5].push(r);
  }
  const G = [...g].map(([k, a]) => [k, [...a.slice(0, 5), best3(a[5])]]);
  const res = { g: G, nJx: R.filter((r) => sel(r) && r[10] === 0).length };
  if (by) { res.cnow = {}; res.cst = {}; for (const [k] of G) { if (m.cnow[k]) res.cnow[k] = m.cnow[k]; if (m.cst[k]) res.cst[k] = m.cst[k]; } }
  return res;
}
async function tr(S, q) {
  const { m, rows: R } = await rowsOf(S, 'tr'), lo = int(q.get('y0'), 2021), hi = int(q.get('y1'), 2025), by = q.get('mode') === 'coaches' ? 1 : 0;
  const tP = q.get('pos') || '', tSt = q.get('star') || '', tFrom = q.get('from') || '';
  const rows = R.filter((r) => r[0] >= lo && r[0] <= hi && (!tP || r[3] === tP) && (tSt === '' || r[10] === +tSt) && (tFrom === '' || r[9] === +tFrom));
  const g = new Map();
  for (const r of rows) {
    if (!by && !r[12]) continue; const k = by ? m.C[r[2]] : m.S[r[1]]; if (!k) continue;
    let a = g.get(k); if (!a) g.set(k, a = [0, 0, 0, 0, 0, [], 0]); if (r[14]) { a[6]++; continue; }
    a[0]++; a[1] += r[6]; a[2] += r[7]; a[3] += r[4]; a[4] += r[5]; if (r[8] >= 0) a[5].push(r);
  }
  return { all: rows.length, dr: rows.reduce((s, r) => s + r[6], 0), up: rows.filter((r) => r[9] > r[13]).length, g: [...g].map(([k, a]) => [k, [...a.slice(0, 5), best3(a[5]), a[6]]]) };
}

// ---------- current players (drawPL, predCard) ----------
async function predRows(S, c) {
  const m = await shardJSON(S, 'pred/meta.json'); if (!m.n[c]) return [];
  return [].concat(...(await Promise.all(Array.from({ length: m.n[c] }, (_, i) => shardJSON(S, `pred/${c}_${i}.json`)))));
}
async function pred(S, q) {
  const R = await predRows(S, String(int(q.get('c'), 2026))), G = (await shardJSON(S, 'pred/meta.json')).g, qq = (q.get('q') || '').trim().toLowerCase(), sq2 = (q.get('sch') || '').trim().toLowerCase();
  const pos = q.get('pos') || '', sub = q.get('sub') || '', star = q.get('star') ?? '', tagc = q.get('tag') || '';
  const rows = R.filter((r) => (!sq2 || r[7].toLowerCase().includes(sq2) || r[8].toLowerCase().includes(sq2)) && (!pos || G[r[2]] === pos) && (!sub || r[11] === sub) && (star === '' || (r[3] || 0) === +star) &&
    (!tagc || (r[16] && r[16][0].includes(tagc))) && (!qq || r[0].toLowerCase().includes(qq))).sort((a, b) => b[4] - a[4] || b[3] - a[3] || a[0].localeCompare(b[0]));
  const page = rows.slice(off(q.get('off')), off(q.get('off')) + cap(q.get('n'), 25));
  const tags = {}; for (const r of page) if (r[16]) tags[r[15]] = r[16];
  // shown in the list: name, class, position, stars, rating, schools, path, sub-position; the card has the rest (predcard)
  return { total: rows.length, p: page.map((r) => [r[0], r[1], r[2], r[3], r[4], null, null, r[7], r[8], r[9], r[10], r[11], null, null, r[14]]), tags };
}
async function predCard(S, q) {
  const R = await predRows(S, String(int(q.get('c'), 2026))), i = int(q.get('i'), -1), r = R.find((x) => x[14] === i);
  if (!r) return { r: null, tags: {} };
  return { r: r.slice(0, 15), tags: r[16] ? { [r[15]]: r[16] } : {} };
}

// ---------- small per-key lists ----------
const slug27 = (n) => n.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
async function r27(S, q) { try { return { t: await shardJSON(S, `r27/${slug27(q.get('t') || '')}.json`) }; } catch { return { t: null }; } }
async function dp4(S, q) { const D = await shardJSON(S, 'dp4.json'); return { p: D.rows[q.get('s') || ''] || [] }; }
async function cp(S, q) {
  const k = slug27(q.get('c') || ''), g = q.get('g') || '';
  if (!k) bad('coach');
  try { const d = await shardJSON(S, `cp/${k}.json`); return { p: d[g] || [] }; } catch { return { p: null }; }
}
async function nflLists(S) { const L = await shardJSON(S, 'nfl/lists.json'); return { best: L.best, steals: L.steals }; }
async function nflPicks(S) { const parts = []; for (let i = 0; ; i++) { try { parts.push(await shardJSON(S, `nfl/picks${i}.json`)); } catch { break; } } return [].concat(...parts); }
async function nflSchools(S, q) {   // drawNL: per-school sums over the chosen draft years
  const picks = await nflPicks(S), y0 = int(q.get('y0'), 2003), y1 = int(q.get('y1'), 2026), ag = {};
  for (const r of picks) {
    if (r[1] < y0 || r[1] > y1) continue;
    const a = ag[r[0]] || (ag[r[0]] = { n: 0, ovs: 0, ovn: 0, sea: 0, sn: 0, s5: 0, pb: 0, ap: 0, act: 0, np: 0 });
    a.n++; if (r[1] <= 2023) { a.ovs += r[2]; a.ovn++; } if (r[1] <= 2016) { a.sea += r[3]; a.sn++; if (r[3] >= 5) a.s5++; } a.pb += r[4]; a.ap += r[5]; a.act += r[6]; a.np += r[7];
  }
  const min = y1 - y0 + 1 < 6 ? 8 : 15;
  for (const k of Object.keys(ag)) if (ag[k].n < min) delete ag[k];
  return { ag };
}
async function nflSchool(S, q) { const D = await shardJSON(S, 'nfl/sch.json'); return { s: D[q.get('k') || ''] || null }; }
async function switches(S, q) {   // switches(): filter, newest first, one page
  const L = await shardJSON(S, 'studies/sw.json'), swP = q.get('p') || '', swF = q.get('f') || '', swT = q.get('t') || '', swQ = (q.get('q') || '').trim().toLowerCase();
  const rows = L.filter((r) => (!swP || r[4] + '→' + r[6] === swP) && (!swF || r[4] === swF) && (!swT || r[6] === swT) && (!swQ || (r[0] + ' ' + r[10]).toLowerCase().includes(swQ))).slice().reverse();
  return { total: rows.length, p: rows.slice(off(q.get('off')), off(q.get('off')) + cap(q.get('n'), MAXROWS)) };
}

export const ROUTES = {
  '/api/players': (S, e, q) => players(S, q), '/api/wall': (S, e, q) => wall(S, q), '/api/search': (S, e, q) => search(S, q),
  '/api/plist': (S, e, q) => plist(S, q), '/api/class': cls, '/api/heat': heat, '/api/player': player,
  '/api/finder': finder, '/api/finder/rows': finderRows, '/api/lb': (S, e, q) => lb(S, q), '/api/juco': (S, e, q) => juco(S, q),
  '/api/tr': (S, e, q) => tr(S, q), '/api/pred': (S, e, q) => pred(S, q), '/api/predcard': (S, e, q) => predCard(S, q),
  '/api/r27': (S, e, q) => r27(S, q), '/api/dp4': (S, e, q) => dp4(S, q), '/api/cp': (S, e, q) => cp(S, q),
  '/api/nfl': (S) => nflLists(S), '/api/nfl/schools': (S, e, q) => nflSchools(S, q), '/api/nfl/school': (S, e, q) => nflSchool(S, q),
  '/api/sw': (S, e, q) => switches(S, q),
};
