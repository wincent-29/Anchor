# Peluru meriam (Cannonball, radius = 1.2, titik asal di pusat bola) untuk set komponen kapal.
# Mesh: Cannonball_Paint. Dijalankan lewat ship_set.py.
import math
from ship_sets_kit import *

CHECK = ('Cannonball',)
FWD['cannonball'] = (0, 0, -1)
G = 'Paint'


def _sphere_runs(k, runs, n=28):
    """Satu permukaan putar menerus berporos X (arah tembak/simetri) supaya sabuk & bola tanpa celah & bebas z-fighting.
    runs = [(warna, [(x, r), ...])] dengan x dari -1.2 ke +1.2.
    """
    M = lambda x, r, t: V((x, r * math.cos(t), r * math.sin(t)))
    wave = lambda i: .22 + .56 * abs((i * .13) % 2 - 1)
    for col, prof in runs:
        b = band(col)
        for (x0, r0), (x1, r1) in zip(prof, prof[1:]):
            for i in range(n):
                a, e = [2 * math.pi * (q + .5) / n for q in (i, i + 1)]
                m = (a + e) / 2
                P = [M(x0, r0, a), M(x1, r1, a), M(x1, r1, e), M(x0, r0, e)]
                dx, dr = x1 - x0, r1 - r0
                o = V((-dr, math.cos(m) * dx, math.sin(m) * dx))
                U = [k.uv(G, x0 + 2, wave(i), b), k.uv(G, x1 + 2, wave(i), b),
                     k.uv(G, x1 + 2, wave(i + 1), b), k.uv(G, x0 + 2, wave(i + 1), b)]
                q = [0, 1, 2] if r0 < 1e-5 else [0, 1, 3] if r1 < 1e-5 else [0, 1, 2, 3]
                k.face(G, [P[j] for j in q], [U[j] for j in q], o, smooth=True)


def _arc(x0, x1, R=1.2, steps=8):
    """Titik (x, r) sepanjang busur lingkaran jari-jari R dari x0 ke x1."""
    a0 = math.asin(max(-1.0, min(1.0, x0 / R)))
    a1 = math.asin(max(-1.0, min(1.0, x1 / R)))
    pts = []
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        x = R * math.sin(a)
        r = 0.0 if abs(abs(a) - math.pi / 2) < 1e-5 else R * math.cos(a)
        pts.append((x, r))
    return pts


def _dome_rivet(k, c, nrm, col, r=0.055, h=0.042, n=6):
    """Paku keling kubah rendah bersegi miring (tanpa muka sejajar dengan alas -> ramping & bebas z-fighting)."""
    c = V(c)
    d = V(nrm).normalized()
    u = d.cross(V((1, 0, 0)) if abs(d.x) < 0.9 else V((0, 1, 0))).normalized()
    w = d.cross(u)
    b = band(col)
    base = [c - d * 0.015 + (u * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n)) * r for i in range(n)]
    tip = c + d * h
    for i in range(n):
        j = (i + 1) % n
        mid = (base[i] + base[j] + tip) / 3
        k.facet([base[i], base[j], tip], b, mid - c)


def _ridge_strip(k, pts, col, half_w=0.032, h=0.032):
    """Garis ukiran/inlay berpunggung segitiga rendah (muka miring 45 deg -> ramping & bebas z-fighting)."""
    b = band(col)
    L, R_, T = [], [], []
    for i, p in enumerate(pts):
        p = V(p)
        nrm = p.normalized()
        tan = (V(pts[min(i + 1, len(pts) - 1)]) - V(pts[max(i - 1, 0)])).normalized()
        side = tan.cross(nrm).normalized()
        L.append(p - nrm * 0.012 - side * half_w)
        R_.append(p - nrm * 0.012 + side * half_w)
        T.append(p + nrm * h)
    for i in range(len(pts) - 1):
        k.facet([L[i], L[i + 1], T[i + 1], T[i]], b, (L[i] + T[i]) * 0.5 - V(pts[i]) + V(pts[i]).normalized() * 0.1)
        k.facet([T[i], T[i + 1], R_[i + 1], R_[i]], b, (R_[i] + T[i]) * 0.5 - V(pts[i]) + V(pts[i]).normalized() * 0.1)
    k.facet([L[0], T[0], R_[0]], b, V(pts[0]) - V(pts[1]))
    k.facet([R_[-1], T[-1], L[-1]], b, V(pts[-1]) - V(pts[-2]))


