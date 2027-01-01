# Figurehead (patung haluan) 10 set. Mesh: Figurehead_Paint (patung, kedua kapal), ScrollS_Paint (kaki + sulur di lambung kapal awal), ScrollW_Paint (sama, lambung Wavebreaker).
# Titik asal = FigureheadSlot. Bentuk ditulis dalam koordinat sketsa (ship_sets_sketch.py fig_*), digeser OFF di akhir. Set baru: tulis fig_<set>(k), isi SCROLL.
from ship_sets_kit import *
from mathutils.bvhtree import BVHTree
CHECK = (('Figurehead', 'ScrollS'), ('Figurehead', 'ScrollW'))
SLOT = dict(S=(0, 5.2, -22.9), W=(0, 5.2, -28.6), T=(0, 5.8, -38.34), V=(0, 6.6, -46.74), F=(0, 6.8, -53.84), G=(0, 7.1, -58.09), H=(0, 7.6, -61.64)); KIT = dict(S='StarterShipKit', W='WavebreakerKit', T='TradewindKit', V='SovereignKit', F='Ship5Kit', G='Ship6Kit', H='Ship7Kit');   # T, V, F, G, & H = FIG di lowerdeck_ship_shape.py
OFF = V((0, .4, .2))   # sketsa memakai (0, 5.6, -22.7)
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
    with bpy.data.libraries.load(f"{os.environ.get('SHIP_KITS', HERE + '/..')}/{KIT[w]}.blend") as (a, b): b.meshes = [n for n in a.meshes if n.startswith('Hull_Wood')]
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
    for y0, y1, L, r, c in ((-1.3, -.2, 5.6, .52, a), (-2.3, -2.0, 4.4, .46, b), (-3.1, -3.6, 3.0, .38, a))[SET in WINGS:]: ribbon(k, tree, y0, y1, L, r, c, root=(.55, -.35 if L < 4 else -.8))
    if SET in WINGS: WINGS[SET](k, tree)   # set bersayap: sayap per kapal menggantikan sulur teratas
    shift(k); k.done()
def shift(k):
    for f in k.f.values(): f[:] = [([V(p) + OFF for p in pts], uv, s) for pts, uv, s in f]
SCROLL = dict(shark=('shark_deep', 'shark_steel'),turtle=('trim', 'shell_bronze'), marlin=('navy', 'white'), ram=('umber', 'brass_old'))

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
def skin_plate(k, tree, c, d, u, r, col, squash=1., n=6, h=.1, rise=.03, rim=None):   # sisik di permukaan ukiran: pusat c dilihat dari arah d, u = arah panjang
    d = V(d).normalized(); u = V(u); u = (u - d * u.dot(d)).normalized(); w = d.cross(u); H = [tree.ray_cast(V(c) + d * 3 + q, -d) for q in [V((0, 0, 0))] + [(u * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n) * squash) * r for i in range(n)]]
    if any(q[0] is None for q in H): return
    m = sum((q[1] if q[1].dot(d) > 0 else -q[1] for q in H), V((0, 0, 0))).normalized(); scute(k, [q[0] for q in H[1:]], [m] * n, H[0][0], m, col, h, rise, .26, .12, rim)
def flipper(k, P, col, edge, n=3):   # sirip kura-kura: P = [(tengah, arah ke tepi belakang, lebar depan, lebar belakang, tebal)]; tepi depan tebal, tepi belakang setipis bilah
    R = []; Q = [V(p[0]) for p in P]
    for i, (c, b, f, g, t) in enumerate(P):
        c = V(c); a = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized(); b = V(b); b = (b - a * b.dot(a)).normalized(); u = a.cross(b); R.append([c - b * f, c - b * f * .55 + u * t, c + b * g * .25 + u * t * .8, c + b * g + u * .035, c + b * g - u * .035, c + b * g * .25 - u * t * .8, c - b * f * .55 - u * t])
    m = len(R[0])
    for i in range(len(R) - 1):
        for j in range(m): q = [R[i][j], R[i][(j + 1) % m], R[i + 1][(j + 1) % m], R[i + 1][j]]; o = sum(q, V((0, 0, 0))) / 4 - (Q[i] + Q[i + 1]) / 2; c = band(edge if j in (0, 6) else col); k.facet([q[0], q[1], q[2]], c, o); k.facet([q[0], q[2], q[3]], c, o)
    k.facet(R[0], band(col), Q[0] - Q[1]); k.facet(R[-1], band(col), Q[-1] - Q[-2])
def carapace(k, C, E, tilt, base, plate, skirt):   # tempurung: kubah + sisik segi enam rapat (sarang lebah yang dipotong tepi kubah) + bibir tepi
    M = Matrix.Rotation(math.radians(tilt), 3, 'X'); C, E = V(C), V(E); lim = math.radians(86)
    def at(a, b):   # (a, b) = titik datar; jaraknya = sudut dari puncak; b + = haluan. Ekor lebih sempit
        t = math.hypot(a, b); q = math.sin(t) / t if t > 1e-6 else 1; d = V((a * q, math.cos(t), -b * q)); taper = 1 - .20 * max(0, d.z) ** 1.5; n = M @ V((d.x / E.x, d.y / E.y, d.z / E.z)).normalized(); return C + M @ V((d.x * E.x * taper, d.y * E.y, d.z * E.z)), n
    N = 20; rings = [lim * q for q in (0, .34, .67, 1)]
    for r0, r1 in zip(rings, rings[1:]):   # kubah alas (warna celah)
        for i in range(N):
            a, e = [2 * math.pi * q / N for q in (i, i + 1)]; P = [at(r0 * math.sin(a), r0 * math.cos(a))[0]] + [at(r1 * math.sin(q), r1 * math.cos(q))[0] for q in (a, e)] + ([at(r0 * math.sin(e), r0 * math.cos(e))[0]] if r0 else []); k.facet(P, band(base), sum(P, V((0, 0, 0))) / len(P) - C)
    s = math.radians(40)   # jarak antarpusat sisik
    for i in range(-3, 4):
        for j in range(-3, 4):
            x, y = s * (i * .866), s * (j + i * .5); g = s / 3 ** .5 * .93; P = [(x + g * math.cos(math.pi * q / 3), y + g * math.sin(math.pi * q / 3)) for q in range(6)]; r = lim * .99
            for q in range(18):   # potong di tepi kubah
                a = 2 * math.pi * q / 18; nx, ny = math.cos(a), math.sin(a); out = []; f = lambda p: r - p[0] * nx - p[1] * ny
                for p, w in zip(P, P[1:] + P[:1]):
                    if f(p) >= 0: out.append(p)
                    if f(p) * f(w) < 0: t = f(p) / (f(p) - f(w)); out.append((p[0] + (w[0] - p[0]) * t, p[1] + (w[1] - p[1]) * t))
                P = out
                if len(P) < 3: break
            Q = [p for q, p in enumerate(P) if math.dist(p, P[q - 1]) > .05]
            if len(Q) < 3 or abs(sum(p[0] * w[1] - w[0] * p[1] for p, w in zip(Q, Q[1:] + Q[:1]))) / 2 < .06: continue
            H = [at(*p) for p in Q]; c = at(sum(p[0] for p in Q) / len(Q), sum(p[1] for p in Q) / len(Q)); scute(k, [q[0] for q in H], [q[1] for q in H], *c, plate, .13, .10, .2, .08)
    rim = [at(lim * math.sin(2 * math.pi * i / N), lim * math.cos(2 * math.pi * i / N))[0] for i in range(N)]; up = M @ V((0, 1, 0)); b = band(skirt); k.facet([p - up * .1 for p in rim], b, -up)   # tutup bawah + bibir tepi: pelat melingkar menjorok keluar & sedikit turun
    for i in range(N):
        p, q = rim[i], rim[(i + 1) % N]; S = []
        for v in (p, q): o = (v - C); o = (o - up * o.dot(up)).normalized(); S.append([v - o * .12 + up * .10, v + o * .17 + up * .02, v + o * .24 - up * .14, v + o * .10 - up * .26, v - o * .2 - up * .22])
        m = (S[0][3] + S[1][0]) / 2
        for j in range(4): P = [S[0][j], S[0][j + 1], S[1][j + 1], S[1][j]]; k.facet(P, b, sum(P, V((0, 0, 0))) / 4 - m)
