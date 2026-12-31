# Kit model kapal Pirate: kayu merah, layar merah utuh, pita merah di lambung, kepala banteng (d3-d4).
# Lambung, geladak, tiang, layar, & meriam memakai skeleton_ship_kit.py. Dipakai pirate_ship.py.
# Arahan user: gagah & seram, tanpa kemewahan; POLOS: kapal terawat, bukan habis perang (tanpa tambalan, sobekan, jangkar, pelat besi, atau hiasan gantung). Bahan tambahan: Gear = PiShipGear.
import common
common.SHIP_TEX = ('PiShipWood', 'PiShipTrim')
from skeleton_ship_kit import *
from skeleton_ship_kit import _lit
MATS['Gear'] = mat('PiShipGear', 0); bpy.data.materials.remove(MATS['Glow']); MATS['Glow'] = _lit('Glow', (.95, .42, .10), 1.05)   # jendela & lentera kuning hangat
CANVAS = BONE   # baris PiShipTrim: tanduk, gigi, lambang
STEEL, BEAST, RED = range(3)   # baris PiShipGear
def tube(k, P, R, band, g='Gear', flat=1., side=None):   # batang melengkung meruncing bersegi delapan; flat = kepipihan arah `side`
    r = max(R); sweep(k, P, 2 * r * flat, 2 * r, band, g, ch=.58 * r * min(1, flat), side=side, scale=[q / r for q in R], smooth=False)
def rivet(k, p, n, r=.2, band=STEEL, g='Gear'): p, n = V(p), V(n); cyl(k, p - n * .06, p + n * r * .75, [(r, 0), (r * .55, 1), (0, 1)], band, g, 5, False)
def loft(k, R, q, band, g='Gear'):   # balok bertingkat bersudut tumpul: (z, y, setengah lebar, setengah tinggi); q = pemeta titik lokal
    F = ((-1, -1, .72, 1), (1, -1, .72, 1), (1, -1, 1, .55), (1, 1, 1, .55), (1, 1, .72, 1), (-1, 1, .72, 1), (-1, 1, 1, .55), (-1, -1, 1, .55)); A = [[q(a * w * e, h + b * t * f, z) for a, b, e, f in F] for z, h, w, t in R]; C = [q(0, h, z) for z, h, w, t in R]; L = 0
    for i in range(len(R) - 1):
        d = (C[i + 1] - C[i]).length
        for j in range(8): n = (j + 1) % 8; a, b = (.05, .95) if (A[i][j] - A[i][n]).length > .5 else (.3, .7); k.face(g, [A[i][j], A[i][n], A[i + 1][n], A[i + 1][j]], [k.uv(g, L, a, band), k.uv(g, L, b, band), k.uv(g, L + d, b, band), k.uv(g, L + d, a, band)], (A[i][j] + A[i][n]) / 2 - C[i])
        L += d
    for P, d in ((A[0], C[0] - C[1]), (A[-1], C[-1] - C[-2])): k.face(g, P, [k.uv(g, a * e, .5 + b * f * .4, band) for a, b, e, f in F], d)

