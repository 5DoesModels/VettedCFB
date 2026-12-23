"""Move player-level data out of the public site files into encrypted shards that only the Worker reads (Dec. 23, 2026).

Usage: python3 engine/bootstrap/privatize.py SITE_DIR      (last step of build.sh, after seo_pages.py)

Why: CollegeFootballData.com's terms (section 5) bar publishing API data as a standalone dataset or bulk download, and the
recruiting ratings are 247Sports' product. Before this step every visitor could download whole player-level files, and the
repository on GitHub is public. Now:
  - public files keep aggregates only (counts, rates, grades, coach and program summaries);
  - player rows go to SITE/_private/ as small shards (each <= 150 KB), encrypted with AES-256-GCM. GitHub and the static
    file server only ever hold ciphertext; /_private/* answers 404 to the public (worker.js), and the Worker decrypts a
    shard with the DATA_KEY secret when an API call needs it.
Key: env VETTED_DATA_KEY or ~/vetted_data_key.txt (base64 of 32 bytes; never commit it). The same value is the Worker
secret DATA_KEY (Cloudflare dashboard) and DATA_KEY in .dev.vars for local `wrangler dev`.

Idempotent: shards are rebuilt from the full source files the build writes; on an already-privatized site (sources gone)
it does nothing. Encryption is deterministic per (path, content), so an unchanged shard is byte-identical between runs.
The module also exposes read_shard()/read_table() for the Python tests."""
import base64, hashlib, hmac, json, math, os, re, struct, sys, unicodedata

PART = 140_000           # binary table parts, bytes (limit 150 KB)
MAXJ = 150_000           # JSON shards, bytes
BUCKETS = 256            # player records and player tags are bucketed (one bucket ~7 KB)

# ---------- key and encryption ----------
def load_key():
    v = os.environ.get('VETTED_DATA_KEY')
    p = os.path.expanduser('~/vetted_data_key.txt')
    if not v and os.path.exists(p): v = open(p).read().strip()
    if not v: sys.exit('No data key: set VETTED_DATA_KEY or create ~/vetted_data_key.txt (base64 of 32 random bytes)')
    k = base64.b64decode(v)
    assert len(k) == 32, 'data key must be 32 bytes'
    return k

def _aes(key):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    return AESGCM(key)

def seal(key, rel, data):
    """nonce(12) + AES-GCM(data, aad=rel). Deterministic nonce: same path and content -> same bytes."""
    nonce = hmac.new(key, rel.encode() + b'\0' + hashlib.sha256(data).digest(), hashlib.sha256).digest()[:12]
    return nonce + _aes(key).encrypt(nonce, data, rel.encode())

def unseal(key, rel, blob):
    return _aes(key).decrypt(blob[:12], blob[12:], rel.encode())

# ---------- binary tables (see lib/store.mjs for the reader) ----------
# Column types: b bool|null (u8: 0,1,2=null) · h small int|null (i16, null=-2^15) · i int|null (i32, null=-2^31) · f number|null (f64, null=NaN)
#               d short string|null (u16 index into a dictionary, 65535=null) · s string (u32 offsets + utf-8)
#               j anything else (JSON text per value, u32 offsets + utf-8). Rows shorter than the widest get 'absent' (j).
NULL_I = -2**31
ABSENT = object()

def _col_type(vals):
    nn = [v for v in vals if v is not None]
    if any(v is ABSENT for v in vals): return 'j'
    if all(isinstance(v, bool) for v in nn): return 'b'
    if all(isinstance(v, int) and not isinstance(v, bool) and -32768 < v < 32768 for v in nn): return 'h'
    if all(isinstance(v, int) and not isinstance(v, bool) and NULL_I < v < 2**31 for v in nn): return 'i'
    if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in nn): return 'f'
    if all(isinstance(v, str) for v in nn):
        u = set(nn)
        if len(u) < 65535 and len(u) * 3 < len(vals): return 'd'
        if len(nn) == len(vals): return 's'
    return 'j'

def _pad8(b): return b + b'\0' * (-len(b) % 8)