def fig_turtle(k):
    from mathutils.bvhtree import BVHTree
    C, E, tilt = (0, -.72, -2.5), (2.05, 1.5, 2.1), 28
    B = [(0, -2.0, -.2), (0, -1.5, -1.8), (0, -.75, -3.3), (0, .5, -4.1), (0, 1.5, -4.6), (0, 1.8, -5.2)]; under = belt(B, [60, 74, 72, 54, 34, 14])
    f0 = len(k.f['Paint'])
    sculpt(k, [el((0, -1.12, -2.25), (1.74, .90, 1.95), tilt), tap([(0, -.75, -3.3), (0, .15, -3.95), (0, 1.0, -4.4), (0, 1.7, -4.7)], [1.05, .86, .74, .70]), el((0, 1.93, -4.98), (.78, .68, .92), 10), el((0, 1.80, -5.55), (.60, .52, .50), 0), tap([(0, 1.78, -5.8), (0, 1.58, -6.12)], [.44, .30])],
           'sea_jade', [(under, 'old_ivory'), (lambda p: -(p.z + 5.86) - .75 * (p.y - 1.72), 'old_ivory')], tri=640, smooth=5, vox=.10)
    F = k.f['Paint'][f0:]; vs = [p for pts, _, _ in F for p in pts]; fs = []; i = 0
    for pts, _, _ in F: fs.append(list(range(i, i + len(pts)))); i += len(pts)
    T = BVHTree.FromPolygons(vs, fs)
    carapace(k, C, E, tilt, 'sea_green', 'shell_bronze', 'sea_green')
    # rahang bawah terpisah: celah mulut dari bentuk, bukan garis
    loft(k, [(0, 1.16, -4.75), (0, 1.13, -5.3), (0, 1.17, -5.72)], [(.52, .24), (.46, .20), (.33, .15)], 'sea_jade', 8); loft(k, [(0, 1.17, -5.70), (0, 1.20, -5.92), (0, 1.27, -6.06)], [(.31, .13), (.22, .11), (.08, .05)], 'old_ivory', 8)
    skin_plate(k, T, (0, 2.2, -4.82), (0, 1, .05), (0, 0, -1), .43, 'sea_green', .82, 6, .05, .04); skin_plate(k, T, (0, 2.1, -5.44), (0, 1, -.25), (0, 0, -1), .24, 'sea_green', .95, 6, .05, .03)   # sisik ubun-ubun & dahi
    for s in (1, -1):
        for c, d, r in (((.44, 2.2, -4.55), (.65, 1, .15), .30),): skin_plate(k, T, (c[0] * s, c[1], c[2]), (d[0] * s, d[1], d[2]), (0, .2, -1), r, 'sea_green', .85, 6, .05, .04)
        D = V((s, .14, -.34)).normalized(); h = T.ray_cast(V((s * .5, 1.98, -5.24)) + D * 3, -D)[0] or V((s * .6, 1.98, -5.24)); c = h - D * .09   # mata ukiran seperti Marlin: cincin, bola gelap, kelopak
        dome(k, c, D, .24, .11, 'shell_bronze', 10, .3); dome(k, c + D * .07, D, .15, .11, 'black', 10, .1)
        loft(k, [c + D * .06 + V(q) for q in ((0, .03, -.42), (0, .21, -.08), (0, .20, .42))], [(.05, .06), (.11, .09), (.04, .05)], 'sea_green', 6)
        m = lambda *q: (q[0] * s, q[1], q[2])
        flipper(k, [(m(.9, -1.05, -3.4), m(0, -.4, 1), .46, .55, .32), (m(1.95, -.62, -3.85), m(.05, -.5, .85), .56, .72, .28), (m(2.85, -.28, -3.65), m(-.15, -.55, .8), .52, .92, .22), (m(3.55, -.16, -2.9), m(-.4, -.6, .6), .40, .82, .16), (m(4.02, -.28, -1.9), m(-.5, -.75, .3), .26, .54, .10), (m(4.22, -.6, -.95), m(-.6, -.8, .15), .07, .13, .04)], 'sea_jade', 'sea_green')
        flipper(k, [(m(1.0, -1.95, -1.3), m(0, -.7, .7), .32, .38, .24), (m(1.8, -2.35, -.8), m(-.2, -.75, .6), .38, .5, .20), (m(2.4, -2.62, -.1), m(-.5, -.75, .3), .29, .43, .12), (m(2.7, -2.75, .65), m(-.7, -.7, 0), .07, .1, .04)], 'sea_jade', 'sea_green')
def lock(k, p, d, o, L, w, col):   # seikat bulu ukiran: daun meruncing berpunggung, pangkal terbenam, ujung melengkung keluar. d = arah jatuh, o = arah keluar badan
    p, d, o = V(p), V(d).normalized(), V(o).normalized(); o = (o - d * o.dot(d)).normalized(); s = d.cross(o); b = band(col)
    A = [p - o * .10 - s * w * .42, p + o * w * .30, p - o * .10 + s * w * .42]; m = p + d * L * .48; B = [m - o * .06 - s * w * .55, m + o * w * .52, m - o * .06 + s * w * .55]; e = p + d * L + o * w * .30 + s * w * .16
    for i in (0, 1): k.facet([A[i], A[i + 1], B[i + 1], B[i]], b, o + s * (i * 2 - 1) * .8); k.facet([B[i], B[i + 1], e], b, o + s * (i * 2 - 1) * .8 + d * .2)
    k.facet([B[0], B[2], e], b, d * .5 - o); k.facet([A[0], A[1], A[2]], b, -d)
