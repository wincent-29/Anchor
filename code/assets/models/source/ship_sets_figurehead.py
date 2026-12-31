# Figurehead (patung haluan) 10 set. Mesh: Figurehead_Paint (patung, kedua kapal), ScrollS_Paint (kaki + sulur di lambung kapal awal), ScrollW_Paint (sama, lambung Wavebreaker).
# Titik asal = FigureheadSlot. Bentuk ditulis dalam koordinat sketsa (ship_sets_sketch.py fig_*), digeser OFF di akhir. Set baru: tulis fig_<set>(k), isi SCROLL.
from ship_sets_kit import *
from mathutils.bvhtree import BVHTree
CHECK = (('Figurehead', 'ScrollS'), ('Figurehead', 'ScrollW'))
SLOT = dict(S=(0, 5.2, -22.9), W=(0, 5.2, -28.6)); KIT = dict(S='StarterShipKit', W='WavebreakerKit'); OFF = V((0, .4, .2))   # sketsa memakai (0, 5.6, -22.7)
X = V((1, 0, 0)); flip = lambda p: V((-p[0], p[1], p[2]))

# ---------- alat ukir bersama
class FK(SK):   # segi ukiran: serat cat direntang melebar supaya permukaan bersegi kecil tetap bersih, tidak tampak seperti kertas kusut
    def uv(s, g, u, v, b): return super().uv(g, u, .5 + (v - .5) * .16, b)
def tap(path, r): return ('t', path, r)   # anggota badan meruncing: titik + jari-jari
def el(c, r, ax=0): return ('e', c, r, ax)   # gumpalan lonjong, diputar ax derajat di sumbu x
def sculpt(k, parts, base, cuts=(), vox=.12, tri=900, smooth=4, sym=True):
    """Gumpalan disatukan -> dihaluskan -> diberi segi seperti ukiran kayu. Simetris (cukup tulis sisi kanan atau tengah).
    base = warna dasar; cuts = [(f, warna)]: bagian dengan f(titik) > 0 memakai warna itu, garis batasnya dipotong bersih."""
    bm = bmesh.new()
    def blob(c, M): bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.03, matrix=Matrix.Translation(c) @ M.to_4x4())
    for p in parts:
        if p[0] == 'e': blob(V(p[1]), Matrix.Rotation(math.radians(p[3]), 3, 'X') @ Matrix.Diagonal(V(p[2]))); continue
        P = [V(q) for q in p[1]]; R = p[2]
        for a, b, r0, r1 in zip(P, P[1:], R, R[1:]):
            n = max(2, int((b - a).length / max(.08, max(r0, r1) * .24)) + 1)
            for i in range(n + 1): t = i / n; r = r0 + (r1 - r0) * t; blob(a.lerp(b, t), Matrix.Diagonal(V((r, r, r))))
    def run(me, *mods):
        o = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(o)
        for kind, kw in mods:
            m = o.modifiers.new(kind, kind)
            for a, b in kw.items(): setattr(m, a, b)
        r = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return r
    me = bpy.data.meshes.new('tmp'); bm.to_mesh(me); bm.free()
    me = run(me, ('REMESH', dict(mode='VOXEL', voxel_size=vox)), ('SMOOTH', dict(factor=.5, iterations=smooth)))
    if sym:
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(-1, 0, 0), clear_outer=True)
        bmesh.ops.triangulate(bm, faces=bm.faces); me = bpy.data.meshes.new('tmp'); bm.to_mesh(me); bm.free(); tri /= 2
    else: tri = tri; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me = run(me, ('DECIMATE', dict(ratio=min(1, tri / len(me.polygons)))))
    vs = [v.co.copy() for v in me.vertices]
    if sym:
        for v in vs: v.x = 0 if v.x < vox * .3 else v.x
    for f in me.polygons:
        todo = [([vs[i] for i in f.vertices], base)]
        for fn, col in cuts:
            nxt = []
            for P, c in todo:
                F = [fn(p) for p in P]; A, B = [], []
                for i in range(len(P)):
                    j = (i + 1) % len(P); (A if F[i] > 0 else B).append(P[i])
                    if F[i] * F[j] < 0: q = P[i].lerp(P[j], F[i] / (F[i] - F[j])); A.append(q); B.append(q)
                nxt += [(q, z) for q, z in ((A, col), (B, c)) if len(q) > 2]
            todo = nxt
        for P, c in todo:
            n = V((0, 0, 0))
            for i in range(1, len(P) - 1): n += (P[i] - P[0]).cross(P[i + 1] - P[0])
            if n.length < 2e-5: continue
            k.facet(P, band(c), n)
            if sym: k.facet([flip(p) for p in P], band(c), flip(n))