def encode_table(rows):
    """rows: list of lists (as in the public JSON). Returns (header, payload bytes)."""
    w = max((len(r) for r in rows), default=0)
    cols, blocks, off = [], [], 0
    for c in range(w):
        vals = [r[c] if c < len(r) else ABSENT for r in rows]
        t = _col_type(vals); meta = {'t': t}
        if t == 'b': b = bytes(2 if v is None else int(v) for v in vals)
        elif t == 'h': b = struct.pack(f'<{len(vals)}h', *[-32768 if v is None else v for v in vals])
        elif t == 'i': b = struct.pack(f'<{len(vals)}i', *[NULL_I if v is None else v for v in vals])
        elif t == 'f': b = struct.pack(f'<{len(vals)}d', *[math.nan if v is None else float(v) for v in vals])
        elif t == 'd':
            dic = sorted({v for v in vals if v is not None}); ix = {v: i for i, v in enumerate(dic)}
            meta['dict'] = dic; b = struct.pack(f'<{len(vals)}H', *[65535 if v is None else ix[v] for v in vals])
        else:
            enc = [(v if t == 's' else ('' if v is ABSENT else json.dumps(v, ensure_ascii=False, separators=(',', ':')))).encode() for v in vals]
            if t == 'j': meta['absent'] = [i for i, v in enumerate(vals) if v is ABSENT] if any(v is ABSENT for v in vals) else []
            o = [0]
            for e in enc: o.append(o[-1] + len(e))
            ob = _pad8(struct.pack(f'<{len(o)}I', *o)); meta['so'] = off + len(ob)
            b = ob + b''.join(enc)
        b = _pad8(b); meta['o'] = off; meta['n'] = len(b); off += len(b); blocks.append(b); cols.append(meta)
    return {'n': len(rows), 'cols': cols}, b''.join(blocks)

def decode_table(h, payload):
    out = [[] for _ in range(h['n'])]; n = h['n']
    for meta in h['cols']:
        t, o = meta['t'], meta['o']
        if t == 'b': vals = [None if x == 2 else bool(x) for x in payload[o:o + n]]
        elif t == 'h': vals = [None if x == -32768 else x for x in struct.unpack_from(f'<{n}h', payload, o)]
        elif t == 'i': vals = [None if x == NULL_I else x for x in struct.unpack_from(f'<{n}i', payload, o)]
        elif t == 'f': vals = [None if x != x else (int(x) if x.is_integer() else x) for x in struct.unpack_from(f'<{n}d', payload, o)]
        elif t == 'd': vals = [None if x == 65535 else meta['dict'][x] for x in struct.unpack_from(f'<{n}H', payload, o)]
        else:
            offs = struct.unpack_from(f'<{n + 1}I', payload, o); so = meta['so']
            txt = [payload[so + offs[i]:so + offs[i + 1]].decode() for i in range(n)]
            vals = txt if t == 's' else [json.loads(x) if x else None for x in txt]
            for i in meta.get('absent', []): vals[i] = ABSENT
        for i, v in enumerate(vals):
            if v is not ABSENT: out[i].append(v)
    return out

# ---------- shared helpers (must match lib/store.mjs and site/index.html) ----------
def search_norm(x):
    """searchNorm() in index.html: NFD, drop U+0300-U+036F, lower, drop apostrophes, non-alphanumerics to one space."""
    s = unicodedata.normalize('NFD', str(x or ''))
    s = re.sub('[\u0300-\u036f]', '', s).lower().replace("'", '').replace('\u2019', '')
    return re.sub('[^a-z0-9]+', ' ', s).strip()

def name_bucket(name):
    """FNV-1a over UTF-16 code units, like nameBucket() in lib/store.mjs."""
    h = 2166136261
    b = name.encode('utf-16-le')
    for i in range(0, len(b), 2):
        h ^= b[i] | (b[i + 1] << 8); h = (h * 16777619) & 0xFFFFFFFF
    return h % BUCKETS

def slug(n): return re.sub(r'^-|-$', '', re.sub(r'[^a-z0-9]+', '-', n.lower()))

def dumps(o): return json.dumps(o, ensure_ascii=False, separators=(',', ':'))

# ---------- reading back (tests) ----------
def read_shard(site, rel, key=None):
    key = key or load_key()
    return unseal(key, rel, open(os.path.join(site, '_private', rel), 'rb').read())

def read_json(site, rel, key=None): return json.loads(read_shard(site, rel, key))

def read_names(site, key=None):
    key = key or load_key(); m = read_json(site, 'names/meta.json', key)
    return set('\n'.join(read_shard(site, f'names/{i}.txt', key).decode() for i in range(m['parts'])).split('\n'))

def read_table(site, name, key=None):
    key = key or load_key()
    h = read_json(site, f't/{name}/h.json', key)
    payload = b''.join(read_shard(site, f't/{name}/b{i}.bin', key) for i in range(h['parts']))
    return decode_table(h, payload)

