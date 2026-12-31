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
SCROLL = dict(turtle=('trim', 'shell_bronze'), marlin=('navy', 'white'), ram=('umber', 'brass_old'))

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
