# Ukuran & kelengkungan kapal Skeleton d1-d4: satu sumber untuk sketsa (skeleton_ship_sketch.py) dan model final (skeleton_ship.py).
# y = 0 garis air, haluan = -z, starboard = +x. t = 0 (haluan) .. 1 (buritan), b = 0 (lunas) .. 1 (pagar).
import math, random
from mathutils import Vector as V
PROF = [(0, .03), (.07, .44), (.18, .73), (.32, .91), (.46, .99), (.58, 1.), (.76, .985), (1., .92)]   # perut lambung lalu menyempit ke atas
NB = 16   # jumlah papan lambung dari lunas ke pagar
SPEC = dict(A=dict(seed=4, L=38, W=7, D=4.4, rail=2., draft=3.4, rise=2.2, stern=2., rb=2.4, rs=2.6, hq=0, tq=1),
            C=dict(seed=11, L=60, W=13, D=7.6, rail=2.8, draft=5.8, rise=3.4, stern=3.4, rb=4., rs=4., hq=3.6, tq=.74),
            G=dict(seed=23, L=80, W=17.5, D=9.8, rail=2.8, draft=7.4, rise=4.4, stern=4.8, rb=5.5, rs=5.5, hq=5.6, tq=.70),
            M=dict(seed=37, L=104, W=23, D=12.8, rail=3., draft=8.8, rise=5.8, stern=6.2, rb=7., rs=7.4, hq=7., tq=.68))
# Rev 4 (user 2026-12-31): d2-d4 dilebarkan. Skrip kapal tetap menulis tiang, layar, & hiasan dalam satuan rev 3; kit mengalikannya di sini.
# x = lebar layar, y = tinggi tiang & layar, z = panjang, w = tinggi jendela, c = ukuran hiasan & tebal tiang, g = meriam.
ONE = dict(x=1., y=1., z=1., w=1., c=1., g=1.)
K_ = dict(A=ONE, C=dict(x=1.30, y=1.25, z=1.11, w=1.28, c=1.22, g=1.2), G=dict(x=1.33, y=1.16, z=1.10, w=1.22, c=1.22, g=1.25), M=dict(x=1.35, y=1.145, z=1.095, w=1.15, c=1.22, g=1.25))
def legacy():   # ukuran rev 3: kapal di Abandoned Harbor dibuat darinya dan TIDAK ikut melebar
    SPEC.update(C=dict(seed=11, L=54, W=10, D=5.8, rail=2.4, draft=4.8, rise=3., stern=2.8, rb=3.6, rs=3.6, hq=2.6, tq=.74),
                G=dict(seed=23, L=73, W=13.2, D=7.8, rail=2.6, draft=6.2, rise=3.8, stern=4., rb=5., rs=5., hq=4.4, tq=.70),
                M=dict(seed=37, L=95, W=17, D=11, rail=2.8, draft=7.6, rise=5., stern=5.4, rb=6.5, rs=6.8, hq=6., tq=.68))
    K_.update(C=ONE, G=ONE, M=ONE)
clamp = lambda x: max(0., min(1., x))
def width(b):
    for (p, u), (q, v) in zip(PROF, PROF[1:]):
        if b <= q: return u + (v - u) * (b - p) / (q - p)
    return PROF[-1][1]
class Shape:
    def __init__(s, **k): s.__dict__.update(k); s.r = random.Random(s.seed)
    def z(s, t): return (t - .5) * s.L
    def half(s, t): return s.W * math.sin(min(t / .36, 1) * math.pi / 2) ** .58 * (1 - .24 * clamp((t - .55) / .45) ** 1.8)
    def keel(s, t):   # haluan melengkung naik; buritan terangkat keluar dari air
        return -s.draft + (s.draft + .30 * s.D) * clamp((.25 - t) / .25) ** 2.3 + (s.draft + .34 * s.D) * clamp((t - .76) / .24) ** 1.7
    def top(s, t): return s.D + s.rail + s.rise * clamp((.42 - t) / .42) ** 1.7 + s.stern * clamp((t - .48) / .52) ** 1.9
    def P(s, t, b, side, out=0.):
        u = clamp((t - .70) / .30); w = s.half(t) * width(min(b, 1)) ** (1 + .7 * clamp((.3 - t) / .3) + .8 * u); k = s.keel(t)
        z = s.z(t) - s.rb * clamp((.22 - t) / .22) ** 1.3 * clamp(b) ** 1.7 + s.rs * clamp((t - .80) / .20) ** 1.4 * clamp((b - .1) / .9) ** 1.2
        return (side * (w + out), k + (s.top(t) - k) * b, z)
    def b(s, t, y): return (y - s.keel(t)) / (s.top(t) - s.keel(t))
    def ch(s, t):   # tinggi dinding geladak belakang: naik dalam lengkung, bukan kotak
        return s.hq * (.18 + .82 * math.sin(clamp((t - s.tq) / (.34 * (1 - s.tq))) * math.pi / 2)) if s.hq and t >= s.tq - 1e-6 else 0
    def C(s, t, f, side, out=0.):   # titik di dinding geladak belakang, f = 0..1
        x, y, z = s.P(t, 1, 1); h = s.ch(t); return (side * (x * (1 - .07 * f) + out), y + h * f, z + s.hq * .42 * f * clamp((t - .80) / .20) ** 1.4)
    def edge(s, t, y):   # (setengah lebar, z) kulit kapal pada ketinggian y
        b = s.b(t, y)
        if b <= 1 or not s.ch(t): x, _, z = s.P(t, clamp(b), 1); return x, z
        x, _, z = s.C(t, clamp((y - s.top(t)) / s.ch(t)), 1); return x, z
    def S(s, x, y, out=0.):   # titik di permukaan buritan
        R = s.rows; y = max(R[0][1], min(R[-1][1], y))
        for p, q in zip(R, R[1:]):
            if y <= q[1]: f = (y - p[1]) / max(1e-6, q[1] - p[1]); w = p[0] + (q[0] - p[0]) * f; z = p[2] + (q[2] - p[2]) * f; break
        return (x, y, z + out + w * .12 * (1 - (x / max(w, .01)) ** 2))
    def sw(s, y): R = s.rows; return next((p[0] + (q[0] - p[0]) * (y - p[1]) / max(1e-6, q[1] - p[1]) for p, q in zip(R, R[1:]) if p[1] <= y <= q[1] + 1e-6), R[-1][0])
    def stem(s, y, out=0.):   # titik di garis linggi pada ketinggian y
        b = clamp(s.b(0, y)); return V((0, y, s.P(0, b, 0)[2] - out))
    def skin(s, x, y):   # z kulit haluan pada (x, y)
        a, b = 0., .35
        for _ in range(24):
            t = (a + b) / 2; a, b = (t, b) if s.P(t, clamp(s.b(t, y)), 1)[0] < abs(x) else (a, t)
        return s.P(b, clamp(s.b(b, y)), 1)[2]
    def sternrows(s):   # baris titik tepi buritan dari bawah ke atas; dipakai S() & sw()
        s.rows = [s.P(1, j / NB, 1) for j in range(NB + 1)] + ([s.C(1, f, 1) for f in (.5, 1)] if s.hq else []); return s.rows