def fig_ram(k):   # domba jantan menerjang: leher berbulu ukir, kaki depan terangkat, tanduk beruas melingkar
    B = [(0, -3.0, .3), (0, -1.9, -.9), (0, -.7, -1.9), (0, .5, -2.5), (0, 1.5, -2.75)]
    sculpt(k, [tap(B, [.62, 1.02, 1.22, 1.0, .74]), el((0, -.55, -2.55), (.78, .85, .75))], 'umber', [(belt(B, [-40, -20, 34, 96, 128]), 'tan')], tri=420, smooth=5)
    # kepala: dahi lebar, batang hidung cembung, moncong menyempit, rahang
    sculpt(k, [el((0, 1.98, -3.10), (.66, .62, .78), -20), el((0, 1.92, -3.75), (.45, .42, .75), -32), tap([(0, 1.72, -3.7), (0, 1.22, -4.55), (0, .98, -4.85)], [.47, .36, .31]), el((0, 1.22, -3.75), (.40, .34, .75), -28), el((0, 2.12, -3.45), (.60, .22, .24), 0)], 'umber', vox=.09, tri=560, smooth=3)
    for s in (1, -1):
        q = lambda x, y, z: V((s * x, y, z))
        # kaki depan terangkat, lutut menonjol, kuku belah
        loft(k, [q(.62, -.95, -1.9), q(.92, -.75, -2.7), q(1.04, -.55, -3.45), q(1.05, -.72, -3.85), q(1.03, -1.35, -4.0), q(1.02, -1.75, -4.02), q(1.02, -1.98, -4.12)], [(.50, .62), (.42, .50), (.29, .31), (.27, .29), (.18, .19), (.21, .22), (.24, .24)], 'umber', 8)
        for e in (-1, 1): loft(k, [q(1.02 + e * .125, -1.94, -4.10), q(1.02 + e * .14, -2.16, -4.20), q(1.02 + e * .13, -2.40, -4.34)], [(.115, .24), (.125, .29), (.115, .33)], 'black', 6)
        # telinga di bawah tanduk
        loft(k, [q(.52, 1.92, -3.12), q(.92, 1.78, -3.20), q(1.22, 1.55, -3.18), q(1.42, 1.32, -3.08)], [(.10, .13), (.17, .20), (.13, .16), (.02, .02)], 'umber', 6, up=(0, .4, 1))
        # tanduk: tumbuh dari ubun-ubun, ke belakang, turun, lalu maju di samping pipi
        P = horncurl((-2.45, 1.62), 1.12, .34, 120, 1.42, .52, 1.62, 48, s, .9); ramhorn(k, [q(.30, 2.25, -3.02)] + P, .52, .10, 'horn', 15, cut=.15)
        # mata ukiran + alis pahatan (sama caranya dengan Marlin)
        D = V((s, .12, -.42)).normalized(); c = q(.47, 1.97, -3.62); dome(k, c, D, .18, .08, 'umber_dark', 9, .3); dome(k, c + D * .05, D, .115, .09, 'black', 8, .1)
        loft(k, [c + D * .07 + V(t) for t in ((s * -.02, .10, -.32), (s * .02, .24, -.02), (s * .04, .20, .34))], [(.05, .05), (.13, .08), (.05, .04)], 'umber', 6)
        loft(k, [q(.10, 1.02, -5.12), q(.17, 1.10, -5.09), q(.23, 1.16, -4.99)], [(.02, .03), (.05, .045), (.02, .02)], 'umber_dark', 5)   # lubang hidung
    # bulu leher & dada: baris ikal bersusun dari rahang ke dada
    B3 = [V(p) for p in B]; at = lambda t: B3[int(min(t, 3.999))].lerp(B3[int(min(t, 3.999)) + 1], t - int(min(t, 3.999)))
    R = lambda t: [.62, 1.02, 1.22, 1.0, .74][int(min(t, 3.999))] * (1 - (t - int(min(t, 3.999)))) + [.62, 1.02, 1.22, 1.0, .74][int(min(t, 3.999)) + 1] * (t - int(min(t, 3.999)))
    for row, (t, n, wide) in enumerate(((3.92, 5, 118), (3.45, 6, 112), (2.95, 7, 100), (2.45, 6, 78), (2.0, 4, 50), (1.66, 3, 24))):
        c = at(t); g = (at(t - .1) - at(t + .1)).normalized(); f = V((0, -g.z, g.y)); f = f if f.z < 0 else -f   # f = depan dada
        for i in range(n):
            a = math.radians(-wide + 2 * wide * (i + .5) / n) ; o = f * math.cos(a) + X * math.sin(a); lock(k, c + o * (R(t) * min(.97, .62 + t * .14)), g + o * (.10 if t > 2.2 else -.06), o, .92, .62, 'tan')
def since(k, f0):   # pohon sinar dari muka 'Paint' yang dibuat setelah indeks f0 (untuk menempelkan hiasan di permukaan ukiran)
    vs, fs = [], []
    for pts, _, _ in k.f['Paint'][f0:]: fs.append(list(range(len(vs), len(vs) + len(pts)))); vs += [V(p) for p in pts]
    return BVHTree.FromPolygons(vs, fs)
def fig_shark(k):   # hiu menerjang: moncong runcing, rahang terbuka bergusi, insang takik, sirip teal gelap
    B = [(0, -3.2, .6), (0, -2.0, -.8), (0, -.6, -2.1), (0, .65, -3.0), (0, 1.35, -3.55)]; f0 = len(k.f['Paint'])
    sculpt(k, [tap(B, [.56, 1.02, 1.26, 1.18, .98]), tap([(0, 1.35, -3.5), (0, 1.90, -4.3), (0, 2.32, -5.2), (0, 2.58, -5.95)], [.98, .78, .54, .26]), el((0, 1.72, -4.35), (.96, .40, 1.25), 19), el((0, .30, -3.05), (1.06, 1.0, .85), 0)],
           'shark_gun', [(lambda p: min(belt(B, [-20, 30, 66, 70, 60])(p), (.62 + .10 * p.z + 1.05 - p.y) * 40), 'shark_ivory')], tri=760, smooth=4, vox=.10)
    sculpt(k, [tap([(0, -.85, -2.7), (0, -.42, -3.5), (0, -.20, -4.25), (0, -.06, -4.85)], [.92, .76, .52, .30]), el((0, -.10, -4.0), (.86, .28, 1.05), 5)], 'shark_ivory', tri=360, smooth=6, vox=.10)   # rahang bawah
    T = since(k, f0)
    sculpt(k, [el((0, .72, -3.75), (.70, .78, .86), 0)], 'shark_red', tri=120, smooth=2, vox=.14); dome(k, (0, .74, -4.50), (0, 0, -1), .40, .06, 'black', 10, .2)   # daging mulut & kerongkongan
    # gusi melengkung + gigi tertanam: atas 13, bawah 11, ukurannya tak seragam
    up = lambda a: V((.77 * math.cos(a), 1.23 + .47 * math.sin(a), -3.95 - 1.36 * math.sin(a))); lo = lambda a: V((.70 * math.cos(a), .10 + .10 * math.sin(a), -3.80 - 1.10 * math.sin(a)))
    for f, n, L, w, d, G in ((up, 13, .62, .150, -1, (.70, 1., .82, .96, .88, 1., .80)), (lo, 11, .50, .130, 1, (.66, .92, .80, 1., .84, .94))):
        Q = [f(math.pi * i / 16) for i in range(17)]; loft(k, Q, [(.12, .11)] * 17, 'shark_red', 6, up=(0, 1, 0))
        for i in range(n):
            j = min(i, n - 1 - i); a = math.pi * (i + .5) / n; p = f(a); o = V((math.cos(a), 0, -math.sin(a) * .8)).normalized(); g = G[j] * (1.06 if i % 2 else .97); fang(k, p + V((0, d * .06, 0)) + o * .05, V((0, d, 0)) + o * .10, o, L * g, w * (.75 + .25 * g), .075, 'shark_ivory', .14)
    for s in (1, -1):
        m = lambda *q: V((q[0] * s, q[1], q[2]))
        for i in range(4):   # insang: celah gelap + bibir timbul di belakangnya, mengikuti badan
            for c, dz, w, h in (('black', 0., .055, .035), ('shark_gun', .13, .085, .085)):
                P = []
                for q in range(6):
                    t = q / 5; y = 1.02 - .30 * i - 1.02 * t; z = -2.62 + .33 * i + dz + .16 * math.sin(math.pi * t) + .42 * t * .4; H = T.ray_cast(m(4, y, z), m(-1, 0, 0))
                    if H[0]: P.append((H[0], H[1] if H[1].x * s > 0 else -H[1], math.sin(math.pi * (.14 + .72 * t))))
                S = []
                for q, (p, n, e) in enumerate(P):
                    t = (P[min(q + 1, len(P) - 1)][0] - P[max(q - 1, 0)][0]).normalized(); u = t.cross(n).normalized(); u = u if u.z < 0 else -u; S.append([p - n * .06 + u * w * e, p + n * h * e, p - n * .06 - u * w * e])
                for A, C, (_, n, _) in zip(S, S[1:], P):
                    for j in (0, 1): u = (A[0] - A[2]) * (1 - 2 * j); k.facet([A[j], A[j + 1], C[j + 1], C[j]], band(c), n + u)
        # mata ukiran kecil & gelap di bawah alis tebal
        D = V((s, .16, -.40)).normalized(); h = T.ray_cast(m(.6, 1.98, -4.22) + D * 3, -D)[0] or m(.8, 1.98, -4.22); c = h - D * .11
        dome(k, c, D, .20, .09, 'shark_deep', 10, .3); dome(k, c + D * .05, D, .13, .10, 'black', 8, .1)
        loft(k, [c + D * q[0] + V(q[1]) for q in ((.04, (0, .02, -.46)), (.09, (0, .19, -.10)), (-.02, (0, .22, .42)))], [(.06, .06), (.11, .11), (.04, .05)], 'shark_gun', 6)
        H = T.ray_cast(m(1.5, 2.22, -5.42), m(-1, .0, 0))[0]
        if H: loft(k, [H + m(-.03, -.05, .16), H + m(.0, .0, 0), H + m(-.04, .06, -.13)], [(.02, .03), (.045, .055), (.02, .02)], 'black', 5)   # lubang hidung
        # sirip dada menyapu ke belakang
        fin(k, [m(.85, -.62, -2.55), m(1.75, -.80, -1.95), m(2.85, -1.12, -.85), m(3.42, -1.36, .15), m(2.45, -1.18, -.35), m(1.75, -1.08, -.55), m(.85, -.96, -.95)], 'shark_deep', .26, .18)
    fin(k, [(0, 1.45, -2.65), (0, 2.45, -2.05), (0, 3.20, -1.40), (0, 3.12, -1.12), (0, 2.35, -1.28), (0, 1.60, -1.10), (0, .85, -.75), (0, -.10, -1.10), (0, .5, -2.2)], 'shark_deep', .28, .2)   # sirip punggung
