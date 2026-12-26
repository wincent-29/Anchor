# Pembuang muka terbenam: muka yang tertutup rapat benda lain (ujung papan di balik balok, alas benda di lantai) tidak pernah terlihat.
# exec di ruang nama yang punya bpy, lalu bury(objek) SESUDAH semua pemeriksa (zfight.py & see_through.py butuh benda yang masih utuh).
# Diuji balik: 120 ribu pandangan pemain; muka yang ternyata terlihat tidak jadi dibuang.
def bury(objs, near=.9, off=.02, inside=2.6, views=120000):   # inside: sampai sejauh ini, mengenai sisi BELAKANG muka lain = titiknya di dalam benda padat
    import bmesh, math, random
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    P, T, own = [], [], []
    for o in objs:
        n = len(P); P += [o.matrix_world @ v.co for v in o.data.vertices]; T += [tuple(n + i for i in p.vertices) for p in o.data.polygons]; own += [(o.name, p.index) for p in o.data.polygons]
    tree = BVHTree.FromPolygons(P, T); D = []; dead = set()
    for i in range(26): z = 1 - (i + .5) / 26 * .97; a = i * 2.39996; r = math.sqrt(1 - z * z); D.append((r * math.cos(a), r * math.sin(a), z))   # setengah bola merata
    def shut(s, d):
        p, n, _, t = tree.ray_cast(s, d, inside); return p is not None and (t < near or n.dot(d) > 0)
    k = -1
    for o in objs:
        M = o.matrix_world
        for p in o.data.polygons:
            k += 1; n = p.normal
            if p.area < 1e-7: dead.add(k); continue
            x = n.orthogonal().normalized(); y = n.cross(x); c = p.center; C = [o.data.vertices[i].co for i in p.vertices]
            S = [c] + [v.lerp(c, f) for v in C for f in (.06, .5)] + [((a + b) / 2).lerp(c, .06) for a, b in zip(C, C[1:] + C[:1])]
            if all(shut(M @ (s + n * off), x * d[0] + y * d[1] + n * d[2]) for s in S for d in D): dead.add(k)
    rnd = random.Random(5); L = list(dead); back = set(); used = 0
    E = [Vector(e) for e in ((0, 0, 1), (1, .1, .05), (-1, .07, .05), (.1, 1, .05), (.07, -1, .05), (0, 0, -1))]
    for i in range(views):   # membidik muka yang akan dibuang dari tempat kamera yang mungkin
        C = [P[j] for j in T[L[i % len(L)]]]; w = [rnd.random() for _ in C]; p = sum((c * q for c, q in zip(C, w)), Vector()) / sum(w); d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if d.length < .2: continue
        cam = p + d.normalized() * rnd.uniform(2, 24)
        if any(h[0] is not None and h[1].dot(e) > 0 for e in E for h in (tree.ray_cast(cam, e),)): continue
        used += 1; h = tree.ray_cast(cam, (p - cam).normalized())
        if h[2] in dead and h[1].dot(p - cam) < 0: back.add(h[2])
    dead -= back; cut = sum(len(T[q]) - 2 for q in dead); by = {}
    for q in dead: by.setdefault(own[q][0], []).append(own[q][1])
    for o in objs:
        if o.name in by: bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in by[o.name]], context='FACES'); bm.to_mesh(o.data); bm.free()
    print('TERBENAM', cut, 'dari', sum(len(t) - 2 for t in T), 'segitiga dibuang;', len(back), 'muka dikembalikan dari', used, 'pandangan')
