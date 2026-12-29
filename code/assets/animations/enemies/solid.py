"""Pemeriksa tembus cepat tanpa Blender untuk badan balok (Drowned & Pirate) + penyelaras pose.
   depth(e, W, G, GL) -> {pasangan: kedalaman (satuan rig)}: titik senjata & lengan terhadap kotak badan.  > TOL = tembus yang terlihat
   refine(e, POSES)   -> tangan, siku, dan arah senjata digeser sedikit supaya sampai & tidak menembus; badan, kaki, kepala tetap seperti yang ditulis.
                         Hasilnya disimpan di fits/<e>.json dan dipakai lagi selama posenya tidak diubah."""
import hashlib, json, os, subprocess, sys, tempfile
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np
from scipy.optimize import minimize
import kit
from kit import A, ENEMIES, HERE, MODELS, P, solve
TOL = .16; ARMS = .24   # ARMS = lengan balok bersinggungan dengan badan / lengan sendiri: baru terlihat di atas ini
GEO = os.path.normpath(f'{HERE}/../../../build/enemy_geo'); _c = {}
DUMP = """import bpy, json, sys
a = json.loads(sys.argv[-1]); k = a['k']; bpy.ops.wm.open_mainfile(filepath=a['f']); o = {}
for m in bpy.context.scene.objects:
    if m.type == 'MESH' and m.name.startswith('Wpn_') and 'Glow' not in m.name:
        V = [(v.co.x / k, v.co.z / k, -v.co.y / k) for v in m.data.vertices]; Q = set()
        for e in m.data.edges:
            p, q = (V[i] for i in e.vertices); n = max(1, int(sum((x - y) ** 2 for x, y in zip(p, q)) ** .5 / .12))
            for i in range(n + 1): Q.add(tuple(round((x + (y - x) * i / n) / .06) * .06 for x, y in zip(p, q)))
        o[m.name] = [list(map(float, q)) for q in Q]
json.dump(o, open(a['o'], 'w'))"""
def geometry(e):
    b, w = ENEMIES[e]; f = f'{GEO}/{b}.json'; src = f'{MODELS}/{b}.blend'
    if b not in _c:
        if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(src):
            os.makedirs(GEO, exist_ok=True); s = tempfile.mktemp('.py'); open(s, 'w').write(DUMP)
            subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', '--background', '--python-exit-code', '1', '--python', s, '--', json.dumps(dict(f=src, o=f, k=json.load(open(f'{MODELS}/{b}.json'))['k']))], check=True, capture_output=True); os.remove(s)
        _c[b] = {n: np.array(p) for n, p in json.load(open(f)).items()}
    return _c[b]['Wpn_' + w], _c[b].get(f'Wpn_{w}_Off')
BRIM = dict(Pirate_d3=(1.0, 4.98, 5.25), Pirate_d4=(1.35, 5.1, 5.5))   # pinggiran topi: (setengah lebar, bawah, atas)
COAT = dict(Drowned_d2=(1.15, 1.35, .74), Drowned_d3=(1.0, 1.0, .72), Drowned_d4=(1.4, .85, .82), Pirate_d3=(1.2, .95, .72), Pirate_d4=(1.36, .75, .82))   # rok & mantel kaku: (setengah lebar, bawah, setengah tebal)
def boxes(b):   # bagian -> [(bawah, atas)] di letak netral
    x = kit.SHX; a = (x - 1.0 * x / 1.49) ; w = x / 1.49; h = .46 * w; hx = kit.J['RightUpperLeg'][2][0]; o = {}
    o['UpperTorso'] = [((-1. * w, 2.5, -.52), (1. * w, 4.1, .52))]; o['Head'] = [((-.72, 4.06, -.6), (.72, 5.22, .62))] + ([((-BRIM[b][0], BRIM[b][1], -BRIM[b][0]), (BRIM[b][0], BRIM[b][2], BRIM[b][0]))] if b in BRIM else [])
    c = COAT.get(b, (1. * w, 1.95, .52)); o['LowerTorso'] = [((-c[0], c[1], -c[2]), (c[0], 2.5, c[2]))]
    for s, q in (('Right', 1), ('Left', -1)):
        for n, lo, hi, m, r in (('UpperArm', 3.16, 4., x, h), ('LowerArm', 2.35, 3.16, x, h), ('Hand', 2., 2.34, x, h), ('UpperLeg', 1.14, 2., hx, h), ('LowerLeg', 0., 1.14, hx, h)): o[s + n] = [((q * m - r, lo, -r), (q * m + r, hi, r))]
    return o
def grid(lo, hi, n=4): return np.array([(x, y, z) for x in np.linspace(lo[0], hi[0], n) for y in np.linspace(lo[1], hi[1], n) for z in np.linspace(lo[2], hi[2], n)])
def inside(p, bs):   # kedalaman terdalam titik-titik p di kotak-kotak bs
    return max(float(np.minimum(p - A(*lo), A(*hi) - p).min(1).max()) for lo, hi in bs)