def loft(k, path, rad, col, n=8, up=None):   # batang melengkung bersegi: titik + (lebar, tinggi); lebar searah x
    path = [V(p) for p in path]; R = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized(); s = V(up or X); s = (s - t * s.dot(t)).normalized(); u = s.cross(t); a, b = rad[i]
        R.append([p + s * math.cos(2 * math.pi * (j + .5) / n) * a + u * math.sin(2 * math.pi * (j + .5) / n) * b for j in range(n)])
    for i in range(len(path) - 1):
        for j in range(n): q = [R[i][j], R[i][(j + 1) % n], R[i + 1][(j + 1) % n], R[i + 1][j]]; k.facet(q, band(col), sum(q, V((0, 0, 0))) / 4 - path[i].lerp(path[i + 1], .5))
    k.facet(R[0], band(col), path[0] - path[1]); k.facet(R[-1], band(col), path[-1] - path[-2])
def fin(k, pts, col, t=.26, lip=.16, edge=.08, side=None, thin=None):
    """Sirip pelat: tepi luar dipahat miring sampai setipis `edge`. pts = garis tepi (hampir) sebidang; thin(i) = pengali tebal di titik i."""
    P = [V(p) for p in pts]; n = len(P); N = V((0, 0, 0)); c = sum(P, V((0, 0, 0))) / n
    for i in range(n): N += (P[i] - c).cross(P[(i + 1) % n] - c)
    N.normalize(); I = []
    for i in range(n):   # titik dalam = geser tepi ke dalam sejauh lip
        a, b = (P[i] - P[i - 1]).normalized(), (P[(i + 1) % n] - P[i]).normalized(); na, nb = N.cross(a).normalized(), N.cross(b).normalized(); m = na + nb; I.append(P[i] + m * (lip / max(.45, m.dot(na))))
    from mathutils.geometry import tessellate_polygon
    T = tessellate_polygon([I]); th = thin or (lambda i: 1)
    for s in (1, -1):
        O = N * s; J = [p + O * t / 2 * th(i) for i, p in enumerate(I)]; E = [p + O * edge / 2 for p in P]
        for f in T: k.facet([J[i] for i in f], band(col), O)
        for i in range(n): j = (i + 1) % n; k.facet([E[i], E[j], J[j]], band(col), O); k.facet([E[i], J[j], J[i]], band(col), O)
    for i in range(n): j = (i + 1) % n; d = (P[j] - P[i]).cross(N); h = N * edge / 2; k.facet([P[i] - h, P[j] - h, P[j] + h, P[i] + h], band(col), d)
def rib(k, a, b, col, w=.24, t=.5, tip=.45):   # tulang sirip: batang pipih meruncing, menonjol di kedua sisi pelat (sumbu x)
    a, b = V(a), V(b); q = .707; loft(k, [a, a.lerp(b, .55), b], [(t / 2 / q, w / 2 / q), (t / 2 * .92 / q, w / 2 * .85 / q), ((t / 2 * tip + .06) / q, w / 2 * tip / q)], col, 4)   # n=4 = penampang kotak
def dome(k, c, d, r, h, col, n=10, sink=0.):   # kubah bersegi menghadap d; tepinya di c
    d = V(d).normalized(); M = V((0, 1, 0)).rotation_difference(d).to_matrix(); c = V(c); rings = [(r, -sink), (r, 0), (r * .8, h * .62), (r * .38, h * .95), (0, h)]
    at = lambda q, i: c + M @ V((q[0] * math.cos(2 * math.pi * i / n), q[1], q[0] * math.sin(2 * math.pi * i / n)))
    for p, q in zip(rings, rings[1:]):
        for i in range(n):
            P = [at(p, i), at(p, i + 1)] + ([at(q, i + 1), at(q, i)] if q[0] else [at(q, 0)]); k.facet(P, band(col), sum(P, V((0, 0, 0))) / len(P) - c + d * r * .3)