def fig_lion(k):   # singa menerjang: dada dalam, kaki depan terulur, surai berlapis tebal menyapu ke belakang
    B = [(0, -3.0, .3), (0, -1.9, -.9), (0, -.6, -1.9), (0, .5, -2.45)]
    sculpt(k, [tap(B, [.72, 1.12, 1.30, 1.08]), el((0, -.45, -2.5), (.86, .95, .80)), el((.86, -.45, -2.05), (.52, .80, .72), 20), tap([(.95, -.75, -2.3), (1.18, -.95, -3.1), (1.22, -.70, -3.75), (1.20, -.66, -4.35)], [.56, .45, .35, .29]), el((1.18, -.98, -2.95), (.38, .40, .42)),
               el((1.20, -.76, -4.72), (.40, .27, .46), 8), el((1.20, -.62, -4.55), (.33, .24, .36))], 'lion_gold', tri=900, smooth=4, vox=.10)
    # kepala: tengkorak lebar, dahi miring, batang hidung lurus, moncong kotak, bibir atas tebal
    F = [p[0] for p in k.f['Paint']]; vs = [p for f in F for p in f]; at = [0]
    for f in F: at.append(at[-1] + len(f))
    body = BVHTree.FromPolygons(vs, [list(range(a, b)) for a, b in zip(at, at[1:])])
    sculpt(k, [el((0, 1.55, -3.20), (.80, .78, .80)), el((0, 1.90, -3.50), (.62, .32, .56), 14), tap([(.13, 1.92, -3.70), (.14, 1.72, -4.30), (.15, 1.58, -4.72)], [.25, .23, .22]), el((0, 1.36, -4.28), (.46, .36, .56)), el((.27, 1.26, -4.56), (.29, .32, .36)), el((.36, 1.30, -4.20), (.24, .30, .40)), el((.50, 1.36, -3.55), (.28, .36, .44)), el((.36, 1.99, -3.80), (.32, .15, .30), 14)], 'lion_gold', vox=.07, tri=860, smooth=2)
    sculpt(k, [tap([(0, .72, -3.45), (0, .44, -4.05), (0, .40, -4.42)], [.46, .38, .33]), el((.12, .37, -4.42), (.27, .27, .27))], 'lion_gold', vox=.08, tri=170, smooth=4)
    sculpt(k, [el((0, .84, -3.95), (.34, .34, .58), -14)], 'lion_maroon_dark', vox=.1, tri=80, smooth=1)   # rongga mulut
    loft(k, [(0, 1.79, -4.76), (0, 1.71, -4.95), (0, 1.57, -4.99), (0, 1.38, -4.93)], [(.15, .05), (.22, .07), (.15, .07), (.04, .05)], 'lion_iron', 8)   # hidung lebar
    for s in (1, -1):
        q = lambda x, y, z: V((s * x, y, z))
        teeth(k, [q(.25, 1.02, -4.70)], (s * .04, -1, .10), .27, .08, 'lion_ivory'); teeth(k, [q(.19, .58, -4.48)], (s * .06, 1, 0), .20, .07, 'lion_ivory')   # hanya empat taring, wajar
        D = V((s * .72, .10, -.70)).normalized(); c = q(.46, 1.74, -3.99); dome(k, c, D, .075, .05, 'lion_iron', 8, .2)   # mata ukiran kecil di bawah alis, tanpa cincin (cincin = mata boneka)
        loft(k, [q(.24, 1.80, -4.36), q(.42, 1.90, -4.20), q(.60, 1.98, -3.92), q(.70, 1.98, -3.56)], [(.06, .07), (.17, .12), (.16, .12), (.04, .05)], 'lion_gold', 6, up=(0, .3, 1))   # alis berat menukik
        loft(k, [q(.56, 1.96, -3.02), q(.76, 2.16, -3.10), q(.90, 2.30, -3.12), q(.97, 2.37, -3.10)], [(.21, .12), (.26, .13), (.21, .11), (.09, .06)], 'lion_gold', 8, up=(1, -.9, 0))   # telinga bundar, setengah tertutup surai
        for i in range(4):   # jari & cakar
            x = 1.20 + (i - 1.5) * .20; z = -5.03 + .06 * abs(i - 1.5); loft(k, [q(x, -.72, z + .30), q(x, -.72, z), q(x, -.86, z - .14)], [(.115, .14), (.12, .15), (.07, .08)], 'lion_gold', 6); loft(k, [q(x, -.84, z - .10), q(x, -.92, z - .28), q(x, -1.05, z - .38)], [(.05, .06), (.04, .045), (.01, .01)], 'lion_ivory', 5)
    # surai: massa dasar + empat baris seikat; atas & samping mekar lalu menyapu ke belakang, bawah = kalung bulu yang rebah di dada
    sculpt(k, [el((0, 1.35, -2.55), (1.16, 1.20, .72), 12), el((0, .70, -2.10), (1.24, 1.10, .80), 20)], 'lion_mane', vox=.14, tri=260, smooth=3)
    for row, (y, z, rx, ry, n, L, w, up) in enumerate(((1.42, -3.14, .80, .82, 12, 1.05, .29, .52), (1.34, -2.82, 1.0, 1.0, 12, 1.45, .36, .50), (1.14, -2.42, 1.14, 1.12, 12, 1.80, .40, .46), (.80, -2.0, 1.16, 1.12, 12, 1.95, .42, .40))):
        for i in range(n):
            a = 2 * math.pi * (i + .5 * (row % 2)) / n; sa, ca = math.sin(a), math.cos(a)
            if ca < -.55: continue
            e = V((sa, ca * .9, 0)); g = (1, .80, .91)[(i + row) % 3] * L; bk = V((0, -.32 * abs(sa) - .25 * max(0, -ca), 1)).normalized(); r = V((sa * rx, y + ca * ry, z)); P = []
            for t, o in ((0, 0), (.26, .55), (.55, .84), (.82, .92), (1, 1.18)): p = r + e * g * up * o + bk * g * t; p.z = min(p.z, -.80 if abs(p.x) < 1.15 else .6); p.y = min(p.y, 2.95); P.append(p)   # berhenti di depan tiang haluan
            surai(k, P, e * .9 - bk * .25, [w * .8, w, w * .9, w * .55], [.13, .20, .19, .11], 'lion_mane', base=.8)
    for row, (t, n, wide, L, w) in enumerate(((3.42, 7, 98, .95, .36), (2.98, 5, 84, .85, .36), (2.70, 6, 66, .95, .34), (2.36, 5, 44, 1.0, .33), (2.02, 4, 27, 1.0, .31))):
        j = min(int(t), 2); c = V(B[j]).lerp(V(B[j + 1]), t - j); g = (V(B[j]) - V(B[j + 1])).normalized(); f = V((0, g.z, -g.y)); f = f if f.z < 0 else -f
        for i in range(n):
            a = math.radians(-wide + 2 * wide * i / (n - 1)); o = f * math.cos(a) + X * math.sin(a); Lk = L * (1 if (i + row) % 2 else .84); P = []
            for q, h in ((0, -.06), (.35, .05), (.70, .06), (1, .13)): b = c + g * Lk * q; hit = body.ray_cast(b + o * 3, -o)[0]; m = max((hit - b).length, 1.0) if hit else 1.04; P.append(b + o * (min(m, 1.42) + h))   # jangan ikut naik ke kaki
            surai(k, P, o, [w * .85, w, w * .7], [.12, .17, .12], 'lion_mane', groove=False, base=.8)
    for x, y, z, L in ((0, .30, -4.28, .75), (.17, .36, -4.10, .60), (-.17, .36, -4.10, .60)): surai(k, [(x, y, z), (x * 1.3, y - L * .5, z + .02), (x * 1.1, y - L, z + .22)], (0, .1, -1), [.13, .13], [.10, .11], 'lion_mane', groove=False, base=1.)   # janggut