# ---------- the build step ----------
# drawPlayers() sort comparators, verbatim (index.html); JS sort is stable, so a filtered subset keeps this order
ORDER_JS = r'''let d='';process.stdin.on('data',c=>d+=c).on('end',()=>{const P=JSON.parse(d),ix=P.map((_,i)=>i);
const dev=ix.slice().sort((x,y)=>{const a=P[x],b=P[y];return (b[10]??-999)-(a[10]??-999)||(a[5]||9999)-(b[5]||9999)});
const nw=ix.slice().sort((x,y)=>{const a=P[x],b=P[y];return b[1]-a[1]||(a[5]||9999)-(b[5]||9999)});
const pick=ix.slice().sort((x,y)=>{const a=P[x],b=P[y];return (a[5]||9999)-(b[5]||9999)||b[1]-a[1]||a[0].localeCompare(b[0],'en-US')});   // the browser's default (en-US) collation
process.stdout.write(JSON.stringify({dev,new:nw,pick}))})'''

SOURCES = ['search.json', 'players.json', 'tags.json', 'pred.json', 'tr.json', 'juco.json', 'lb.json', 'dp4.json',
           'roster27.json', 'nfl.json', 'studies.json', 'talent26.json', 'playoff.json']

def main(site):
    key = load_key()
    priv = os.path.join(site, '_private')
    full = [f for f in ['search.json', 'players.json'] if os.path.exists(os.path.join(site, f))]
    if not full:
        if os.path.isdir(priv): print('privatize: already private (no source files), nothing to do'); return
        sys.exit('privatize: neither source files nor _private/ found')
    written = set()

    def put(rel, data):
        if isinstance(data, (dict, list)): data = dumps(data).encode()
        if len(data) > 150_000: raise SystemExit(f'shard too big: {rel} {len(data)} bytes')
        p = os.path.join(priv, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        blob = seal(key, rel, data)
        if not (os.path.exists(p) and open(p, 'rb').read() == blob): open(p, 'wb').write(blob)
        written.add(rel)

    def put_table(name, rows):
        h, payload = encode_table(rows)
        assert decode_table(h, payload) == rows, f'table round trip failed: {name}'
        parts = [payload[i:i + PART] for i in range(0, len(payload), PART)] or [b'']
        h['parts'] = len(parts)
        for i, b in enumerate(parts): put(f't/{name}/b{i}.bin', b)
        put(f't/{name}/h.json', h)
        return h

    def put_split(prefix, rows, extra=None):
        """JSON row list split into shards <= MAXJ; returns the shard count."""
        shards, cur, size = [], [], 2
        for r in rows:
            s = len(dumps(r).encode()) + 1
            if cur and size + s > MAXJ - 2000: shards.append(cur); cur, size = [], 2
            cur.append(r); size += s
        shards.append(cur)
        for i, sh in enumerate(shards): put(f'{prefix}{i}.json', sh)
        return len(shards)

    J = lambda f: json.load(open(os.path.join(site, f)))
    public = {}

    # 1. signee index (search.json) -> binary table; public idx.json keeps the school and position lists only
    S = J('search.json')
    # the players list's three sort orders, computed once here with the page's own comparators (node: localeCompare), so the
    # Worker walks a presorted order instead of sorting 78,000 rows per request (table search_ord: row index at each position)
    import subprocess
    orders = json.loads(subprocess.run(['node', '-e', ORDER_JS], input=dumps(S['p']), capture_output=True, text=True, check=True).stdout)
    put_table('search', [r + [search_norm(r[0])] for r in S['p']])
    put_table('search_ord', [[orders['dev'][i], orders['new'][i], orders['pick'][i]] for i in range(len(S['p']))])   # only the players list needs these
    names = {r[0] for r in S['p']}

    # 2. player records (players.json) -> 256 buckets by id; wall pool (home card wall) as an ordered id list
    P = J('players.json')
    bk = [dict() for _ in range(BUCKETS)]
    for k, t in P.items(): bk[int(k) % BUCKETS][k] = t
    for i, b in enumerate(bk): put(f'pl/{i}.json', b)
    pool = [k for k, t in sorted(P.items(), key=lambda kv: int(kv[0])) if t.get('dy') and (t.get('pts') or 0) >= 50 and (t.get('pae') or 0) >= 30]
    put('wall.json', pool)   # same order as Object.values() in the page: numeric ids ascending
    names |= {t['n'] for t in P.values()}
    D = J('data.json')
    public['idx.json'] = {'v': 1, 's': S['s'], 'g': S['g'], 'wn': len(pool), 'cn': D['cn'], 'fbs': D.get('fbs') or [p['name'] for p in D['progs']]}

    # signing-class report cards: each year's FBS class development values (sorted), for the band (clsIndex in index.html)
    fbs = set(D.get('fbs') or []); m = {}
    for r in S['p']:
        o = m.setdefault((r[1], r[3]), [0, 0.0])
        o[0] += 1; o[1] += r[10] or 0
    by = {}
    for (y, si), (n, pae) in m.items():
        if S['s'][si] in fbs and n >= 10: by.setdefault(str(y), []).append(pae / n)
    put('cls_by.json', {y: sorted(a) for y, a in by.items()})

    # name index: 'name|year' -> search-row (position, still-in-college) list, player-record ids, first Find-a-Program row
    nx = [dict() for _ in range(BUCKETS)]
    def nxe(n, y): return nx[name_bucket(n)].setdefault(f'{n}|{y}', {'s': [], 'p': [], 'f': {}})
    for r in S['p']: nxe(r[0], r[1])['s'].append([r[2], 1 if r[11] else 0])
    for k in sorted(P, key=int): nxe(P[k]['n'], P[k]['y'])['p'].append([int(k), P[k]['g']])

    # 3. player tags (tags.json p) -> buckets by name; group facts stay public
    T = J('tags.json')
    tb = [dict() for _ in range(BUCKETS)]
    for k, e in T['p'].items(): tb[name_bucket(k.split('|')[0])][k] = e
    for i, b in enumerate(tb): put(f'tg/{i}.json', b)
    public['tags.json'] = {k: v for k, v in T.items() if k != 'p'}

    def tag_key(n, y, s=None):
        return f'{n}|{y}|{s}' if s and f'{n}|{y}|{s}' in T['p'] else f'{n}|{y}'

    # 4. Find a Program position files (f/*.json) -> one binary table per position
    fdir = os.path.join(site, 'f')
    for f in sorted(os.listdir(fdir)):
        rows = json.load(open(os.path.join(fdir, f)))
        put_table('f_' + f[:-5], rows); names |= {r[0] for r in rows}
        for i, r in enumerate(rows): nxe(r[0], r[1])['f'].setdefault(f[:-5], i)
    for i, b in enumerate(nx): put(f'pn/{i}.json', b)

    # 5. coach position player lists (cp/*.json) -> same files, private
    cdir = os.path.join(site, 'cp')
    for f in sorted(os.listdir(cdir)):
        put('cp/' + f, open(os.path.join(cdir, f), 'rb').read())

    # 6. leaderboards (lb.json): cells per program, position, stars and class year (no names) -> binary table, so the
    #    Worker sums them in file order exactly as the page did
    LB = J('lb.json'); put_table('lb', LB['rows']); put('lb_p.json', LB['p'])

    # 7. JUCO and transfer finder rows (pseudonymous player rows with stars) -> split shards + meta
    for nm in ['juco', 'tr']:
        X = J(f'{nm}.json')
        meta = {k: v for k, v in X.items() if k != 'rows'}
        meta['parts'] = put_split(f'{nm}/r', X['rows'])
        put(f'{nm}/meta.json', meta)

    # 8. current players (pred.json rows) -> shards per class year; each row gets [global index, tag key, tag entry]
    PR = J('pred.json'); byc = {}
    for i, r in enumerate(PR['rows']):
        k = tag_key(r[0], r[1], r[7]); byc.setdefault(r[1], []).append(r + [i, k, T['p'].get(k)])
        names.add(r[0])
    pmeta = {str(y): put_split(f'pred/{y}_', rows) for y, rows in byc.items()}
    put('pred/meta.json', {'n': pmeta, 'g': PR['g']})
    public['pred.json'] = {k: v for k, v in PR.items() if k != 'rows'}

    # 9. 2027 roster lists -> one shard per team; public keeps counts (and the rated / star-rated counts the list needs)
    R = J('roster27.json'); pub = dict(R); pub['teams'] = {}
    if 'c' not in next(iter(R['teams'].values())):   # held snapshot the build doesn't rewrite: lists from the last run
        for t, o in R['teams'].items(): o.update(read_json(site, f'r27/{slug(t)}.json', key)); [o.pop(k, None) for k in ('q', 'ln', 'pc')]
    LISTS = [k for k, v in next(iter(R['teams'].values())).items() if isinstance(v, list)]
    G11 = ['QB', 'RB', 'WR', 'TE', 'OL', 'DL', 'EDGE', 'LB', 'DB', 'ATH', 'ST']
    for t, o in R['teams'].items():
        put(f'r27/{slug(t)}.json', {k: o[k] for k in LISTS})
        q = {k: v for k, v in o.items() if k not in LISTS}
        q['q'] = [sum(1 for r in o['c'] if (r[3] or 0) > 0), sum(1 for r in o['c'] if (r[2] or 0) > 0)]
        q['ln'] = {k: len(o[k]) for k in LISTS}
        q['pc'] = {k: {g: sum(1 for r in o[k] if r[1] == g) for g in G11} for k in LISTS}
        pub['teams'][t] = q
        names |= {r[0] for k in LISTS for r in o[k] if r and isinstance(r[0], str)}
    public['roster27.json'] = pub

    # 10. Developed-for-the-Power-4 player lists
    put('dp4.json', J('dp4.json'))

    # 11. NFL careers: per-pick rows and named career lists move; school and round aggregates stay public
    N = J('nfl.json')
    put_split('nfl/picks', N['picks'])
    put('nfl/lists.json', {'best': N['best'], 'steals': N['steals'], 'lng': N['lng']})
    names |= {x[0] for k in ('best', 'steals', 'lng') for x in N[k]}
    put('nfl/sch.json', {s['k']: {k: s[k] for k in ('top', 'steal', 'bust')} for s in N['sch']})
    pn = {k: v for k, v in N.items() if k not in ('picks', 'best', 'steals', 'lng')}
    pn['sch'] = [{k: v for k, v in s.items() if k not in ('top', 'steal', 'bust')} for s in N['sch']]
    public['nfl.json'] = pn

    # 12. research: position switches list (387 named picks with recruiting stars) moves; the rest stays
    ST = J('studies.json')
    if 'sw' not in ST: ST['sw'] = read_json(site, 'studies/sw.json', key); ST.pop('swn', None); ST.pop('swg', None)
    put('studies/sw.json', ST['sw'])
    GP = ['QB', 'RB', 'WR', 'TE', 'OL', 'DL', 'EDGE', 'LB', 'DB']
    public['studies.json'] = {**{k: v for k, v in ST.items() if k != 'sw'}, 'swn': len(ST['sw']),
                              'swg': [g for g in GP if any(r[4] == g or r[6] == g for r in ST['sw'])]}

    # 13. fields no page displays: transfer lists on the talent page, drafted-player lists in the playoff file
    TL = J('talent26.json'); TL['rows'] = [{k: v for k, v in r.items() if k != 'top'} for r in TL['rows']]
    public['talent26.json'] = TL
    PO = J('playoff.json')
    for k in ('field', 'hist'): PO[k] = [{a: b for a, b in r.items() if a != 'drl'} for r in PO[k]]
    public['playoff.json'] = PO

    # names list for tests/exposure_check.py (private, encrypted like the rest)
    nl = sorted(n for n in names if isinstance(n, str)); chunk = 9000
    for i in range(0, len(nl), chunk): put(f'names/{i // chunk}.txt', '\n'.join(nl[i:i + chunk]).encode())
    put('names/meta.json', {'parts': -(-len(nl) // chunk)})

    # write the public versions, remove the player-level public files
    for f, o in public.items(): json.dump(o, open(os.path.join(site, f), 'w'), separators=(',', ':'), ensure_ascii=False)
    for f in ['search.json', 'players.json', 'tr.json', 'juco.json', 'lb.json', 'dp4.json']:
        os.remove(os.path.join(site, f))
    for d in ['f', 'cp']:
        for f in os.listdir(os.path.join(site, d)): os.remove(os.path.join(site, d, f))
        os.rmdir(os.path.join(site, d))
    # stale shards from an earlier run
    for root, _, files in os.walk(priv):
        for f in files:
            rel = os.path.relpath(os.path.join(root, f), priv).replace(os.sep, '/')
            if rel not in written: os.remove(os.path.join(root, f))
    sizes = [os.path.getsize(os.path.join(priv, r)) for r in written]
    print(f'privatize: {len(written)} private shards, largest {max(sizes):,} bytes, total {sum(sizes):,} bytes')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'site')