def build_marlin(k):
    """Bola baja biru gelap (blued steel, r = 1.2) bersabuk baja perak tipis + 12 paku keling rata."""
    R, w = 1.2, .13
    r_w = math.sqrt(R * R - w * w)
    runs = [
        ('blued', _arc(-R, -w, R, 9)),
        ('steel', [(-w, r_w), (-w * .78, R + .026), (w * .78, R + .026), (w, r_w)]),
        ('blued', _arc(w, R, R, 9)),
    ]
    _sphere_runs(k, runs, n=28)
    for i in range(12):
        a = 2 * math.pi * i / 12
        d = V((0, math.cos(a), math.sin(a)))
        _dome_rivet(k, d * (R + .024), d, 'steel', r=.042, h=.028)


def build_ram(k):
    """Bola besi tempa gelap (r = 1.2) + alur tengah tipis + 2 gelang kuningan matte berpaku keling."""
    R, a, b, h = 1.2, .27, .45, .03   # gelang di x = a..b
    r = lambda x: math.sqrt(R * R - x * x)
    ring = lambda s: [(s * a, r(a)), (s * (a + .025), r(a + .025) + h), (s * (b - .025), r(b - .025) + h), (s * b, r(b))]
    runs = [('iron_warm', _arc(-R, -b, R, 8)), ('brass_old', ring(-1)[::-1]), ('iron_warm', _arc(-a, -.045, R, 3)),
            ('black', [(-.045, r(.045)), (-.02, R - .03), (.02, R - .03), (.045, r(.045))]),
            ('iron_warm', _arc(.045, a, R, 3)), ('brass_old', ring(1)), ('iron_warm', _arc(b, R, R, 8))]
    _sphere_runs(k, runs, n=28)
    m = (a + b) / 2
    for s in (-1, 1):
        for i in range(10):
            t = 2 * math.pi * (i + (s > 0) * .5) / 10; d = V((s * m, r(m) * math.cos(t), r(m) * math.sin(t))).normalized()
            _dome_rivet(k, d * (R + h - .004), d, 'brass_old', r=.046, h=.034)


def build_shark(k):
    """Bola gunmetal (r = 1.2): sabuk baja tengah bergerigi dangkal + dua garis merah tua di alur, 10 paku keling."""
    R, w, g, a, b = 1.2, .15, .10, .335, .385   # setengah lebar sabuk, panjang gerigi, garis merah a..b
    r = lambda x: math.sqrt(R * R - x * x)
    red = lambda s: [(s * a, r(a)), (s * (a + .012), r(a) + .016), (s * (b - .012), r(b) + .016), (s * b, r(b))]
    runs = [('shark_gun', _arc(-R, -b, R, 8)), ('shark_red', red(-1)[::-1]), ('shark_gun', _arc(-a, -w, R, 3)),
            ('shark_steel', [(-w, r(w)), (-w, r(w) + .030), (-w + .03, R + .034), (w - .03, R + .034), (w, r(w) + .030), (w, r(w))]),
            ('shark_gun', _arc(w, a, R, 3)), ('shark_red', red(1)), ('shark_gun', _arc(b, R, R, 8))]
    _sphere_runs(k, runs, n=28)
    n = 22; P = lambda x, q, t: V((x, q * math.cos(t), q * math.sin(t))); c = band('shark_steel')
    for s in (-1, 1):   # gerigi: punggung segitiga menurun dari bibir sabuk ke kulit bola
        for i in range(n):
            t = 2 * math.pi * (i + (s > 0) * .5) / n; h = math.pi / n * .92; x0, x1 = s * (w - .012), s * (w + g)
            A, B, T, E = P(x0, r(w) - .012, t - h), P(x0, r(w) - .012, t + h), P(x0, r(w) + .024, t), P(x1, r(w + g) - .006, t); o = P(0, 1, t)
            k.facet([A, T, E], c, o); k.facet([T, B, E], c, o)
    for i in range(10): t = 2 * math.pi * i / 10; d = P(0, 1, t); _dome_rivet(k, d * (R + .030), d, 'shark_gun', r=.045, h=.034)


