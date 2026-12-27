# Penyelesai sisa permukaan bertumpuk sesudah znudge.settle: tiap titik dicoba beberapa geseran potongan di sekitarnya,
# dan geseran hanya dipakai bila jumlah tumpukan di sekitarnya turun. exec setelah zfight.py, lalu finish(objek, tetap).
import time
import numpy as np
def finish(objs, fixed=(), rounds=4, near=5, boxes=()):
    T0 = time.time(); every = list(objs) + list(fixed); name = {o.name: o for o in every}; info = {}
    def parts(o):   # potongan = muka yang tersambung (titik di tempat sama dianggap satu)
        if o.name in info: return info[o.name]
        me = o.data; par = list(range(len(me.vertices))); at = {}
        def fd(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        for e in me.edges: par[fd(e.vertices[0])] = fd(e.vertices[1])
        for v in me.vertices: par[fd(v.index)] = fd(at.setdefault(tuple(round(c, 3) for c in v.co), v.index))
        G = defaultdict(list)
        for v in me.vertices: G[fd(v.index)].append(v.index)
        info[o.name] = ([fd(p.vertices[0]) for p in me.polygons], G); return info[o.name]
    def crop(lo, hi):   # salinan kecil semua muka di sekitar kotak, supaya mencoba satu geseran hanya sepersekian detik
        out = []
        for o in every:
            me = o.data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
            inside = ((V[:, :2] > lo[:2] - near) & (V[:, :2] < hi[:2] + near)).all(1)
            keep = [p for p in me.polygons if any(inside[i] for i in p.vertices)] if inside.any() else []
            if not keep: continue
            ids = sorted({i for p in keep for i in p.vertices}); new = {i: k for k, i in enumerate(ids)}
            m = bpy.data.meshes.new('crop'); m.from_pydata([tuple(V[i]) for i in ids], [], [[new[i] for i in p.vertices] for p in keep]); m.update()
            q = bpy.data.objects.new('crop', m); out.append((o.name, q, new))
        return out
    for turn in range(rounds):
        R = zfind(every, boxes); print('RAPI sisa', turn, len(R), f'{time.time() - T0:.0f} dtk', flush=True)
        if not R or len(R) > 80: return len(R)
        fixedNow = 0; seenAt = []
        for a, b, dist, area, p, n in sorted(R, key=lambda r: -r[3]):
            if any((p - q).length < .4 for q in seenAt): continue
            seenAt.append(p.copy()); C = {}; blind = []
            for k in {a, b}:
                if k not in name or name[k] in fixed: continue
                comp, G = parts(name[k]); me = name[k].data; tree = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(q.vertices) for q in me.polygons])
                for loc, nr, i, d in tree.find_nearest_range(p - n * dist * .5, .2):
                    if nr.dot(n) > .97:
                        C[k, comp[i]] = 1
                        if turn:   # cadangan: hanya muka yang bertumpuk itu yang digeser sedikit, bukan seluruh potongannya
                            P = {tuple(round(c, 3) for c in me.vertices[v].co) for v in me.polygons[i].vertices}; G[-1 - i] = [v.index for v in me.vertices if tuple(round(c, 3) for c in v.co) in P]; C[k, -1 - i] = 1; blind.append(((loc - p).dot(n), k, -1 - i))
            t = n.orthogonal().normalized(); s = n.cross(t); best = None
            for k, c in C:
                _, G = info[k]; me = name[k].data; P = np.array([me.vertices[i].co for i in G[c]]); lo, hi = P.min(0), P.max(0)
                if (hi - lo).max() > (45 if c >= 0 else 30): continue
                box = [(tuple(lo - .3), tuple(hi + .3))]; mini = crop(np.minimum(lo, np.array(p) - .5), np.maximum(hi, np.array(p) + .5)); L = [q for _, q, _ in mini]
                bpy.context.view_layer.update(); base = len(zfind(L, hot=box))
                q, new = next((q, new) for nm, q, new in mini if nm == k); ids = [i for i in G[c] if i in new]; home = [me.vertices[i].co.copy() for i in ids]
                mid = sum(home, Vector()) / len(home); D = [.11, -.11, .17, -.17, .24, -.24, .33, -.33]
                moves = [(n * x, None) for x in D] + [(a * x, None) for a in (t, s) for x in (.13, -.13)]
                if c < 0: moves = [(n * x * e, None) for x in (max(.105 - dist, .01), .05, .12, .18) for e in (1, -1)]
                elif turn: moves += [(n * x, None) for x in (.05, -.05, .45, -.45)] + [(a * x + n * y, None) for a in (t, s) for x in (.2, -.2, .4, -.4) for y in (0, .11, -.11)] + [(n * 0, w) for w in (.96, .92, 1.04, .85)]
                for m, grow in moves:   # grow = potongan dikecilkan / dibesarkan sedikit dari tengahnya
                    for i, h in zip(ids, home): q.data.vertices[new[i]].co = (h if grow is None else mid + (h - mid) * grow) + m
                    q.data.update(); r = len(zfind(L, hot=box))
                    if r < base and (best is None or r - base < best[0]): best = (r - base, k, c, m.copy(), grow, mid.copy())
                    if r == 0: break
                for _, q2, _ in mini: d = q2.data; bpy.data.objects.remove(q2); bpy.data.meshes.remove(d)
            if not best and blind:   # potongan kecil tidak memperlihatkan tumpukannya: geser langsung muka terluar keluar (atau muka yang di dalam ke dalam)
                top = max(b[0] for b in blind); h, k, c = max(blind); lone = len({b[1] for b in blind}) < 2 and a != b and h < -.05
                best = (0, k, c, n * (.106 - min(dist, .1)) * (-1 if lone else 1), None, Vector()); print('RAPI paksa', k, round(h, 3), tuple(round(x, 1) for x in p))
            if best:
                _, k, c, m, grow, mid = best; me = name[k].data; fixedNow += 1
                for i in info[k][1][c]: h = me.vertices[i].co.copy(); me.vertices[i].co = (h if grow is None else mid + (h - mid) * grow) + m
                me.update()
        if not fixedNow and turn: break
    R = zfind(every, boxes); print('RAPI sisa akhir', len(R), f'{time.time() - T0:.0f} dtk', flush=True); return len(R)