SCROLL['lion'] = ('lion_maroon', 'lion_gold')
def eagle_wing(k, tree):   # sayap terlipat menyapu ke belakang, tiap bulu mengikuti kulit lambung kapal itu (S / W), jadi tidak pernah terbenam
    def skin(y, z):   # sisi terluar lambung di sekitar (y, z); di atas pagar memakai pagar terdekat di bawahnya
        X_ = [h[0].x for h in (tree.ray_cast(V((30, y + a, z + b)), V((-1, 0, 0))) for a in (-.45, 0, .45) for b in (-.4, 0, .4)) if h[0]]
        if X_: return max(X_)
        for i in range(1, 9):
            h = tree.ray_cast(V((30, y - .4 * i, z)), V((-1, 0, 0)))
            if h[0]: return h[0].x
        return 0.
    grid = {(i, j): max(skin(-3 + .5 * j, -2 + .5 * i), .98) for i in range(20) for j in range(13)}   # bidang sayap: maksimum setempat lalu dihaluskan, tidak pernah di bawah kulitnya
    for _ in range(5): grid = {(i, j): max(q, sum(grid.get((i + a, j + b), q) for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9) for (i, j), q in grid.items()}
    def X_(y, z):
        u, v = min(max((z + 2) / .5, 0), 18.99), min(max((y + 3) / .5, 0), 11.99); i, j = int(u), int(v); a, b = u - i, v - j; g = lambda p, q: grid[i + p, j + q]
        return (g(0, 0) * (1 - a) + g(1, 0) * a) * (1 - b) + (g(0, 1) * (1 - a) + g(1, 1) * a) * b
    def feather(s, a, b, bow, w, off, col, tip, h, roll, cut=.78, n=7):   # a, b = (y, z) pangkal & ujung; off = (jarak pangkal, jarak ujung) dari bidang sayap
        P, O = [], []
        for i in range(n):
            t = i / (n - 1); y = a[0] + (b[0] - a[0]) * t + bow * math.sin(math.pi * t); z = a[1] + (b[1] - a[1]) * t; e = .3
            nx = V((1, -(X_(y + e, z) - X_(y - e, z)) / (2 * e), -(X_(y, z + e) - X_(y, z - e)) / (2 * e))).normalized(); p = V((X_(y, z), y, z)) + nx * (off[0] + (off[1] - off[0]) * t); P.append(V((p.x * s, p.y, p.z))); O.append(V((nx.x * s, nx.y, nx.z)))
        plume(k, P, O, w, col, tip, h, .09, roll, cut)
    g = 1.13 if k.n[-1] in 'VHG' else 1.07 if k.n[-1] in 'FT' else 1.   # haluan kapal ke-5 s.d. ke-7 lebih tumpul: lapisan bulu dijarangkan sedikit supaya tidak sebidang
    R1, R2, R3 = (17 if k.n == 'ScrollG' else 13 if g == 1 else 15, 13, 13)   # kemiringan tiap lapisan
    last = {'ScrollT': 15}.get(k.n, 13)   # haluan kapal ke-3: lapisan pangkal diputar sedikit supaya tidak sebidang dengan lapisan di bawahnya
    for s in (1, -1):
        for i in range(6): feather(s, (1.02 - .40 * i, -.9 - .02 * i), (2.05 - .66 * i - .05 * i * i * .5, 6.3 - .50 * i - .10 * i * i * .35), .26 - .05 * i, .43 - .012 * i, (.12, .20), 'eagle_char', 'eagle_brass', .13, R1)   # bulu terbang
        for i in range(6): feather(s, (1.08 - .42 * i, -1.1), (1.62 - .57 * i, 3.75 - .34 * i), .22 - .04 * i, .40, (.32 * g, .38 * g), 'eagle_ivory', None, .12, R2)   # bulu sekunder gading
        for i in range(5): feather(s, (1.06 - .46 * i, -1.35), (1.28 - .52 * i, 1.55 - .22 * i), .14 - .03 * i, .38, (.52 * g, .56 * g), 'eagle_soot', None, .11, R3)
        for i in range(4): feather(s, (.98 - .50 * i, -1.6), (1.02 - .54 * i, .20 - .12 * i), .06, .36, (.68 * g, .70 * g), 'eagle_char', None, .10, last)
        P = [(y, z) for y, z in ((.75, -2.1), (1.30, -1.35), (1.62, -.3), (1.84, .9), (1.98, 2.2))]; loft(k, [V((s * (X_(y, z) + e), y, z)) for (y, z), e in zip(P, (.0, .34, .40, .34, .24))], [(.42, .40), (.40, .36), (.33, .30), (.24, .22), (.05, .05)], 'eagle_char', 7)   # lengan sayap = tepi depan yang tebal
def fig_eagle(k):   # elang laut menukik: badan arang berbulu ukir, leher gading berumbai, paruh berkait, alis tegas, cakar terjulur
    B = [(0, -2.75, .1), (0, -1.3, -1.3), (0, .2, -2.2), (0, 1.1, -2.65)]
    sculpt(k, [tap(B, [.85, 1.16, 1.02, .50]), el((.58, -1.45, -2.0), (.46, .74, .56), 28), el((-.58, -1.45, -2.0), (.46, .74, .56), 28)], 'eagle_char', tri=420, smooth=5)
    sculpt(k, [tap([(0, .58, -2.42), (0, 1.35, -2.82), (0, 1.95, -3.2)], [1.0, .80, .63]), el((0, 2.20, -3.55), (.60, .50, .86), 6), el((0, 2.12, -4.12), (.44, .40, .46), 0), el((0, 2.52, -3.72), (.56, .14, .58), 4)], 'eagle_ivory', vox=.09, tri=560, smooth=3)
    loft(k, [(0, 2.18, -4.10), (0, 2.22, -4.42), (0, 2.17, -4.74), (0, 1.96, -5.00), (0, 1.66, -5.12), (0, 1.36, -5.06)], [(.38, .36), (.35, .35), (.28, .33), (.19, .24), (.10, .12), (.015, .02)], 'eagle_brass', 8)   # paruh atas berkait
    loft(k, [(0, 1.80, -4.0), (0, 1.76, -4.42), (0, 1.80, -4.72)], [(.31, .14), (.21, .10), (.05, .04)], 'eagle_brass', 7)
    for s in (1, -1):
        q = lambda x, y, z: V((s * x, y, z)); D = V((s, .06, -.46)).normalized(); c = q(.475, 2.26, -4.02)
        dome(k, c, D, .17, .06, 'eagle_brass', 9, .3); dome(k, c + D * .035, D, .115, .08, 'black', 8, .1)   # mata ukiran kecil
        loft(k, [c + D * .04 + V((0, *t)) for t in ((-.02, -.40), (.14, -.12), (.21, .16))] + [q(.50, 2.44, -3.52)], [(.05, .06), (.12, .09), (.10, .08), (.03, .03)], 'eagle_ivory', 6)   # alis tegas menurun ke paruh
        loft(k, [q(.29, 2.28, -4.52), q(.335, 2.31, -4.43), q(.345, 2.29, -4.32)], [(.02, .02), (.03, .045), (.02, .02)], 'black', 5)   # lubang hidung
        loft(k, [q(.62, -1.75, -2.25), q(.70, -2.12, -2.72), q(.74, -2.32, -3.02)], [(.23, .23), (.17, .17), (.21, .19)], 'eagle_brass', 7)   # kaki & cakar terjulur
        for x, l in ((-.30, .92), (.02, 1.), (.34, .92)): f = q(.74, -2.30, -3.0); loft(k, [f, f + q(x * .8, .06, -.42 * l), f + q(x * 1.25, -.02, -.80 * l), f + q(x * 1.4, -.24, -1.04 * l), f + q(x * 1.42, -.58, -1.10 * l)], [(.14, .14), (.12, .12), (.115, .12), (.075, .08), (.01, .01)], 'eagle_brass', 6)
        f = q(.74, -2.34, -2.95); loft(k, [f, f + q(0, -.22, .30), f + q(0, -.56, .32)], [(.13, .13), (.09, .10), (.01, .01)], 'eagle_brass', 6)
    A = [V(p) for p in ((0, .30, -2.28), (0, 1.35, -2.85), (0, 2.0, -3.25))]; at = lambda t: A[0].lerp(A[1], t) if t < 1 else A[1].lerp(A[2], t - 1)
    for t, n, R, L, w in ((1.30, 11, .66, .85, .50), (.92, 12, .78, .95, .54), (.52, 13, .90, 1.10, .60)):   # umbai leher tiga lapis; ganjil-genap berselang supaya bulu tengah tidak bertumpuk
        c = at(t); g = (at(max(t - .1, 0)) - at(t + .1)).normalized(); f = V((0, -g.z, g.y))
        for i in range(n): a = 2 * math.pi * (i + .5) / n; o = f * math.cos(a) + X * math.sin(a); lock(k, c + o * R, g + o * .20, o, L * (.9 + .2 * (i * 7 % 3) / 2), w, 'eagle_ivory')
    C = [V(p) for p in B]
    for u, n, wide, R, col in ((1.75, 6, 78, .98, 'eagle_soot'), (1.40, 5, 66, 1.05, 'eagle_char'), (1.05, 4, 50, 1.08, 'eagle_soot')):   # bulu dada
        i = int(u); c = C[i].lerp(C[i + 1], u - i); g = (C[i] - C[i + 1]).normalized(); f = V((0, -g.z, g.y)); f = f if f.z < 0 else -f
        for j in range(n): a = math.radians(-wide + 2 * wide * (j + .5) / n); o = f * math.cos(a) + X * math.sin(a); lock(k, c + o * R, g - o * .05, o, .95, .58, col)
WINGS = dict(eagle=eagle_wing); SCROLL['eagle'] = ('eagle_char', 'eagle_brass')
def skinned(T, c, U, W, d):   # bidang (u, v) di sekitar c dipancarkan ke kulit patung searah -d; None bila meleset
    c, U, W, d = V(c), V(U).normalized(), V(W).normalized(), V(d).normalized()
    def f(u, v): h = T.ray_cast(c + U * u + W * v + d * 3, -d); return (h[0], h[1] if h[1].dot(d) > 0 else -h[1]) if h[0] else None
    return f
def fig_bull(k):   # banteng menyeruduk: punuk & bahu besar, kepala merunduk, tanduk berujung bara, surai api, kulit arang yang retak membara
    f0 = len(k.f['Paint']); m = lambda s: (lambda x, y, z: V((s * x, y, z)))
    B = [(0, -3.0, .3), (0, -1.9, -.9), (0, -.6, -1.75), (0, .55, -2.05)]
    sculpt(k, [tap(B, [.72, 1.18, 1.42, 1.34]), el((0, 1.28, -1.80), (1.12, .98, 1.10), 22), el((.86, -.25, -2.05), (.66, 1.05, .80), 18), tap([(1.02, -.75, -2.35), (1.24, -.98, -3.05), (1.28, -.72, -3.72)], [.66, .52, .40]), el((1.27, -.70, -3.80), (.38, .38, .36))], 'bull_char', tri=760, smooth=5, vox=.11)
    sculpt(k, [el((0, 1.28, -3.05), (.80, .74, .86), -28), el((0, 1.56, -3.50), (.72, .26, .40), -30), tap([(0, 1.20, -3.55), (0, .62, -4.28), (0, .20, -4.78)], [.60, .47, .42]), el((0, .06, -4.90), (.52, .38, .36), -38), tap([(0, .50, -3.35), (0, .02, -4.05), (0, -.18, -4.55)], [.54, .40, .27]), el((.46, .78, -3.45), (.28, .46, .52), -30), el((.46, 1.42, -3.62), (.24, .17, .32), -25)], 'bull_char', tri=900, smooth=3, vox=.075)
    T = since(k, f0)
    for s in (1, -1):
        q = m(s)
        loft(k, [q(1.28, -.72, -3.72), q(1.27, -1.15, -3.98), q(1.24, -1.72, -3.92), q(1.23, -2.0, -4.02)], [(.33, .34), (.235, .26), (.22, .24), (.29, .30)], 'bull_char', 8)   # betis terlipat & kuku belah
        for e in (-1, 1): loft(k, [q(1.23 + e * .15, -1.98, -4.02), q(1.23 + e * .165, -2.24, -4.12), q(1.23 + e * .155, -2.50, -4.28)], [(.135, .28), (.15, .33), (.14, .37)], 'bull_dark', 6)
        loft(k, [q(.50, 1.62, -3.02), q(.92, 1.76, -3.03)], [(.39, .38), (.37, .36)], 'bull_iron', 9, up=(0, 1, 0))   # kerah besi pangkal tanduk
        loft(k, [q(.80, 1.72, -3.03), q(1.45, 1.80, -3.08), q(2.08, 1.96, -3.36), q(2.46, 2.30, -3.92), q(2.53, 2.72, -4.50)], [(.325,) * 2, (.31,) * 2, (.265,) * 2, (.205,) * 2, (.14,) * 2], 'bull_horn', 9, up=(0, 1, 0))
        loft(k, [q(2.53, 2.70, -4.47), q(2.46, 3.02, -4.95), q(2.30, 3.28, -5.45)], [(.133,) * 2, (.08,) * 2, (.012,) * 2], 'ember', 8, up=(0, 1, 0))
        loft(k, [q(.66, 1.36, -3.00), q(1.08, 1.24, -2.94), q(1.46, 1.10, -2.80), q(1.72, .96, -2.64)], [(.11, .14), (.17, .24), (.13, .19), (.02, .02)], 'bull_char', 7, up=(0, .5, 1))   # telinga
        D = V((s * .86, .02, -.52)).normalized(); h = T.ray_cast(q(.52, 1.16, -3.86) + D * 3, -D)[0] or q(.56, 1.16, -3.9); dome(k, h - D * .07, D, .135, .11, 'ember', 9, .2)   # mata bara kecil di bawah alis
        loft(k, [h + V(p) for p in ((s * -.06, -.02, -.34), (s * .03, .17, -.16), (s * .07, .25, .12), (s * .02, .22, .42))], [(.05, .05), (.12, .10), (.13, .11), (.04, .04)], 'bull_dark', 6)
        loft(k, [q(.15, .10, -5.25), q(.26, .16, -5.20), q(.35, .24, -5.06)], [(.035, .05), (.075, .085), (.03, .03)], 'ember', 6)   # lubang hidung membara
        for c, U, W, d, L, A, sd, w in (((.9, .95, -1.05), (0, -.72, -.55), (0, .5, -.7), (1, .12, .05), 2.2, .30, 101, .085), ((.9, -.10, -2.75), (0, -.62, .55), (0, .5, .6), (1, .0, -.25), 1.9, .28, 103, .08), ((.5, .62, -3.05), (0, -.45, -.85), (0, .8, -.4), (1, .0, -.1), 1.0, .11, 107, .05)):
            cracks(k, skinned(T, q(*c), (U[0] * s, U[1], U[2]), W, (d[0] * s, d[1], d[2])), fissure(sd, L, A, w, 8, 4), h=.06, lip='bull_dark', seg=.16)
    cracks(k, skinned(T, (0, 1.55, -3.85), (0, -.78, -.62), (1, 0, 0), (0, .55, -.85)), fissure(111, 1.15, .16, .055, 6, 3), h=.06, lip='bull_dark', seg=.14)
    hoop(k, (0, -.36, -5.22), .30, .055, (1, 0, 0), (0, 1, -.15), 'bull_bronze', 14)   # cincin hidung
    # surai api: lidah arang & merah di luar, lidah bara di tengah, dari ubun-ubun ke punggung
    for i in range(7):
        t = i / 6; y = 2.00 + .30 * math.sin(math.pi * min(1, t * 1.15)) - .30 * t; z = -3.02 + 2.1 * t; L = (.95, 1.0, .9, 1.02, .88, .8, .62)[i]
        fl = lambda x, dy, L, w, h, col: surai(k, [(a, b, min(c, -.84)) for a, b, c in [(x, y - .22 + dy, z), (x * 1.15, y + .22 * L + dy, z + .10 * L), (x * 1.2, y + .55 * L + dy, z + .42 * L), (x * 1.05, y + .74 * L + dy, z + .86 * L), (x * .9, y + 1.02 * L + dy, z + 1.18 * L)]], (0, .55, -.85), [w * .8, w, w * .72, w * .42], [h, h * 1.2, h, h * .7], col, both=True, groove=False)
        fl(0, 0, L, .20, .17, 'ember')
        for s in (1, -1): fl(s * .27, -.10, L * .86, .22, .17, 'bull_red'); fl(s * .52, -.24, L * .72, .24, .17, 'bull_dark')
SCROLL['bull'] = ('bull_dark', 'bull_red')
def fig_lantern(k):   # gadis pembawa lentera, patung kayu ukir: wajah tenang bermata terpejam, rambut & jubah tersapu ke belakang, kedua tangan mengangkat lentera
    f0 = len(k.f['Paint']); m = lambda s: (lambda x, y, z: V((s * x, y, z)))
    sculpt(k, [tap([(0, -3.5, .3), (0, -2.3, -.75), (0, -1.1, -1.55), (0, -.15, -2.05)], [.62, 1.02, .90, .56]), tap([(0, -.15, -2.05), (0, .55, -2.28), (0, .95, -2.42)], [.54, .60, .46]), el((.40, .92, -2.42), (.34, .27, .32)), el((0, .55, -2.52), (.50, .42, .34))], 'lan_robe', tri=620, smooth=4, vox=.09)
    T = since(k, f0)
    # leher, kepala, wajah
    sculpt(k, [tap([(0, 1.0, -2.48), (0, 1.75, -2.72)], [.25, .21])], 'lan_skin', tri=70, smooth=2, vox=.07)
    f1 = len(k.f['Paint']); sculpt(k, [el((0, 2.36, -2.92), (.47, .55, .50)), el((0, 2.08, -3.12), (.34, .36, .30)), el((0, 1.88, -3.24), (.17, .13, .15)), el((.20, 2.16, -3.26), (.15, .14, .13)), el((0, 2.50, -3.22), (.36, .20, .19)), tap([(0, 2.44, -3.40), (0, 2.18, -3.50)], [.055, .085])], 'lan_skin', tri=640, smooth=2, vox=.045); F = since(k, f1)
    for s in (1, -1):
        q = m(s); P = lambda x, y, o: (lambda h: (h if h else q(x, y, -3.4)) + V((0, 0, -o)))(F.ray_cast(q(x, y, -6), V((0, 0, 1)))[0])
        loft(k, [P(.085, 2.335, .012), P(.17, 2.295, .03), P(.26, 2.300, .025), P(.335, 2.345, .01)], [(.012, .010), (.022, .016), (.022, .016), (.010, .010)], 'lan_line', 5)   # garis mata terpejam
        loft(k, [P(.09, 2.37, .0), P(.19, 2.375, .035), P(.30, 2.385, .0)], [(.03, .03), (.06, .045), (.03, .03)], 'lan_skin', 6, up=(0, 1, 0))   # kelopak
        loft(k, [P(.07, 2.49, .02), P(.19, 2.545, .03), P(.35, 2.50, .0)], [(.018, .014), (.026, .018), (.008, .010)], 'lan_hair', 5)   # alis
    P = lambda x, y, o: (F.ray_cast(V((x, y, -6)), V((0, 0, 1)))[0] or V((x, y, -3.45))) + V((0, 0, -o))
    loft(k, [P(-.125, 1.995, .0), P(-.05, 2.012, .03), P(0, 2.0, .03), P(.05, 2.012, .03), P(.125, 1.995, .0)], [(.012, .010), (.022, .022), (.018, .022), (.022, .022), (.012, .010)], 'lan_hair', 5, up=(0, 1, 0)); loft(k, [P(-.09, 1.965, .0), P(0, 1.945, .028), P(.09, 1.965, .0)], [(.012, .010), (.028, .022), (.012, .010)], 'lan_hair', 5, up=(0, 1, 0))
    # rambut: tudung dasar + tiga lapis helai bergelombang ke belakang
    sculpt(k, [el((0, 2.58, -2.66), (.60, .54, .56)), el((0, 2.25, -2.42), (.56, .66, .48)), el((.44, 2.30, -2.82), (.13, .42, .26))], 'lan_hair', tri=240, smooth=2, vox=.09)
    for row, (n, r, z0, L, w, a1) in enumerate(((7, .49, -2.86, 2.25, .25, 96), (8, .56, -2.50, 2.75, .27, 122), (7, .50, -2.25, 2.95, .28, 128))):
        for i in range(n):
            a = math.radians(-a1 + 2 * a1 * i / (n - 1)); e = V((math.sin(a), math.cos(a), 0)); g = L * (1, .84, .94)[(i + row) % 3]; c = V((0, 2.42 - .16 * row, z0)); Q = []
            for t, o, wv in ((0, 0, 0), (.16, .07, 0), (.38, .10, .10), (.60, .13, -.07), (.80, .24, .05), (1, .32, .20)): p = c + e * (r + o * (1 + .25 * row)) + V((0, wv - .42 * t * (1 - .5 * math.cos(a)), g * t)); p.z = min(p.z, -.82 if abs(p.x) < 1.15 else .6); p.y = min(p.y, 3.05); Q.append(p)
            surai(k, Q, e, [w * .8, w, w, w * .85, w * .5], [.13, .17, .16, .14, .09], 'lan_hair', base=.8)
    for s in (1, -1): q = m(s); surai(k, [q(.30, 2.80, -3.14), q(.46, 2.48, -3.22), q(.52, 2.05, -3.12), q(.60, 1.60, -2.88), q(.78, 1.20, -2.80)], (s, .1, -.6), [.13, .15, .15, .11], [.09, .11, .11, .08], 'lan_hair', base=.8)   # helai yang membingkai wajah
    Z = [V((math.sin(a) * .575, 2.70 + .05 * math.cos(a), -2.86 - math.cos(a) * .56)) for a in [math.radians(-100 + 200 * i / 12) for i in range(13)]]; loft(k, Z, [(.055, .035)] * 13, 'lan_brass', 6, up=(0, 1, 0))   # mahkota tipis & permata menyala
    c = V((0, 2.78, -3.46)); loft(k, [c + V((0, -.16, .04)), c + V((0, 0, -.01)), c + V((0, .30, .06))], [(.04, .04), (.15, .07), (.01, .01)], 'lan_brass', 6); dome(k, c + V((0, .01, -.06)), (0, .1, -1), .075, .06, 'amber', 8, .05)
    for s in (1, -1): q = m(s); loft(k, [q(.20, 2.76, -3.40), q(.24, 2.90, -3.40), q(.27, 3.04, -3.36)], [(.05, .04), (.05, .035), (.01, .01)], 'lan_brass', 5)
    # lentera & kedua tangan: kanan memegang gelang di atas, kiri menopang alasnya
    C = V((0, .40, -4.55)); lamp(k, C, 1.02, 'lan_brass', 'amber')
    for s, arm, hand in ((1, [(.58, .92, -2.46), (1.04, .50, -3.02), (1.00, .78, -3.70), (.50, 1.34, -4.24)], (.16, 1.55, -4.53)), (-1, [(.58, .90, -2.46), (1.02, .10, -2.85), (.94, -.42, -3.42), (.46, -.50, -4.06)], (.12, -.47, -4.43))):
        q = m(s); A = [q(*p) for p in arm]; H = q(*hand)
        loft(k, [A[0], A[0].lerp(A[1], .55), A[1], A[1].lerp(A[2], .6), A[2]], [(.30, .32), (.32, .33), (.30, .32), (.34, .38), (.42, .48)], 'lan_robe', 9); d = (A[3] - A[2]).normalized(); loft(k, [A[2] - d * .13, A[2] + d * .13], [(.45, .51), (.45, .51)], 'lan_brass', 9)   # lengan jubah lebar bermanset kuningan
        loft(k, [A[2], A[2].lerp(A[3], .6), A[3]], [(.20, .20), (.17, .17), (.125, .125)], 'lan_skin', 8); w = (H - A[3]); loft(k, [A[3] - w * .1, A[3] + w * .45, H], [(.12, .11), (.16, .10), (.12, .08)], 'lan_skin', 8)
        for i in range(4):   # jari
            if s > 0: o = V((-.02 - .0 * i, .05 - .085 * i * 0, 0)); b = H + V((.02, .02, -.13 + .085 * i)); loft(k, [b, b + V((-.15, .06, 0)), b + V((-.22, -.05, 0)), b + V((-.14, -.13, 0))], [(.045, .042)] * 3 + [(.03, .03)], 'lan_skin', 5, up=(0, 0, 1))
            else: b = H + V((.02, .03, -.15 + .10 * i)); loft(k, [b, b + V((.17, .02, -.01)), b + V((.32, .07, -.02))], [(.05, .04), (.046, .04), (.028, .028)], 'lan_skin', 5, up=(0, 0, 1))
    # ikat pinggang, selempang, & lipatan jubah yang mengalir ke belakang
    Y = [(0, -.12, -2.04), (0, .04, -2.11)]; loft(k, [V(Y[0]) + V((0, -.06, .03)), V(Y[1]) + V((0, .06, -.03))], [(.64, .62), (.655, .635)], 'lan_brass', 14); dome(k, (0, -.02, -2.66), (0, .1, -1), .17, .10, 'lan_brass', 8, .1); dome(k, (0, -.01, -2.75), (0, .1, -1), .09, .07, 'amber', 8, .05)
    G = [V(p) for p in ((0, -.2, -2.03), (0, -1.1, -1.55), (0, -2.3, -.75), (0, -3.3, .15))]
    for i in range(13):
        a = math.radians(-118 + 236 * i / 12); e0 = V((math.sin(a), 0, -math.cos(a))); Q = []; g = (1, .88, .95)[i % 3]
        for t, r, fl in ((0, .50, 0), (.22, .74, .02), (.48, .98, .10), (.74, 1.06, .34), (1, 1.02, .85)): x = t * 2.9 * g; j = min(int(x), 2); c = G[j].lerp(G[j + 1], x - j); Q.append(c + V((e0.x * (r + fl * .55), e0.z * -.25 * r * (1 - t), e0.z * r)) + V((0, .10 * fl, fl * .9)))
        surai(k, Q, (e0.x, -.35, e0.z), [.17, .25, .29, .20], [.11, .17, .20, .14], ('lan_robe', 'lan_navy')[i % 2], groove=i % 2 == 0, base=.7)
    for s in (1, -1): q = m(s); surai(k, [q(.34, 1.16, -2.60), q(.30, .80, -2.90), q(.16, .36, -2.86), q(.02, .04, -2.68)], (s * .25, .1, -1), [.10, .12, .11], [.07, .08, .07], 'lan_ivory', groove=False, base=.8)   # kerah gading menyilang
SCROLL['lantern'] = ('lan_navy', 'lan_brass')
def build(name):
    k = FK('Figurehead', 2); globals()['fig_' + name](k); shift(k); k.done()
    for w in 'SW': scroll(w, *SCROLL[name])

# ---------- pratinjau: enam sudut, lalu terpasang di haluan kedua kapal
def ship(w):
    parts = dict(S=('Hull_',), W=('Hull_', 'SideSail_')).get(w, ('Hull_', 'Sail_')); out = []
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