def build_ironbound(k):
    """Bola besi tempa gelap (r = 1.2) dengan sambungan cetak halus di ekuator."""
    R = 1.2
    seam_w = 0.042
    r_seam = math.sqrt(R * R - seam_w * seam_w)
    runs = [
        ('iron_forged', _arc(-R, -seam_w, R, 9)),
        ('iron_dark', [(-seam_w, r_seam), (-seam_w * 0.55, R + 0.022), (seam_w * 0.55, R + 0.022), (seam_w, r_seam)]),
        ('iron_forged', _arc(seam_w, R, R, 9)),
    ]
    _sphere_runs(k, runs, n=28)


def build_navalbrass(k):
    """Bola besi gelap (r = 1.2) dengan sabuk kuningan satin rata + paku keling kubah perunggu."""
    R = 1.2
    w_in, w_out = 0.14, 0.20
    r_in = math.sqrt(R * R - w_in * w_in)
    r_out = math.sqrt(R * R - w_out * w_out)
    runs = [
        ('iron_dark', _arc(-R, -w_out, R, 8)),
        ('bronze', [(-w_out, r_out), (-w_in, r_in + 0.028)]),
        ('brass', [(-w_in, r_in + 0.028), (-w_in * 0.7, R + 0.032), (w_in * 0.7, R + 0.032), (w_in, r_in + 0.028)]),
        ('bronze', [(w_in, r_in + 0.028), (w_out, r_out)]),
        ('iron_dark', _arc(w_out, R, R, 8)),
    ]
    _sphere_runs(k, runs, n=28)
    for i in range(8):
        a = 2 * math.pi * i / 8
        d = V((0, math.cos(a), math.sin(a)))
        _dome_rivet(k, d * (R + 0.032), d, 'bronze', r=0.055, h=0.038)


def build_gilded(k):
    """Bola baja gelap (r = 1.2) dengan sabuk gold-plated, cincin apit, & ukiran garis meridian emas halus."""
    R = 1.2
    w0, w1, w2, w3 = 0.11, 0.18, 0.24, 0.30
    r_at = lambda x: math.sqrt(max(0.0, R * R - x * x))
    runs = [
        ('steel_dark', _arc(-R, -w3, R, 7)),
        ('gold_satin', [(-w3, r_at(w3)), (-w2, r_at(w2) + 0.020), (-w1, r_at(w1))]),
        ('steel_dark', [(-w1, r_at(w1)), (-w0, r_at(w0))]),
        ('gold_plate', [(-w0, r_at(w0)), (-w0 * 0.75, R + 0.034), (w0 * 0.75, R + 0.034), (w0, r_at(w0))]),
        ('steel_dark', [(w0, r_at(w0)), (w1, r_at(w1))]),
        ('gold_satin', [(w1, r_at(w1)), (w2, r_at(w2) + 0.020), (w3, r_at(w3))]),
        ('steel_dark', _arc(w3, R, R, 7)),
    ]
    _sphere_runs(k, runs, n=28)
    # 4 garis meridian ukir emas halus bertemu rapi di kutub & sabuk
    for side in (-1, 1):
        for i in range(4):
            ang = math.pi * i / 2
            pts = []
            for j in range(9):
                a = math.radians(15 + 75 * j / 8) * side
                pts.append(V((R * math.sin(a), R * math.cos(a) * math.cos(ang), R * math.cos(a) * math.sin(ang))))
            _ridge_strip(k, pts, 'gold_satin', half_w=0.028, h=0.028)
        # Tutup kutub kecil menyatukan ujung garis meridian
        _dome_rivet(k, V((side * R, 0, 0)), V((side, 0, 0)), 'gold_plate', r=0.11, h=0.035, n=8)


