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


SETS = dict(marlin=build_marlin, ironbound=build_ironbound, navalbrass=build_navalbrass, gilded=build_gilded)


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
