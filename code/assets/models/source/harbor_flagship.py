# Kapal andalan Drowned di Abandoned Harbor: Man o' War d4 yang diperbesar 1,5x, tertambat, dan bisa dimasuki (tidak bergerak, bukan musuh).
#   blender --background --python harbor_flagship.py -- <folder .blend> <folder kerja berisi tex2/> [CHECK] [nama render ...]
# Isi: geladak utama, palka besar (tangga dari geladak + dua lubang muat di lambung), kabin kapten di bawah geladak belakang.
# Bentuk sama dengan DrownedShip_d4 (skeleton_ship_shape.SPEC['M']); angka ruang & kolisinya: harbor_ship_rooms.py (dipakai denah pulau).
# Layar atas terpasang, layar bawah tergulung: kapal sedang diperbaiki dengan bagian curian.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harbor_kit import *
import harbor_ship_rooms as RM
from harbor_ship_rooms import S, FLOOR, PORT, HATCH, CABIN_T
for f in ('zfight', 'see_through'): exec(open(f'{os.path.dirname(os.path.abspath(__file__))}/{f}.py', encoding='utf8').read())
def poly(k, g, P, U, n, sm=False):   # muka dengan titik kembar dibuang
    q = [i for i in range(len(P)) if (P[i] - P[i - 1]).length > .01]
    if len(q) > 2: k.face(g, [P[i] for i in q], [U[i] for i in q], n, sm)