def build_turtle(k):
    """Bola besi berpelat segi enam rata (42 sisik, r = 1.2) & paku keling perunggu: satu kulit tertutup, sambungan perunggu sedikit lebih rendah."""
    R, LOW = 1.2, 1.165
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    bm.normal_update()
    mids = {f: f.calc_center_median().normalized() for f in bm.faces}
    inner = {}   # (sisik, muka) -> arah titik tepi pelat
    for v in bm.verts:
        c = v.co.normalized()
        ring = [v.link_loops[0]]
        while len(ring) < len(v.link_faces):
            ring.append(ring[-1].link_loop_prev.link_loop_radial_next)
        for l in ring:
            inner[v, l.face] = mids[l.face].lerp(c, .09).normalized()
        P = [inner[v, l.face] for l in ring]
        top = [p.lerp(c, .07).normalized() * R for p in P]
        plate = 'shell_iron'
        for i in range(len(P)):
            j = (i + 1) % len(P)
            k.facet([top[i], top[j], c * R], band(plate), c, True)
            k.facet([P[i] * LOW, P[j] * LOW, top[j], top[i]], band(plate), P[i] + P[j])
        if len(P) == 6:
            for p in P[::2]:
                d = p.lerp(c, .26).normalized()
                _dome_rivet(k, d * (R - .012), d, 'shell_bronze', r=.045, h=.03, n=5)
    b = band('shell_bronze')
    for e in bm.edges:   # celah
        (f, g), (v, w) = e.link_faces, e.verts
        k.facet([inner[v, f] * LOW, inner[v, g] * LOW, inner[w, g] * LOW, inner[w, f] * LOW], b, v.co + w.co, True)
    for f in bm.faces:
        k.facet([inner[v, f] * LOW for v in f.verts], b, mids[f], True)
    bm.free()


def build_eagle(k):
    """Bola baja hitam satin (r = 1.2): dua cincin baja beralur kuningan + empat alur kuningan melintang di tengah."""
    R = 1.2
    r = lambda x: math.sqrt(R * R - x * x)
    ring = lambda s: [(s * .56, r(.56)), (s * .585, r(.585) + .028), (s * .735, r(.735) + .028), (s * .76, r(.76))]
    line = lambda s: [(s * .49, r(.49)), (s * .505, r(.505) + .012), (s * .55, r(.55) + .012), (s * .56, r(.56))]
    runs = [('eagle_iron', _arc(-R, -.76, R, 5)), ('eagle_steel', ring(-1)[::-1]), ('eagle_brass', line(-1)[::-1]), ('eagle_iron', _arc(-.49, .49, R, 8)),
            ('eagle_brass', line(1)), ('eagle_steel', ring(1)), ('eagle_iron', _arc(.76, R, R, 5))]
    _sphere_runs(k, runs, n=28)
    for i in range(4):
        t = math.pi * i / 2 + math.pi / 4
        _ridge_strip(k, [(x, r(x) * math.cos(t), r(x) * math.sin(t)) for x in (-.49, -.33, -.16, 0, .16, .33, .49)], 'eagle_brass', half_w=.034, h=.02)


SETS = dict(eagle=build_eagle,shark=build_shark,turtle=build_turtle, marlin=build_marlin, ram=build_ram, ironbound=build_ironbound, navalbrass=build_navalbrass, gilded=build_gilded)


def build_lion(k):
    """Bola besi tempa (r = 1.2) bersabuk, bertali, & bertutup emas tua; celah sempit bara tua yang cekung. Satu kulit tertutup."""
    R, LOW, UP = 1.2, 1.155, 1.235
    lat = [(0, 'B'), (7.5, 'B'), (9.5, 'P'), (21, 'P'), (33, 'P'), (34.2, 'G'), (36.4, 'G'), (37.6, 'P'), (49, 'P'), (60, 'P'), (62, 'B'), (76, 'B'), (90, 'B')]
    lat = [(-a, c) for a, c in lat[:0:-1]] + lat   # sudut dari sabuk ke kutub sumbu x
    lon = [(q * 90 + a, c) for q in range(4) for a, c in ((-3.6, 'S'), (3.6, 'S'), (6, 'P'), (25, 'P'), (43.2, 'P'), (44.2, 'G'), (46.2, 'G'), (47.2, 'P'), (65, 'P'), (84, 'P'))]
    lon.append((lon[0][0] + 360, 'S'))
    def at(p, q): a, b = math.radians(p[0]), math.radians(q[0]); r = UP if 'B' == p[1] or q[1] == 'S' else LOW if 'G' in (p[1], q[1]) else R; return V((math.sin(a), math.cos(a) * math.cos(b), math.cos(a) * math.sin(b))) * r
    for p, u in zip(lat, lat[1:]):
        for q, w in zip(lon, lon[1:]):
            c = 'lion_gold' if 'B' in (p[1], u[1]) or 'S' in (q[1], w[1]) else 'lion_ember' if p[1] == u[1] == 'G' or q[1] == w[1] == 'G' else 'lion_iron'
            F = [at(p, q), at(p, w), at(u, w), at(u, q)]; F = F[1:] if p[0] == -90 else F[:3] if u[0] == 90 else F
            m = sum(F, V((0, 0, 0))); flat = p[1] == u[1] and q[1] == w[1]
            for f in ([F] if len(F) == 3 else [F[:3], [F[0], F[2], F[3]]]): k.facet(f, band(c), m, flat)
    for i in range(12):
        a = 2 * math.pi * (i + .5) / 12; d = V((0, math.cos(a), math.sin(a))); _dome_rivet(k, d * (UP - .003), d, 'lion_gold_dark', r=.05, h=.032)