class Pirate(Model):
    ports = ()
    # ---- kain: utuh, tepinya lurus
    def ragged(s, r, n, tear, a, b, c): return [0.] * (n + 1)
    def tears(s, k, nx, ny, n, keep=None): return ()
    def side(s, *a, **o): Model.side(s, *a, **{**o, 'tear': 0.})
    def band(s, i, j, nx, ny): return VOID if ny == 2 else SAIL   # bendera puncak hitam
    def emblem(s, quad, pol):   # d4: dua meriam bersilang, dicat kasar
        for g, o in ((-1, .30), (1, .46)):
            a = math.radians(90 - g * 47); d = lambda r_, q: (r_ * math.cos(a) - q * math.sin(a), r_ * math.sin(a) + q * math.cos(a)); part = lambda x0, x1, w0, w1, m: quad(d(x0, -w0), d(x1, -w1), d(x1, w1), d(x0, w0), o, m)
            part(-.94, .86, .20, .135, 5); part(.86, 1.10, .22, .22, 1); part(-1.08, -.94, .26, .26, 1); part(-1.28, -1.08, .09, .09, 1)
    # ---- lambung
    def port(s, k, c, t, y, z=1.): s.ports = (*s.ports, (t, s.D + (y - s.D) * s.k['g'], z * s.k['g'])); Model.port(s, k, c, t, y, z)
    def paintband(s, k, t0=.012, t1=.985):   # pita kayu merah di antara dua lis; terputus di lubang meriam. Dipanggil setelah semua port()
        d0, d1 = s.rail + .5, s.rail + .5 + .30 * s.D - dict(M=.4, G=.55).get(s.key, 0); hits = [(t - (1.05 * z + .26) / s.L, t + (1.05 * z + .26) / s.L) for t, y, z in s.ports if s.top(t) - d1 < y + 1.05 * z and s.top(t) - d0 > y - 1.05 * z]
        runs = []; a = t0
        for p, q in sorted(hits):
            if p > a: runs.append((a, p))
            a = max(a, q)
        runs.append((a, t1))
        for sd in (-1, 1):
            for a, b in runs:
                T = sorted({a, b} | {t for t in s.ts if a + .001 < t < b - .001}); T = sorted(set(T) | {(p + q) / 2 for p, q in zip(T, T[1:])}); R = 3; at = lambda t, f: s.Q(t, s.b(t, s.top(t) - d1 + (d1 - d0) * f), sd, .15)
                for p, q in zip(T, T[1:]):
                    for r in range(R): k.face('Gear', [at(p, r / R), at(q, r / R), at(q, (r + 1) / R), at(p, (r + 1) / R)], [k.uv('Gear', s.z(t), .04 + .92 * f, RED) for t, f in ((p, r / R), (q, r / R), (q, (r + 1) / R), (p, (r + 1) / R))], s.N((p + q) / 2, s.b(p, s.top(p) - d0), sd), True)
    # ---- kepala haluan
    def bull(s, k, y, c):   # kepala banteng kayu gelap berpelat besi, menggeram, bercincin hidung (user: tanpa meriam di mulut)
        c *= s.k['c']; m = SK('tmp', 5); o = s.stem(y, -.25 * c); q = lambda x, h, z: o + V((x, h, -z)) * c; shell(m, o, (1.12 * c, 1.12 * c, 1.25 * c), 0, 180, 5, BEAST, 'Gear', 8, 16)
        loft(m, [(.25, .56, 1.12, .72), (.95, .42, .92, .66), (1.70, .16, .72, .54), (2.10, .06, .90, .56), (2.50, .00, .80, .42)], q, BEAST)   # moncong atas melebar di hidung
        loft(m, [(.25, -.92, .92, .34), (1.2, -1.06, .72, .24), (1.95, -1.00, .70, .20), (2.2, -.92, .54, .13)], q, BEAST)   # rahang bawah
        loft(m, [(.3, -.62, .74, .30), (1.75, -.66, .50, .24)], q, VOID, 'Trim')   # rongga mulut
        loft(m, [(.15, 1.18, .84, .22), (.95, 1.06, .60, .16), (1.75, .69, .34, .13), (1.98, .60, .12, .08)], q, STEEL)   # pelat dahi meruncing ke hidung
        for d in (-1, 1):
            for z, h in ((.42, 1.36), (.78, 1.27), (1.2, 1.09)): rivet(m, q(d * .32, h - .04, z), (0, 1, 0), .11 * c, IRON, 'Trim')
            e, n = q(d * .90, .66, 1.0), V((d * .88, .06, -.47)).normalized(); cyl(m, e - n * .1 * c, e + n * .32 * c, [(.27 * c, 0), (.25 * c, .75), (.15 * c, 1), (0, 1)], RED, 'Gear', 9)
            tube(m, [q(d * 1.20, 1.24, .30), q(d * 1.18, 1.04, .90), q(d * .92, .72, 1.45), q(d * .68, .56, 1.72)], [.16 * c, .25 * c, .19 * c, .04 * c], FRAME, 'Hull', side=UP)   # alis menukik
            e = q(d * .82, .10, 2.24); n = V((d * .9, 0, -.44)).normalized(); cyl(m, e - n * .1 * c, e + n * .14 * c, [(.20 * c, 0), (.17 * c, 1), (0, 1)], VOID, 'Trim', 8)   # lubang hidung
            for z in (.95, 1.45, 1.92): p = q(d * .58, -.90, z); cyl(m, p, p + V((d * .02, .44, 0)) * c, [(.14 * c, 0), (.10 * c, .5), (0, 1)], CANVAS, 'Trim', 6, False)
            for z in (1.2, 1.7): p = q(d * .60, -.28, z); cyl(m, p, p - V((0, .40, 0)) * c, [(.12 * c, 0), (.08 * c, .5), (0, 1)], CANVAS, 'Trim', 6, False)
        s.embed(k, m)
        for d in (-1, 1):
            tube(k, [q(d * .70, .86, .05), q(d * 1.60, 1.16, .0), q(d * 2.10, 1.18, .22), q(d * 2.50, 1.27, .75), q(d * 2.68, 1.44, 1.42), q(d * 2.43, 2.00, 2.25)], [.50 * c, .47 * c, .42 * c, .34 * c, .24 * c, .03], CANVAS, 'Trim')   # tanduk ke depan
            tube(k, [q(d * .80, .89, .05), q(d * 1.28, 1.06, .02)], [.60 * c, .58 * c], IRON, 'Trim'); tube(k, [q(d * 2.60, 1.36, 1.10), q(d * 2.69, 1.46, 1.45), q(d * 2.40, 2.06, 2.38)], [.335 * c, .275 * c, .03], STEEL)
        sweep(k, [q(.42 * math.sin(a), -.48 - .42 * math.cos(a), 2.52) for a in [i * math.pi / 7 for i in range(15)]], .15 * c, .15 * c, IRON, 'Trim', side=(0, 0, 1), ch=.04 * c)   # cincin hidung
