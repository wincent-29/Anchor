# Perapi permukaan bertumpuk: tiap potongan (papan, balok, besi) yang berjarak < GAP dari permukaan searah digeser sedikit sampai lolos zfight.py.
# Yang digeser selalu potongan yang lebih kecil, searah normal, paling jauh LIMIT stud. exec setelah zfight.py, lalu settle(objek).
import time
LIMIT = .55; T0 = time.time()
def settle(objs, rounds=14, fixed=()):
    info = {}; hot = None; still = {}; keep = None   # keep = (jumlah tumpukan, letak titik) terbaik
    for o in objs:   # potongan = pulau mesh yang tersambung
        me = o.data; par = list(range(len(me.vertices)))
        def fd(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        for e in me.edges: par[fd(e.vertices[0])] = fd(e.vertices[1])
        at = {}
        for v in me.vertices: q = tuple(round(c, 3) for c in v.co); par[fd(v.index)] = fd(at.setdefault(q, v.index))   # muka satu benda yang tidak berbagi titik tetap bergerak bersama
        G = defaultdict(list)
        for v in me.vertices: G[fd(v.index)].append(v.index)
        size = {}; span = {}; cnt = Counter()   # lembaran terbuka (lambung, lantai) tidak digeser karena sambungannya akan menganga
        weld = [at[tuple(round(c, 3) for c in v.co)] for v in me.vertices]
        for p in me.polygons:
            L = [weld[i] for i in p.vertices]
            for a, b in zip(L, L[1:] + L[:1]):
                if a != b: cnt[min(a, b), max(a, b)] += 1
        for r, L in G.items():
            C = [me.vertices[i].co for i in L]; span[r] = max(max(c[a] for c in C) - min(c[a] for c in C) for a in range(3)); size[r] = math.prod(max(max(c[a] for c in C) - min(c[a] for c in C), .05) for a in range(3))
        faces = Counter(fd(p.vertices[0]) for p in me.polygons)   # papan yang sisi bawahnya dibuang (<= 6 muka) tetap boleh bergeser
        still[o.name] = {q for q in {fd(a) for (a, b), n in cnt.items() if n % 2} if span[q] > 7 and faces[q] > 6}
        info[o.name] = (o, [fd(p.vertices[0]) for p in me.polygons], G, size, defaultdict(Vector))
    for turn in range(rounds):
        R = zfind(objs + list(fixed), hot=hot); print('RAPI', turn, len(R), f'{time.time() - T0:.0f} dtk', flush=True)
        if keep is None or len(R) <= keep[0]: keep = (len(R), {o.name: [v.co.copy() for v in o.data.vertices] for o in objs})
        if not R: break
        best, wait = (len(R), 0) if turn == 0 or len(R) < best else (best, wait + 1)
        if wait > 2: break   # tidak ada kemajuan: sisanya perlu diperbaiki di modelnya
        trees = {}; want = {}; stuck = 0; hot = []
        def tree(n):
            if n not in trees: me = info[n][0].data; trees[n] = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
            return trees[n]
        for a, b, dist, area, p, n in R:
            top = p - n * .004; hit = []
            for name in {a, b}:
                if name not in info: continue
                o, comp, G, size, moved = info[name]
                for loc, nr, i, d in tree(name).find_nearest_range(top - n * dist * .5, .16):
                    h = (loc - top).dot(n)
                    if nr.dot(n) > .985 and ((loc - top) - n * h).length < .03 and -.102 < h < .01: hit.append((h, name, comp[i], size[comp[i]]))
            C = {}
            for h, name, c, s in hit: C[name, c] = max(h, C.get((name, c), (-9,))[0]), s
            if not C: continue
            O = sorted(C.items(), key=lambda q: q[1][1])
            if wait and len(O) > 1: O = O[1:] + O[:1]   # macet: coba geser potongan yang satunya
            if len(O) < 2 and not any(q in {a, b} and q not in info for q in (a, b)): stuck += 1; continue
            for key, (h, s) in O:
                name, c = key
                if c in still[name]: continue
                sign = 1 if h >= max(q[1][0] for q in O) - 1e-4 and not all(abs(q[1][0] - h) < 1e-4 for q in O) or (len(O) > 1 and all(abs(q[1][0] - h) < 1e-4 for q in O)) else -1
                m = n * sign * (.104 - min(dist, .1) + .002)
                if (info[name][4][c] + m).length > LIMIT * (1.5 if wait else 1): continue
                if key not in want or want[key].length < m.length: want[key] = m
                break
        for (name, c), m in want.items():
            o, comp, G, size, moved = info[name]; moved[c] += m
            for i in G[c]: o.data.vertices[i].co += m
            C = [o.data.vertices[i].co for i in G[c]]; hot.append(([min(q[a] for q in C) - .15 for a in range(3)], [max(q[a] for q in C) + .15 for a in range(3)]))
        if not want: print('RAPI macet', stuck); break
    if keep and keep[0]:   # giliran terakhir belum tentu yang terbaik: kembali ke keadaan terbaik
        for o in objs:
            for v, c in zip(o.data.vertices, keep[1][o.name]): v.co = c
    for o in objs: o.data.update()