def eyes(k, x, y, z, r, d=(1, .12, -.35), col='white', pupil='black', brow=None):   # mata kubah menghadap keluar-depan; pupil = kubah kecil yang menonjol
    for s in (1, -1):
        D = V((d[0] * s, d[1], d[2])).normalized(); c = V((s * x, y, z)); dome(k, c, D, r, r * .85, col, 10, .3)
        if pupil: dome(k, c + D * (r * .85 + .02), D, r * .5, .1, pupil, 8, .14)
        if brow: loft(k, [c + D * r * .5 + V(q) for q in ((0, r * .8, -r * 1.5), (0, r * 1.35, 0), (0, r * 1.6, r * 1.7))], [(r * .45, r * .35), (r * .55, r * .4), (r * .2, r * .15)], brow, 6)
def teeth(k, P, d, L, r, col='white'):
    for p in P: loft(k, [V(p), V(p) + V(d).normalized() * L * .55, V(p) + V(d).normalized() * L], [(r, r), (r * .62, r * .62), (.02, .02)], col, 5)

# ---------- kaki patung & sulur yang duduk di permukaan lambung
def hull_tree(w):   # lambung asli dari kit kapal, dalam koordinat sketsa patung
    with bpy.data.libraries.load(f'{HERE}/../{KIT[w]}.blend') as (a, b): b.meshes = [n for n in a.meshes if n.startswith('Hull_Wood')]
    vs, fs = [], []; o = V(SLOT[w]) + OFF
    for m in b.meshes: n = len(vs); vs += [V((v.co.x, v.co.z, -v.co.y)) - o for v in m.vertices]; fs += [[n + i for i in p.vertices] for p in m.polygons]; bpy.data.meshes.remove(m)
    return BVHTree.FromPolygons(vs, fs)
def curl(k, c, r, w, col, turns=1.2, start=40, n=16):   # gulungan di ujung kaki
    P, R = [], []; c = V(c)
    for i in range(n): t = i / (n - 1); a = math.radians(start - 360 * turns * t); q = r * (1 - .72 * t); P.append(c + V((0, q * math.sin(a), q * math.cos(a)))); z = w * (1 - .7 * t); R.append((z, z))
    loft(k, P, R, col, 8)
def ribbon(k, tree, y0, y1, L, w, col, n=11, root=(.55, -.9)):
    """Sulur menyapu ke belakang: pangkal di badan patung, lalu menempel di lambung (sinar dari samping), ujung melengkung naik & meruncing."""
    hit = lambda y, z: tree.ray_cast(V((30, y, z)), V((-1, 0, 0)))
    Q = []
    for i in range(n):
        t = i / (n - 1); z = root[1] + (L - root[1] - .6) * t; y = y0 + (y1 - y0) * t + .30 * math.sin(t * 5.5) + 1.1 * max(0, t - .6) ** 1.3 / .3; r = w * math.sin(math.pi * (.30 + .70 * t)) ** .8 + .02
        X_ = [h[0].x for h in (hit(y + e * r, z + g) for e in (-1, -.5, 0, .5, 1) for g in (-.3, 0, .3)) if h[0]]; Q.append([z, y, r, max(X_) if X_ else None])
    f = next(i for i, q in enumerate(Q) if q[3] is not None)
    for i in range(f): Q[i][3] = root[0] + (max(Q[f][3], root[0]) - root[0]) * i / max(f, 1)
    X0 = [max(q[3], root[0]) for q in Q]; X1 = [max(X0[i], (X0[max(i - 1, 0)] + X0[min(i + 1, n - 1)]) / 2) for i in range(n)]   # tidak pernah masuk ke balik lis lambung
    path = [V((x, q[1], q[0])) for x, q in zip(X1, Q)]; S = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized(); o = X - t * t.x; o.normalize(); u = t.cross(o).normalized(); u = u if u.y > 0 else -u; r = Q[i][2]; m = min(1, r / .26); e = .22 * m; h = e + .10 * m + .36 * r; g = -.22 * m - .02
        S.append([p + u * a + o * b for a, b in ((-r * .9, g), (-r, e * .8), (-r * .2, h), (r * .75, e * 1.1), (r * .8, g))])
    for s in (1, -1):
        m = (lambda p: p) if s > 0 else flip
        for i in range(n - 1):
            c = (path[i] + path[i + 1]) / 2
            for j in range(5): P = [S[i][j], S[i][(j + 1) % 5], S[i + 1][(j + 1) % 5], S[i + 1][j]]; d = sum(P, V((0, 0, 0))) / 4 - c - X * .05; k.facet([m(p) for p in P], band(col), m(d))
        for q, d in ((S[0], path[0] - path[1]), (S[-1], path[-1] - path[-2])): k.facet([m(p) for p in q], band(col), m(d))