def few(p, n=170): return p if p is None or len(p) <= n else p[np.random.default_rng(1).permutation(len(p))[:n]]
def depth(e, W, G, GL, fast=False):   # fast = sebagian titik senjata saja (saat menyelaraskan)
    b = ENEMIES[e][0]; key = b + '#box'
    if key not in _c: B = boxes(b); _c[key] = B, {n: grid(*B[n][0]) for n in B if 'Arm' in n or 'Hand' in n}
    B, pts = _c[key]; k2 = f'{e}#{fast}'
    if k2 not in _c: _c[k2] = [few(q) if fast else q for q in geometry(e)]
    main, offs = _c[k2]; o = {}; inv = {n: np.linalg.inv(W[n]) for n in B}; to = lambda M, p: p @ M[:3, :3].T + M[:3, 3]
    def test(tag, p, n):
        v = inside(to(inv[n], p), B[n])
        if v > 0: o[f'{tag}>{n}'] = max(o.get(f'{tag}>{n}', 0), v)
    for tag, p, M, own in (('senjata', main, G, 'Right'), ('senjata kiri', offs, GL, 'Left')):
        if p is None: continue
        q = to(M, p); hands = [to(W[s + 'Hand'], A((s == 'Right') * 2 * kit.SHX - kit.SHX, kit.GRIPY, 0)) for s in ('Right', 'Left')]
        far = q[np.min([np.linalg.norm(q - h, axis=1) for h in hands], 0) > .8]
        for n in B:
            if 'Hand' not in n: test(tag, far if 'Arm' in n else q, n)
    if offs is not None:   # senjata kanan & kiri saling silang tidak diperiksa; tangan lawan ya
        test('senjata', to(G, main), 'LeftHand'); test('senjata kiri', to(GL, offs), 'RightHand')
    for s in ('Right', 'Left'):
        for a in ('LowerArm', 'Hand'):
            for n in ('UpperTorso', 'Head', 'LowerTorso'): test(s + a, to(W[s + a], pts[s + a]), n)
    test('RightHand', to(W['RightHand'], pts['RightHand']), 'LeftLowerArm'); test('LeftHand', to(W['LeftHand'], pts['LeftHand']), 'RightLowerArm')
    low = min(float(to(M, p)[:, 1].min()) for M, p in ((G, main), (GL, offs)) if p is not None); o.update({'senjata di bawah tanah': -low} if low < 0 else {}); return o
def bad(e, W, G, GL): return [f'{k} {v:.2f}' for k, v in sorted(depth(e, W, G, GL).items(), key=lambda q: -q[1]) if v > (TOL if 'senjata' in k else ARMS)]
def fit(e, p):
    two = p['grip'] is not None; offs = geometry(e)[1] is not None; free = [('rh', 3, .5), ('rel', 3, .8), ('lel', 3, .8), ('d', 2, 5. if p['slam'] else 9.)] + ([('edge', 2, 8. if p['slam'] else 16.)] if p['edge'] else []) + ([] if two else [('lh', 3, .4)]) + ([('ld', 2, 9.)] if offs else []); x0 = []; span = []
    for c, n, s in free: x0 += list(p[c]); span += [s] * n
    turn = np.array([.12 if c in ('d', 'edge', 'ld') else 0 for c, n, _ in free for _ in range(n)] + [0] * two)
    if two: x0.append(p['grip']); span.append(.25)
    x0, span = np.array(x0, float), np.array(span)
    def build(u):
        x = x0 + u * span; q = dict(p); i = 0
        for c, n, _ in free: q[c] = tuple(float(v) for v in x[i:i + n]); i += n
        if two: q['grip'] = float(x[i])
        return q
    def cost(u):
        q = build(u); W, G, f = solve(q); c = .035 * float(u @ u) + turn @ (u * u) + .6 * float(np.maximum(np.abs(u) - 1, 0).sum())
        for s in ('Right', 'Left'):
            l = f[s]['lepas']; c += 1.2 * l * l + 30 * max(0, l - .5) ** 2 + 8 * max(0, l - .5) + (max(0, f[s]['pergelangan'] - (45 if p['calm'] else 65)) / 40) ** 2
            if p['calm']: c += (max(0, f[s]['siku'] - 48) / 12) ** 2
        for k, v in depth(e, W, G, kit.off(W), True).items(): c += 7 * max(0, v - .03) + 25 * max(0, v - .03) ** 2
        return c
    go = lambda s: minimize(cost, s, method='Powell', options=dict(maxiter=6, xtol=.03, ftol=.005)); best = go(np.zeros(len(x0)))
    if best.fun > .8: best = min(best, go(np.random.default_rng(3).normal(0, .5, len(x0))), key=lambda r: r.fun)   # masih buruk: coba dari titik lain
    q = build(best.x)
    return {c: tuple(round(float(v), 2 if c not in ('d', 'edge', 'ld') else 0) for v in q[c]) for c, _, _ in free} | ({'grip': round(q['grip'], 2)} if two else {})
def job(a): e, n, p = a; kit.use(e); return n, fit(e, p)
def refine(e, poses):
    f = f'{HERE}/fits/{e}.json'; old = json.load(open(f)) if os.path.exists(f) else {}; key = lambda p: hashlib.md5(json.dumps({c: v for c, v in p.items() if c != 'note'}, sort_keys=True).encode()).hexdigest()[:10]
    todo = [(e, n, p) for n, p in poses.items() if old.get(n, {}).get('key') != key(p)]
    if todo:
        geometry(e); from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(min(len(todo), int(os.environ.get('FIT', 10)))) as pool:
            for n, q in pool.map(job, todo): old[n] = dict(key=key(poses[n]), set=q)
        os.makedirs(f'{HERE}/fits', exist_ok=True); json.dump(old, open(f, 'w'), indent=1)
    return {n: P(p, **{c: tuple(v) if isinstance(v, list) else v for c, v in old[n]['set'].items()}) for n, p in poses.items()}