class Flagship(Drown):
    T0, T1, SKIN, EDGE = .10, .90, .9, -.30
    def niche(s, k, sd, H, gone):   # lubang tembus: hanya tebal papan (kulit dalam = lining)
        ts = s.ts; Q = lambda t, j, o: V(s.P(t, j / NB, sd, o)); s.gone[sd] = gone
        for i, j in gone:
            a, b = ts[i], ts[i + 1]
            for (di, dj), (p, q), n in (((-1, 0), ((a, j), (a, j + 1)), (0, 0, 1)), ((1, 0), ((b, j), (b, j + 1)), (0, 0, -1)), ((0, -1), ((a, j), (b, j)), (0, 1, 0)), ((0, 1), ((a, j + 1), (b, j + 1)), (0, -1, 0))):
                if (i + di, j + dj) not in gone: k.face('Hull', [Q(*p, 0), Q(*q, 0), Q(*q, -s.SKIN), Q(*p, -s.SKIN)], [seam(p[0] * s.L, .1, FRAME2), seam(q[0] * s.L + (.8 if di else 0), .1, FRAME2), seam(q[0] * s.L + (.8 if di else 0), .9, FRAME2), seam(p[0] * s.L, .9, FRAME2)], V(n))
    def lining(s, k):   # kulit dalam palka + gading
        lo, hi = FLOOR - .25, s.D - .2
        for sd in (-1, 1):
            G = s.gone.get(sd, set())
            for i, (a, b) in enumerate(zip(s.ts, s.ts[1:])):
                a, b = max(a, s.T0 - .004), min(b, s.T1 + .004)
                if b - a < 1e-4: continue
                for j in range(NB):
                    if (i, j) in G: continue
                    c = [(t, clamp(max(s.b(t, lo), min(s.b(t, hi), q / NB)))) for t, q in ((a, j), (b, j), (b, j + 1), (a, j + 1))]
                    if c[3][1] - c[0][1] < 1e-4 and c[2][1] - c[1][1] < 1e-4: continue
                    poly(k, 'Hull', [V(s.P(t, f, sd, -s.SKIN)) for t, f in c], [seam(s.z(t) + j * 2.9, f * NB - j, (2, 0, 1)[(j + (i + j * 2) // 7) % 3]) for t, f in c], V((-sd, 0, 0)), True)
            t = s.T0 + .035
            while t < s.T1 - .01:
                if not any(o == sd and p - .010 < t < q + .010 for o, p, q, *_ in PORT):
                    P = [V(s.P(t, s.b(t, lo + (hi - lo) * i / 5), sd, -s.SKIN - .12)) for i in range(6)]; sweep(k, P, .72, .66, FRAME, side=(0, 0, 1), ch=.08)
                t += .0465
    def boards(s, k, y, t0, t1, cuts=(), th=.42, band=3, inset=.3, w=1.5):   # lantai dua sisi berlubang palka
        tab = []
        for i in range(61): t = t0 + (t1 - t0) * i / 60; x, z = s.edge(t, y); tab.append((z, max(0, x - inset)))
        mx = max(h for _, h in tab); n = 2 * round(mx / w); w = 2 * mx / n; pk = max(range(61), key=lambda i: tab[i][1])
        def cross(x, L):
            for (za, a), (zb, b) in zip(L, L[1:]):
                if a >= x: return za
                if b >= x: return za + (zb - za) * (x - a) / (b - a)
            return L[-1][0]
        for i in range(n):
            x0, x1 = -mx + w * i, -mx + w * (i + 1); sg = 1 if x0 + x1 > 0 else -1; a, b = sorted((abs(x0), abs(x1))); xs = [a + (b - a) * q / 3 * .99999 for q in range(4)]
            fr = [(sg * x, cross(x, tab[:pk + 1])) for x in xs]; bk = [(sg * x, cross(x, tab[pk:][::-1])) for x in xs][::-1]; C = sorted(c for c in cuts if c[0] < (x0 + x1) / 2 < c[1]); A, B = (sg * a, sg * b)
            segs = []; head = fr
            for c in C: segs.append(head + [(B, c[2]), (A, c[2])]); head = [(A, c[3]), (B, c[3])]
            if not C: lo, hi = max(z for _, z in fr), min(z for _, z in bk); m = lo + (hi - lo) * k.r.uniform(.3, .7); segs = [fr + [(B, m), (A, m)]]; head = [(A, m), (B, m)]
            segs.append(head + bk)
            for q, P in enumerate(segs):
                for yy, nn, bd in ((y, UP, band + (i + q) % 2), (y - th, -UP, FRAME2)): poly(k, 'Hull', [V((x, yy, z)) for x, z in P], [seam(z + i * 2.3, (x - x0) / w, bd) for x, z in P], nn)
        return w
    def beams(s, k, y, t0, t1, cuts=(), step=4.4, h=.72):
        z = s.z(t0) + step * .5
        while z < s.z(t1):
            hw = s.edge(z / s.L + .5, y)[0] - .7; seg = [(-hw, hw)]
            for x0, x1, z0, z1 in cuts:
                if z0 - .4 < z < z1 + .4: seg = [(-hw, x0 - .1), (x1 + .1, hw)]
            for a, b in seg: bar(k, (a, y, z), (b, y, z), .62, h, FRAME, up=UP)
            z += step
    def wall(s, k, t, y0, y1, face, door=None, off=0., th=.5):   # sekat melintang; face = arah z yang terlihat (0 = dua sisi)
        z = s.z(t) + off; n = max(3, round((y1 - y0) / 1.05)); hw = lambda y: s.edge(t, y)[0] - s.SKIN + .10
        for j in range(n):
            a, b = y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n
            for sd in (-1, 1):
                inn = door[0] / 2 if door and (a + b) / 2 < y0 + door[1] else 0
                for d in ((-1, 1) if not face else (face,)):
                    P = [V((sd * inn, a, z + d * th / 2)), V((sd * hw(a), a, z + d * th / 2)), V((sd * hw(b), b, z + d * th / 2)), V((sd * inn, b, z + d * th / 2))]; k.face('Hull', P, [seam(p.x + j * 5, v, (0, 2, 1)[j % 3]) for p, v in zip(P, (0, 0, 1, 1))], V((0, 0, d)))
        if door:
            w, h = door
            for sd in (-1, 1): beam(k, (sd * (w / 2 + .1), y0 - .1, z), (sd * (w / 2 + .1), y0 + h + .2, z), .62, th + .75, FRAME, up=(0, 0, 1))
            beam(k, (-w / 2 - .7, y0 + h + .1, z), (w / 2 + .7, y0 + h + .1, z), th + .95, .8, FRAME2)
        for y in (y0 + .13, y1 - .3):
            for sd in (-1, 1): beam(k, (sd * ((door[0] / 2 + .45) if door and y < y0 + 1 else 0), y, z), (sd * (hw(y) - .05), y, z), th + .34 + (.1 if sd > 0 else 0), .5 + (.06 if sd > 0 else 0), FRAME2)
    def steps(s, k, x, z0, y0, z1, y1, w, rail=True):   # tangga: (z0, y0) kaki -> (z1, y1) puncak
        n = round((y1 - y0) / .56); run = V((0, y1 - y0, z1 - z0)); u = run.normalized(); sg = 1 if z1 > z0 else -1
        for d in (-1, 1):
            q = x + d * (w / 2 + .15); beam(k, V((q, y0 + .05, z0)), V((q, y1 - .15, z1 - .1 * sg)), .36, .95, FRAME)
            if rail:
                for f in (.06, .36, .66, .94): p = V((q, y0, z0)) + run * f; bar(k, p, p + UP * 2.5, .20, .20, FRAME2, up=(0, 0, 1))
                beam(k, V((q, y0 + 2.55, z0)) + run * .02, V((q, y0 + 2.55, z0)) + run * .98, .42, .30, FRAME)
        for i in range(n): f = (i + .5) / n; c = V((x, y0 + (y1 - y0) * (i + 1) / n - .14, z0 + (z1 - z0) * f)); bar(k, c - X * w / 2, c + X * w / 2, abs(z1 - z0) / n * 1.18, .24, LIGHT + i % 2, up=UP)
    def coaming(s, k, c, w, open_z):   # bibir lubang palka + pagar; sisi `open_z` terbuka untuk tangga
        x0, x1, z0, z1 = c; y = s.D
        for x in (x0, x1): beam(k, (x, y - .12, z0 - .3), (x, y - .12, z1 + .3), .62, .95, FRAME)
        for z in (z0, z1): beam(k, (x0 + .3, y - .22, z), (x1 - .3, y - .22, z), .56, 1.0 if z != open_z else .62, FRAME2)
        far = z0 if open_z == z1 else z1; N = 4
        for x in (x0, x1):
            for i in range(N + 1): z = z0 + (z1 - z0) * i / N; bar(k, (x, y + .3, z), (x, y + 2.3, z), .3, .3, FRAME2, up=(0, 0, 1))
            beam(k, (x, y + 2.35, z0 - .2), (x, y + 2.35, z1 + .2), .46, .32, FRAME)
        for i in (1, 2): x = x0 + (x1 - x0) * i / 3; bar(k, (x, y + .2, far), (x, y + 2.2, far), .3, .3, FRAME2, up=(0, 0, 1))
        beam(k, (x0 + .2, y + 2.3, far), (x1 - .2, y + 2.3, far), .4, .28, FRAME)
    def furled(s, k, rg, t, y, w0, r, yaw=38):   # layar tergulung di palangnya
        w0 *= YARD[s.key]; a = math.radians(yaw); c, n_ = math.cos(a), math.sin(a); z = s.z(t); W = lambda x, h, d: V((x * c - d * n_, y + h, z + x * n_ + d * c)); e = w0 / 2 + .9; q = .42
        cyl(rg, W(-e, .28, -.95), W(e, .28, -.95), [(0, 0), (q * .6, 0), (q, .5), (q * .6, 1), (0, 1)], FRAME2, n=8); beam(rg, W(0, .28, -.95), W(0, .28, .3), .45, .45, IRON, 'Trim'); N = 12
        for A, B, bd in ((0, .5, SAIL), (.5, 1, ALGAE)):
            pts = [(-w0 / 2 + w0 * (A + (B - A) * i / N)) for i in range(N + 1)]; R = [W(x, -r * .75 - .12 * r * math.cos(x * 1.1), -.95) for x in pts]; sc = [r * (.98 + .16 * math.sin(x * 1.7) - .35 * abs(2 * x / w0) ** 4) for x in pts]; k_ = [(0, 0)] if 0 else None
            sweep(k, R, 1.9, 1.7, bd, 'Trim', ch=.42, scale=sc, smooth=True)
        for i in range(7): x = (i / 6 - .5) * w0 * .92; r_ = r * (.98 + .16 * math.sin(x * 1.7) - .35 * abs(2 * x / w0) ** 4); cyl(rg, W(x - .16, -r * .78, -.95), W(x + .16, -r * .78, -.95), [(r_ * .7, 0), (r_ * 1.17, .1), (r_ * 1.17, .9), (r_ * .7, 1)], ROPE, 'Trim', 8)
        for g in (-1, 1): rope(rg, [W(g * e * .85, .45, -.95), (0, min(y + 2.4, s.mh.get(t, 99) - .3), z)], .075, 3)
b0 = Flagship('M', {}, 1)
def rows(sd, a, b, lo, hi):   # baris papan yang dibongkar; ujungnya compang-camping
    r = random.Random(int(a * 1000)); J = [j for j in range(NB) if b0.b((a + b) / 2, lo) * NB - .5 <= j < b0.b((a + b) / 2, hi) * NB - .35]; return [(j, a - r.uniform(0, .011), b + r.uniform(0, .011)) for j in J]
H = {}
for sd, a, b, lo, hi in PORT: H.setdefault(sd, []).extend(rows(sd, a, b, lo, hi))
s = Flagship('M', H, 1, NT=34); s.gone = {}; s.mh = {.21: 56, .43: 63, .65: 57, .85: 41}; z, y = s.z(.85), s.z(.65)
hu, inn, rg, sa, gr, ca = HK('Hull', 11), HK('Inside', 12), HK('Rig', 5), HK('Sails', 21), HK('Growth', 7), HK('Cannons', 3)
s.QD = RM.QD
# ---------- badan
s.hull(hu)
for sd, a, b, lo, hi in PORT:   # lis lambung dipotong di lubang muat, ujungnya ditutup klem besi
    za, zb = s.z(a), s.z(b); level = lambda p: p.x * sd > 5 and lo + .4 < p.y < hi - .1; out = []
    def cut(f, z0, g):   # sisakan bagian muka di luar bidang z0 (g = -1 ke haluan, 1 ke buritan)
        P, U = [], []; L_ = list(zip(f[0], f[1]))
        for (p, u), (q, v) in zip(L_, L_[1:] + L_[:1]):
            d, e = (p.z - z0) * g, (q.z - z0) * g
            if d >= 0: P.append(p); U.append(u)
            if d * e < 0: w_ = d / (d - e); P.append(p.lerp(q, w_)); U.append(tuple(x + (y_ - x) * w_ for x, y_ in zip(u, v)))
        if len(P) > 2: out.append((P, U, f[2]))
    for f in hu.f['Hull']:
        if all(level(p) for p in f[0]) and max(p.z for p in f[0]) > za and min(p.z for p in f[0]) < zb and all(abs(p.y - (s.top(clamp(p.z / s.L + .5)) - (s.rail + .5 + .30 * s.D - .4))) < .34 for p in f[0]): cut(f, za, -1); cut(f, zb, 1)
        else: out.append(f)
    hu.f['Hull'] = [f for f in out if not (all(level(p) and za - .02 < p.z < zb + .02 for p in f[0]))]
    for t, o in ((a, -.35), (b, .35)): y_ = s.top(t) - (s.rail + .5 + .30 * s.D - .4); p = V(s.P(t, s.b(t, y_), sd, .06)); hu.box(p + V((0, 0, o)), (0, 0, 1), UP, .9, .78, .82, IRON, 'Trim', ch=.06)
w = s.boards(hu, s.D, .008, 1, (HATCH,)); s.boards(hu, s.QD, s.tq, 1); s.wall(hu, s.tq, s.D, s.QD - .4, 0, RM.DOOR, .25); s.coaming(hu, HATCH, w, HATCH[3])
hw = s.edge(s.tq, s.QD)[0] - .6; e = RM.STAIR_X; q0 = s.z(s.tq) - .15   # pagar depan geladak belakang, terbuka di dua tangga
for a, b in ((-hw, -e - 2.9), (-e + 2.9, e - 2.9), (e + 2.9, hw)):
    beam(hu, (a, s.QD + 2.45, q0), (b, s.QD + 2.45, q0), .5, .34, FRAME); n = max(1, round((b - a) / 2.2))
    for i in range(n + 1): x = a + .36 + (b - a - .72) * i / n; bar(hu, (x, s.QD, q0), (x, s.QD + 2.35, q0), .3, .3, FRAME2, up=(0, 0, 1))
beam(hu, (-hw, s.QD - .3, q0 - .12), (hw, s.QD - .3, q0 - .12), .7, .72, FRAME)
for x in (-e, e): s.steps(hu, x, RM.QSTAIR[0], s.D, RM.QSTAIR[1], s.QD, 5.2)
s.window(hu, 12.3, 17.3, .72, 8, .14); s.wheel(hu, .925, 1.2); s.hatch(hu, .315, 4.4, 4.4)
for t in (.705, .765): s.port(hu, ca, t, s.D - 4.6, 1.02)
for sd in (-1, 1):   # moncong setinggi kepala di atas dermaga
    P_ = [p * S for f in ca.f.values() for q in f for p in q[0] if p.x * sd > 0]
    for t in (.705, .765): note(0, [p for p in P_ if abs(p.z - s.z(t) * S) < 3], 'moncong')
for t in (.60, .66, .735, .795): s.port(hu, ca, t, s.D - 1.4, .92)
# hiasan buritan di atas jendela: cangkang & karang, tanpa emas
for x in (-.5, -.4, .4, .5): s.branch(gr, V(s.S(x * s.sw(19.4), 19.4, -.1)), (x * 1.6, 1, .5), 1.5, .30, CORALL)
c = V(s.S(0, 21.2, .1)); F = [c + V((math.sin(a) * 3.3, math.cos(a) * 2.5, .55 - .25 * abs(math.sin(a)))) for a in [math.radians(-100 + 200 * i / 8) for i in range(9)]]
for i, (p, q) in enumerate(zip(F, F[1:])): m = (p + q) / 2 + V((0, 0, .35)); o = c - UP * 1.1 + V((0, 0, .3)); poly(gr, 'Sea', [o, p, m], [gr.uv('Sea', *u, SHELL) for u in ((0, .1), (2, .1), (2, .5))], V((0, 0, 1))); poly(gr, 'Sea', [o, m, q], [gr.uv('Sea', *u, SHELL) for u in ((0, .1), (2, .5), (2, .9))], V((0, 0, 1)))
sweep(gr, [p + V((0, 0, .02)) for p in F], .5, .5, CORALL, 'Sea', side=(0, 0, 1), ch=.1)
# ---------- palka & kabin
for sd, a, b, lo, hi in PORT:   # ambang lubang muat: menutup celah kulit luar ke lantai
    ribbon(inn, [V(s.P(a - .004 + (b - a + .008) * i / 5, s.b(a + (b - a) * i / 5, FLOOR), sd, -s.SKIN * .62)) + UP * .01 for i in range(6)], .30, s.SKIN * 1.9, FRAME, 'Hull', (0, 1, 0))
def corner(k, t, y0, y1, o, w=.7):   # tiang sudut menutup pertemuan sekat dan kulit kapal
    for sd in (-1, 1): ribbon(k, [V(s.P(t, s.b(t, y0 + (y1 - y0) * i / 6), sd, o)) for i in range(7)], w, w, FRAME2, 'Hull', (0, 0, 1))
for t, d in ((s.T0, .008), (s.T1, -.008)): corner(inn, t + d, FLOOR + .05, s.D - .5, -s.SKIN - .05, .8)
corner(hu, s.tq, s.D + .1, s.top(s.tq) - .3, -.50, .75); corner(hu, .992, s.QD + .05, s.top(.992) - .3, -.55, 1.15)
x_, z_ = s.edge(1, s.QD); bar(hu, (-x_ + .3, s.QD + .02, z_ - .35), (x_ - .3, s.QD + .02, z_ - .35), .95, .62, FRAME2, up=UP)
s.lining(inn); s.boards(inn, FLOOR, s.T0 - .004, s.T1 + .004, (), .3, 3, .5, 1.6); s.wall(inn, s.T0, FLOOR, s.D - .4, 1); s.wall(inn, s.T1, FLOOR, s.D - .4, -1)
s.beams(inn, s.D - .7, s.T0, s.T1, (HATCH,)); s.beams(inn, s.QD - .7, s.tq + .02, .985); s.steps(inn, 0, RM.HSTAIR[0], FLOOR, RM.HSTAIR[1], s.D, 5.6, False)
for t, r in ((.21, 1.2), (.43, 1.35), (.65, 1.2), (.85, .95)):
    cyl(inn, (0, FLOOR - .1, s.z(t)), (0, s.D - .3, s.z(t)), [(r, 0), (r, 1)], LIGHT2, n=10); cyl(inn, (0, FLOOR - .05, s.z(t)), (0, FLOOR + 1.1, s.z(t)), [(r * 1.5, 0), (r * 1.5, .7), (r * 1.2, 1), (r * .9, 1)], FRAME, n=10, smooth=False)
cyl(inn, (0, s.D - .1, z), (0, s.QD - .3, z), [(1.05, 0), (1.05, 1)], LIGHT2, n=10)
T = [s.tq + .012] + [t for t in s.ts if s.tq + .012 < t < .985] + [.985]
for sd in (-1, 1):   # dinding kabin
    f = lambda t, v: (lambda yy: (lambda e: V((sd * (e[0] - .95), yy, e[1])))(s.edge(t, yy)))(s.D - .1 + (s.QD - .3 - s.D) * v)
    for a, b in zip(T, T[1:]):
        for j in range(6): c = ((a, j / 6), (b, j / 6), (b, (j + 1) / 6), (a, (j + 1) / 6)); inn.face('Hull', [f(*q) for q in c], [seam(s.z(t) + j * 3.3, v * 6 - j, (0, 2)[j % 2]) for t, v in c], V((-sd, 0, 0)), True)
    low = [t for t in T if s.top(t) + s.ch(t) < s.QD + .4]   # di depan, kulit kapal masih lebih rendah dari geladak belakang: dinding kabin perlu sisi luar
    for a, b in zip(T, T[1:]):
        if a in low: P_ = [f(a, 0), f(b, 0), f(b, 1) + UP * .3, f(a, 1) + UP * .3]; inn.face('Hull', [p + V((sd * .3, 0, 0)) for p in P_], [seam(s.z(t), v * 6, 0) for t, v in ((a, 0), (b, 0), (b, 1), (a, 1))], V((sd, 0, 0)))
    ribbon(hu, [V((sd * (s.edge(s.tq + .002, y_)[0] - .62), y_, s.z(s.tq) + .32)) for y_ in [s.D + (s.QD - .30 - s.D) * i / 6 for i in range(7)]], 1.35, .95, FRAME2, 'Hull', (1, 0, 0))
    ribbon(hu, [V((sd * (s.edge(t, s.QD)[0] - .72), s.QD - .16, s.z(t))) for t in [s.tq + .004 + .012 * i for i in range(6)]], 1.5, .66, FRAME2, 'Hull', (1, 0, 0))   # papan tepi menutup sela geladak ke kulit kapal
    ribbon(inn, [f(T[0], v / 5) + V((-sd * .1, 0, .42)) for v in range(6)], 1.2, 1.0, FRAME, 'Hull', (1, 0, 0))
    ribbon(inn, [f(T[-1], v / 5) + V((-sd * .1, 0, -.35)) for v in range(6)], 1.2, 1.2, FRAME, 'Hull', (1, 0, 0))
    for t in (.73, .79, .91, .96): sweep(inn, [f(t, v / 4) + V((-sd * .1, 0, 0)) for v in range(5)], .6, .55, FRAME, side=(0, 0, 1), ch=.08)
N = 10; g = lambda u, v, o=0.: (lambda yy: V(s.S(u * (s.sw(yy) - .5), yy, -1.0 - o)))(s.D - .1 + (s.QD - .3 - s.D) * v)   # dinding buritan + jendela dari dalam
for i in range(N):
    for j in range(6): c = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); inn.face('Hull', [g(2 * a / N - 1, b / 6) for a, b in c], [seam(a * 2.6 + j * 5, b - j, (0, 2)[j % 2]) for a, b in c], V((0, 0, -1)), True)
for v, w in ((.035, .62), (.965, .5)): ribbon(inn, [g((i / 5 - 1) * .93, v, .12) for i in range(11)], .7, w, FRAME, 'Hull', (0, 0, 1))   # lis penutup celah lantai & langit-langit kabin ke dinding buritan
grid(inn, lambda i, j: g((i / 4 - 1) * .68, .22 + .62 * j, .16), 8, 1, 0, 'Glow', V((0, 0, -1)))
for p, q in (((-.72, .19), (.72, .19)), ((-.72, .87), (.72, .87))): sweep(inn, [g(p[0] + (q[0] - p[0]) * i / 6, p[1], .24) for i in range(7)], .7, .5, FRAME, side=(0, 0, 1))
for i in range(9): u = (i / 4 - 1) * .7; sweep(inn, [g(u, .17, .22), g(u, .89, .22)], .46, .56 if i in (0, 8) else .3, FRAME2, side=(0, 0, 1), ch=.04)
sweep(inn, [g((i / 3 - 1) * .7, .55, .26) for i in range(7)], .3, .24, FRAME2, side=(0, 0, 1), ch=.04)
# ---------- tiang, layar
for t, h, r in ((.21, 56, 1.2), (.43, 63, 1.35), (.65, 57, 1.2)): s.mast(rg, t, h, r)
s.mast(rg, .85, 41, .95, True); s.nest(rg, .43, 37.4, 2.2); s.nest(rg, .21, 32.4, 1.9); s.bowsprit(rg, 22, 9, 1.65)
for t, h, d in ((.21, 40, .02), (.43, 45, .02), (.65, 41, .017), (.85, 34, .016)): s.shroud(rg, t, h, d)
for t, h, c in ((.43, 59.4, 1.5), (.21, 52.8, 1.2), (.65, 53.8, 1.2)): s.flag(sa, t, h, c)
for t, top, q in ((.21, 52, 1.), (.43, 58.6, 1.12), (.65, 53, 1.)):
    s.square(sa, rg, t, top, 6.6 * q, 10 * q, 13 * q, 1.6, .24, 1)
    if t == .43: s.square(sa, rg, t, top - 8 * q, 14.5 * q, 14 * q, 18.5 * q, 2.6, holes=2, emblem=True)
    else: s.furled(sa, rg, t, top - 8 * q, 14 * q, 1.15)
    s.furled(sa, rg, t, top - 20.4 * q - (3.4 if t == .43 else 0), 18 * q, 1.4)
s.jibs(sa, rg, .21, (47, 36), 3.4); s.gallows(rg, 38, 1.8)
# ---------- tumbuhan laut & lambang d4
s.saw(gr, 6.6, 19, 1.2); s.slime(gr, .9, .8)
for g_ in (-1, 1):
    s.plates(gr, g_, (.026, .052, .09, .14, .20, .27), .46, 1.)
    for t, l in ((.80, 2.2), (.86, 2.9), (.92, 3.5), (.975, 4.2)): s.branch(gr, V(s.C(t, 1, g_)) + V((-g_ * .2, -.3, 0)), (g_ * .35, 1, .30), l, .62, CORAL if t in (.86, .975) else CORALL)
    s.cluster(gr, .555, .36, g_, 18, 4.6, 1.8, .95); s.cluster(gr, .84, .50, g_, 12, 3.4, 1.6, .8)
    for t, b, w_ in ((.312 if g_ < 0 else .455, .66, 1.8), (.352 if g_ < 0 else .49, .84, 1.6), (.53, .70, 1.8), (.565, .60, 2.1), (.70, .74, 1.5), (.88, .62, 1.7)): s.drape(gr, t, g_, b, w_)
for x, l in ((-.5, 4.4), (0, 5.2), (.5, 4.4)): s.branch(gr, V(s.S(x * s.sw(s.rows[-1][1]), s.rows[-1][1], -.1)) - UP * .2, (x * .5, 1, .35), l, .70, CORAL if x == 0 else CORALL)
for t, h, w_ in ((.21, 31.6, 18), (.43, 32.4, 20.2), (.65, 32.6, 18)):
    for u, l in ((-1, 6.4), (1, 7.4)): s.strand(gr, s.yard(t, h, w_, u * .95), l, 1.1)
merge_kits((hu, inn, rg, sa, gr, ca), S)
# ---------- isi (satuan stud dunia, tidak diperbesar): W(x, z) lantai
lt = HK('Loot', 31); lv = HK('Lair', 32); G_.slots['Lantern'].clear()
def at(x, y0, z0, yaw=0): return frame((x * S, y0 * S, z0 * S), yaw)
hold = lambda t, side, inset, yaw=0: at(side * (s.edge(t, FLOOR + .5)[0] - s.SKIN) - side * inset / S, FLOOR, s.z(t), yaw)   # menempel dinding
# gudang komponen di buritan palka: jarahan utama
for i, t in enumerate((.655, .70, .745)): cannon(lt, hold(t, -1, 5.2, 90), 1.25); cannon(lt, hold(t, 1, 5.2, -90), 1.25)
for sd in (-1, 1):
    W = hold(.80, sd, 4.6, 90); sailroll(lt, W, 9, 1.2); sailroll(lt, frame(W(0, 0, sd * 3.1), 90), 9, 1.2); sailroll(lt, frame(W(.4, 2.05, sd * 1.55), 90), 8.4, 1.15, True)
W = at(0, FLOOR, s.z(.885)); lt.box(W(0, .45, 0), X, (0, 0, 1), 22, 8, .9, 1, 'Timber', ch=.1)   # panggung jarahan
wheel(lt, W(0, 5.6, 3.2), (0, .12, -1), 2.7); chest(lt, frame(W(-3.6, .9, -.4), 176), 1.25); chest(lt, frame(W(3.6, .9, -.2), 186), 1.25)
anchor(lt, frame(W(-8.4, .85, 2.4), 8), 1.15); crate(lt, frame(W(8.2, .9, 1.6), 9), 3.4); crate(lt, frame(W(8.4, 4.3, 1.7), 24), 2.6, 'RedWood'); barrel(lt, frame(W(-7.8, .9, -1.8)), 1.2, 3.1)
for t, sd, a in ((.585, 1, 0), (.60, -1, 0)): W = hold(t, sd, 4.2, a); boards(lt, frame(W(0, 0, 0), 88), 9, 4.2, 5)
W = hold(.50, 1, 4.6, 6); crate(lt, W, 3.6); crate(lt, frame(W(-.3, 3.6, .2), 20), 2.8, 'RedWood')
# sarang Drowned di haluan palka
for t, sd, l in ((.185, -1, 7), (.185, 1, 7), (.24, -1, 7), (.255, 1, 7)):   # ayunan jaring rumput laut
    p = V(s.P(t - .03, s.b(t - .03, 8.), sd, -1.2)) * S; q = V(s.P(t + .04, s.b(t + .04, 8.), sd, -1.2)) * S; P = [p.lerp(q, i / 6) - UP * (4.6 * math.sin(math.pi * i / 6)) - X * sd * (1.8 * math.sin(math.pi * i / 6)) for i in range(7)]
    sweep(lv, P, 3.4, .3, KELP if sd < 0 else KELPL, 'Sea', ch=.08, side=X, scale=[.12, .7, 1, 1, 1, .7, .12], smooth=True)
W = at(0, FLOOR, s.z(.135)); slimepad(lv, W(0, 0, 1), 5, .2); barn(lv, W(0, 0, .5), 26, 4.2, .95); coral(lv, W(-3.6, 0, -.5), (-.2, 1, .1), 3.6, .6); coral(lv, W(3.4, 0, 0), (.25, 1, .1), 3.0, .55, CORALL)
for t, sd in ((.31, 1), (.44, 1), (.52, -1), (.63, 1)): W = hold(t, sd, 1.6); barn(lv, W(0, 0, 0), 9, 1.9, .7)
for x, t in ((-9, .29), (7, .47), (-6, .57), (9, .68), (-4, .76), (6, .17)): slimepad(lv, at(x / S, FLOOR, s.z(t)), lv.r.uniform(2.2, 3.4), .15)
for i, t in enumerate((.16, .235, .30, .40, .50, .57, .665, .73, .80)):   # rumput laut menggantung dari balok
    for sd in (-1, 1): kelp(lv, V((sd * (6.5 + 2.2 * (i % 3)) * 1., s.D - 1.1, s.z(t))) * S, lv.r.uniform(2., 4.4), 1.3)
lamps = [(-5.2, s.D - 2.6, .27), (5.2, s.D - 2.6, .355), (-6.4, s.D - 2.6, .60), (6.4, s.D - 2.6, .70), (0, s.D - 2.6, .82), (-6, s.QD - 2.7, .765), (6, s.QD - 2.7, .765)]
for x, yy, t in lamps: p = V((x, yy, s.z(t))) * S; lamp(lv, p, .85); rope(lv, [p + UP * 1.4, V((x, yy + 1.9, s.z(t))) * S], .1, 4)
# kabin kapten Tide Warden
W = at(0, s.D, s.z(.90)); D_ = lambda x, zz, yaw=0, h=0: frame(W(x, h, zz), yaw)
lv.box(W(0, 3.05, 0), X, (0, 0, 1), 11, 5, .5, 3, 'Timber', ch=.1)   # meja peta dari daun kemudi curian
for a in (-1, 1):
    for b in (-1, 1): bar(lv, W(a * 4.6, 0, b * 1.8), W(a * 4.6, 2.85, b * 1.8), .7, .7, 6, 'Timber', up=X)
lv.box(W(-.4, 3.42, .1), X, (0, 0, 1), 7.4, 3.6, .22, BARN, 'Trim', ch=.03); lv.box(W(-1.5, 3.62, .5), X, (0, 0, 1), 2.4, 1.5, .18, BRASS, 'Trim', ch=.03); lv.box(W(1.4, 3.62, -.5), X, (0, 0, 1), 1.5, 1.1, .18, BRASS, 'Trim', ch=.03); lamp(lv, W(4.3, 4.25, .9), .75)
note(0, [W(a * 5.5, h, b * 2.5) for a in (-1, 1) for b in (-1, 1) for h in (0, 3.4)], 'table')
T_ = D_(0, 7.2)   # singgasana cangkang
note(0, [T_(a * 2.9, h, b) for a in (-1, 1) for b in (-1.9, 2.6) for h in (0, 6.6)], 'throne')
lv.box(T_(0, 1.1, 0), X, (0, 0, 1), 4.4, 3.8, 1.5, FRAME, 'Hull', ch=.14)
for i in range(7): a = math.radians(-66 + 22 * i); spike(lv, T_(math.sin(a) * .8, 1.6, 1.5), T_(math.sin(a) * 4.0, 2.2 + math.cos(a) * 5.2, 2.0), .85, SHELL if i % 2 else CORALL, n=6)
for d in (-1, 1): coral(lv, T_(d * 2.6, 0, .4), (d * .4, 1, 0), 2.6, .5)
chest(lt, D_(-13, 5.2, 155), 1.3); chest(lt, D_(13.4, 5.0, 205), 1.1); crate(lt, D_(-15.5, -3, 8), 3.2); crate(lt, D_(-15.2, -7, -12), 3.0, 'RedWood'); anchor(lt, D_(16.2, -4.5, 84), 1.05); barrel(lt, D_(14.6, -11, 0), 1.25, 3.2); barrel(lt, D_(16.6, -9, 0), 1.25, 3.2)
wheel(lt, D_(-17.4, -14)(0, 5.4, 0), (1, 0, 0), 2.1, 'RedWood'); barn(lv, D_(15, 1.5)(0, 0, 0), 10, 2., .7); slimepad(lv, D_(-6, -7)(0, 0, 0), 3.4, .15); slimepad(lv, D_(7, -15)(0, 0, 0), 2.8, .15)
# geladak: bagian curian yang sedang dipasang
dk = lambda x, t, yaw=0: at(x / S, s.D, s.z(t), yaw)
boards(lt, dk(20.5, .60, 88), 12, 4, 4); sailroll(lt, dk(16, .50, 90), 12, 1.25); sailroll(lt, dk(13.2, .505, 92), 11, 1.1); crate(lt, dk(-15, .33, 14), 3.4); barrel(lt, dk(-17.4, .375), 1.3, 3.4); cannon(lt, dk(13.5, .36, -90), 1.3); slimepad(lv, dk(7, .27), 3.4, .15); slimepad(lv, dk(-9, .55), 3, .15); barn(lv, dk(17, .30), 12, 2.2, .75)
merge_kits((lt, lv))
json.dump(SOLIDS, open(f'{os.path.dirname(os.path.abspath(__file__))}/harbor_flagship_solids.json', 'w'))
OBS = [o for o in bpy.data.objects if o.type == 'MESH']; print('TRIS', sum(len(o.data.polygons) for o in OBS), {o.name: len(o.data.polygons) for o in OBS})
TRY = 'CHECK' in sys.argv
for f in ('znudge',): exec(open(f'{os.path.dirname(os.path.abspath(__file__))}/{f}.py', encoding='utf8').read())
settle(OBS)
if TRY: bad = zcheck(OBS, stop=False); see_through(OBS, groups=('Hull', 'Trim', 'Sea', 'Timber'), rays=60000, limit=20)
json.dump(dict(Lamp=[tuple(round(c, 2) for c in p) for p in G_.slots['Lantern'] if 1]), open(f'{SCR}/HarborFlagship_slots.json', 'w'))
bpy.ops.wm.save_as_mainfile(filepath=f'{SCR}/HarborFlagship.blend')   # antara: disatukan ke IslandAbandonedHarbor.blend oleh island_model.py
def V3(x, y_, t): return tuple(V((x, y_, s.z(t))) * S)
CAM = dict(hero=((-95, 24, -100), (0, 26, 4), 30), side=((-190, 30, 0), (0, 32, -8), 34), stern=((-45, 26, 120), (0, 22, 50), 36), deck=(V3(9, 24, .12), V3(-2, 10, .62), 20), hold=(V3(4, 8.6, .13), V3(0, 5, .75), 17), vault=(V3(-7, 8.4, .56), V3(0, 4.4, .88), 18), nest=(V3(6, 8.5, .42), V3(0, 4, .13), 18), cabin=(V3(-8, 16, .695), V3(2, 13, .93), 17), port=((-62, 10, -12), (0, 9, -9), 32), hatch=(V3(10, 21, .67), V3(0, 7, .47), 22))
only = [a for a in sys.argv if a in CAM]
if only:
    for p in G_.slots['Lantern']: l = bpy.data.lights.new('l', 'POINT'); l.energy = 5200; l.color = (.62, .88, .95); l.shadow_soft_size = .6; o = bpy.data.objects.new('l', l); o.location = (p[0], -p[2], p[1] - 1.8); bpy.context.scene.collection.objects.link(o)
    for x, yy, t in ((0, 8.5, .2), (0, 8.5, .5), (0, 8.5, .8), (0, 16.5, .8)): l = bpy.data.lights.new('f', 'POINT'); l.energy = 5000; l.shadow_soft_size = 4; o = bpy.data.objects.new('f', l); p = V((x, yy, s.z(t))) * S; o.location = (p.x, -p.z, p.y); bpy.context.scene.collection.objects.link(o)   # pengganti cahaya sekitar Roblox
    shots('Flag_', [CAM[a] for a in only], 0, (900, 620), (-.85, .62, 0)); print('RENDER', only)