def scroll(w, a, b):   # a = warna utama, b = warna selingan
    k = FK('Scroll' + w, 3); tree = hull_tree(w)
    loft(k, [(0, -4.6, 1.6), (0, -3.5, .2), (0, -2.35, -.6), (0, -1.4, -1.0)], [(.55, .5), (.85, .7), (1.0, .78), (.7, .55)], a, 8); curl(k, (0, -4.35, .15), .62, .34, b)
    for y0, y1, L, r, c in ((-1.3, -.2, 5.6, .52, a), (-2.3, -2.0, 4.4, .46, b), (-3.1, -3.6, 3.0, .38, a)): ribbon(k, tree, y0, y1, L, r, c, root=(.55, -.35 if L < 4 else -.8))
    shift(k); k.done()
def shift(k):
    for f in k.f.values(): f[:] = [([V(p) + OFF for p in pts], uv, s) for pts, uv, s in f]
SCROLL = dict(marlin=('navy', 'white'))

# ---------- patung per set
def belt(path, wide):
    """Garis batas perut: f(p) > 0 = sisi perut. path = tulang punggung badan, wide = sudut setengah lebar perut (derajat) di tiap titiknya."""
    P = [V(p) for p in path]
    def f(p):
        best = None
        for i in range(len(P) - 1):
            d = P[i + 1] - P[i]; q = V((0, p.y, p.z)) - P[i]; t = q.dot(d) / d.dot(d); t = max(0 if i else -9, min(1 if i < len(P) - 2 else 9, t)); m = (q - d * t).length
            if best is None or m < best[0] - 1e-6: best = (m, i, t, d.normalized())
        _, i, t, d = best; t = max(0, min(1, t)); c = P[i].lerp(P[i + 1], t); u = V((0, d.z, -d.y)); a = math.degrees(math.atan2(abs(p.x), (p - c).dot(u))); return wide[i] + (wide[i + 1] - wide[i]) * t - a
    return f
def fig_marlin(k):
    B = [(0, -3.2, .6), (0, -2.1, -1.0), (0, -.7, -2.4), (0, .8, -3.6), (0, 1.7, -4.4), (0, 2.0, -4.85)]
    sculpt(k, [tap(B, [.55, .97, 1.2, 1.02, .68, .42])], 'blue', [(belt(B, [-20, 32, 70, 74, 48, -10]), 'white')], tri=620, smooth=6)
    loft(k, [(0, 1.85, -4.6), (0, 2.12, -5.1), (0, 2.95, -6.65), (0, 4.0, -8.6)], [(.36, .32), (.27, .25), (.16, .15), (.02, .02)], 'white', 8)
    loft(k, [(0, 1.8, -4.5), (0, 2.09, -5.04), (0, 2.16, -5.17)], [(.5, .46), (.42, .39), (.33, .31)], 'blue', 8)   # kerah pangkal paruh
    loft(k, [(0, 1.25, -4.5), (0, 1.42, -5.0), (0, 1.78, -5.85)], [(.42, .3), (.26, .15), (.03, .03)], 'white', 6)
    F = [(0, 1.7, -3.75), (0, 3.58, -2.85), (0, 2.95, -2.35), (0, 3.17, -1.8), (0, 2.45, -1.35), (0, 2.5, -.88), (0, 1.4, -.72), (0, .3, -1.05), (0, -.75, -1.75), (0, .3, -2.9)]; fin(k, F, 'navy', .24)   # puncaknya di bawah tiang haluan Wavebreaker (sketsa 4,1) & di depan tiang tegaknya; ukur dengan hull_tree('W')
    for a, b in ((F[1], (0, 1.2, -3.1)), (F[3], (0, .6, -2.6)), (F[5], (0, .0, -2.1))): rib(k, b, V(a) + (V(a) - V(b)).normalized() * .06, 'blue')
    for s in (-1, 1):   # sirip dada menyapu ke belakang + tutup insang
        a, t, l = V((.55, .25, -3.0)), V((3.15, .2, 1.3)), V((.75, -.65, -2.1)); at = lambda u, v: V(((a + (t - a) * u + (l - a) * v).x * s, *(a + (t - a) * u + (l - a) * v)[1:]))   # bidang sirip: pangkal depan, ujung, pangkal belakang
        fin(k, [at(*q) for q in ((0, 0), (.45, -.28), (1, 0), (.8, .42), (.62, .5), (.45, .95), (.28, .85), (0, 1.1))], 'navy', .24)
        for q0, q1 in (((0, .28), (.97, .05)), ((0, .62), (.62, .47)), ((.0, .9), (.44, .9))): rib(k, at(*q0), at(*q1), 'blue', .2, .46)
        P = [V((s * x, y, z)) for x, y, z in ((.74, 1.35, -3.3), (.94, .7, -3.25), (1.0, .05, -3.35))]; loft(k, P, [(.12, .10), (.2, .17), (.1, .08)], 'navy', 5)
    for s in (1, -1):   # mata ukiran: cincin baja tipis, bola mata gelap, alis pahatan (bukan mata kartun)
        D = V((s, .10, -.30)).normalized(); c = V((s * .55, 1.78, -4.08)); dome(k, c, D, .24, .10, 'steel', 10, .3); dome(k, c + D * .07, D, .17, .11, 'black', 10, .1)
        loft(k, [c + D * .08 + V(q) for q in ((0, .13, -.36), (0, .27, -.02), (0, .24, .42))], [(.05, .05), (.13, .08), (.04, .04)], 'navy', 6)