SETS['lion'] = build_lion


def build_bull(k):
    """Bola besi arang (r = 1.2) penuh retakan halus menyala; kulit bolanya utuh, retakan hanya menonjol 0,03."""
    _sphere_runs(k, [('bull_gun', _arc(-1.2, 1.2, 1.2, 18))], n=28)
    for i, (rx, ry, rz) in enumerate(((0, 0, 10), (70, 20, 100), (140, -30, 200), (200, 40, 300), (265, 10, 60), (320, -20, 160), (95, 90, 20), (275, 90, 200))):
        M = Matrix.Rotation(math.radians(rx), 3, 'X') @ Matrix.Rotation(math.radians(ry), 3, 'Y') @ Matrix.Rotation(math.radians(rz), 3, 'Z')
        def at(u, v, M=M): a, b = (u - .8) / 1.2, v / 1.2; n = M @ V((math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b))); return n * 1.2, n
        cracks(k, at, fissure(80 + i, 1.6, .22, .050, 7, 3), h=.03, seg=.14)
def build_lantern(k):
    """Bola besi biru tua (r = 1.2) di dalam sangkar tiga sabuk kuningan rata; garis cahaya tipis mengapit tiap sabuk."""
    R = 1.2; r = lambda x: math.sqrt(R * R - x * x); _sphere_runs(k, [('lan_navy', _arc(-R, -.10, R, 9)), ('lan_brass', [(-.10, r(.10)), (-.08, R + .034), (.08, R + .034), (.10, r(.10))]), ('lan_navy', _arc(.10, R, R, 9))], n=28)
    for s in (-1, 1):
        o = .20 * s; _ridge_strip(k, [(o, r(o) * math.cos(t), r(o) * math.sin(t)) for t in [2 * math.pi * i / 36 for i in range(37)]], 'amber', half_w=.05, h=.02)
        for q in range(4):   # dua sabuk tegak = empat busur per sisi, mulai di luar garis cahaya sabuk tengah
            t = math.pi * q / 2 + math.pi / 4; A = [math.radians(16 + 66 * i / 10) for i in range(11)]; d = V((0, math.cos(t), math.sin(t))); w = V((0, -math.sin(t), math.cos(t)))
            arc = lambda e: [(V((s, 0, 0)) * math.sin(a) + d * math.cos(a) * math.cos(e / math.cos(a) * .9 if math.cos(a) > .3 else 0) + w * (e if math.cos(a) > .3 else e * math.cos(a) / .3)).normalized() * R for a in A]
            _ridge_strip(k, arc(0), 'lan_brass', half_w=.075, h=.034)
            for e in (-1, 1): _ridge_strip(k, arc(e * .15)[1:-2], 'amber', half_w=.04, h=.02)
        _dome_rivet(k, V((s * R, 0, 0)), V((s, 0, 0)), 'lan_brass', r=.20, h=.05, n=8)


SETS.update(bull=build_bull, lantern=build_lantern)


def build(name):
    if name not in SETS:
        return
    k = SK('Cannonball', 7)
    SETS[name](k)
    k.done()


def preview(name):
    if name not in SETS:
        return
    six('cannonball', 'Cannonball', ((3.2, 2.2, -3.4), (0, 0, 0), 58))