def barrel_(k, x, y, z, c):   # tong & peti muatan di geladak
    cyl(k, (x, y, z), (x, y + 2.4 * c, z), [(0, 0), (.76 * c, 0), (.95 * c, .3), (.95 * c, .7), (.76 * c, 1), (.66 * c, 1), (.66 * c, .95), (0, .95)], LIGHT, n=10)
    for f in (.16, .74): cyl(k, (x, y + 2.4 * c * f, z), (x, y + 2.4 * c * (f + .10), z), [(.8 * c, 0), (1.04 * c, .05), (1.04 * c, .95), (.8 * c, 1)], IRON, 'Trim', 10, vert=False)
def crate_(k, x, y, z, c):
    y -= .14
    k.box((x, y + 1.05 * c, z), UP, X, 1.6 * c, 1.8 * c, 1.8 * c, LIGHT2, 'Hull', ch=.05)
    for a in (-1, 1):
        for b in (-1, 1): bar(k, (x + a * .88 * c, y, z + b * .88 * c), (x + a * .88 * c, y + 1.98 * c, z + b * .88 * c), .36 * c, .36 * c, FRAME2, up=(0, 0, 1))
        for h in (.16, 1.84): bar(k, (x - .7 * c, y + h * c, z + a * .92 * c), (x + .7 * c, y + h * c, z + a * .92 * c), .26 * c, .3 * c, FRAME2); bar(k, (x + a * .92 * c, y + h * c, z - .7 * c), (x + a * .92 * c, y + h * c, z + .7 * c), .26 * c, .3 * c, FRAME2)