def build(name):
    k = FK('Figurehead', 2); globals()['fig_' + name](k); shift(k); k.done()
    for w in 'SW': scroll(w, *SCROLL[name])

# ---------- pratinjau: enam sudut, lalu terpasang di haluan kedua kapal
def ship(w):
    parts = dict(S=('Hull_',), W=('Hull_', 'SideSail_'))[w]; out = []
    with bpy.data.libraries.load(f'{HERE}/../{KIT[w]}.blend') as (a, b): b.objects = [n for n in a.objects if n.startswith(parts)]
    for o in b.objects:
        bpy.context.scene.collection.objects.link(o); q = (V((0, 3.6, -7.4)) if o.name.startswith('SideSail') else V((0, 0, 0))) - V(SLOT[w]); o.location = (q.x, -q.z, q.y); o['real'] = o.name; o.name = f'Preview{w}_' + o.name; out.append(o)
    bpy.context.view_layer.update(); return out
def touch(w, hull):   # apa yang disentuh patung di kapal: hanya tiang haluan (z hull depan, di atas geladak) yang penting
    T = lambda o: BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons])
    f = bpy.data.objects['Figurehead_Paint']; t = T(f)
    for o in hull:
        hits = t.overlap(T(o)); P = [f.matrix_world @ f.data.polygons[i].center for i, _ in hits]
        Z = [p for p in P if p.z > 0]
        if Z: print(f'  AWAS {w}: patung menembus {o["real"]} di atas slot, {len(Z)} muka')
        if P: print(f'SENTUH {w} {o["real"]} x{len(P)}: y slot {min(p.z for p in P):.1f}..{max(p.z for p in P):.1f}, z {min(-p.y for p in P):.1f}..{max(-p.y for p in P):.1f}')
def preview(name):
    six('figurehead', ('Figurehead', 'ScrollS')); sc = bpy.context.scene; cam = sc.camera; sc.render.resolution_x, sc.render.resolution_y = 900, 860
    for w in 'SW':
        hull = ship(w); touch(w, hull); o = V(SLOT[w])
        for q in bpy.data.objects:
            if q.type == 'MESH': q.hide_render = not (q in hull or q.name.startswith(('Figurehead', 'Scroll' + w)))
        far = 1.25 if w == 'W' else 1
        for n, p, t, f in (('main', (15, 8, -39), (.5, 5.2, -25), 62), ('side', (31, 6.5, -27), (0, 5.2, -24.6), 62), ('front', (3, 8, -52), (0, 5.4, -23), 62), ('low', (-14, 1.5, -31), (0, 4.4, -22.5), 50), ('back', (16, 13, -9), (0, 5, -23), 50), ('top', (.1, 32, -24), (0, 5, -23.9), 50)):
            d = V((0, 0, -22.7)); p, t = V(p) - d - V((0, 5.6, 0)), V(t) - d - V((0, 5.6, 0)); p = t + (p - t) * far + OFF; t = t + OFF
            P, Q = [V((q[0], -q[2], q[1])) for q in (p, t)]; cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.filepath = f'{SCR}/figurehead_{"" if (w, n) == ("S", "main") else "ship" + w + "_"}{n}.png'; bpy.ops.render.render(write_still=True)
