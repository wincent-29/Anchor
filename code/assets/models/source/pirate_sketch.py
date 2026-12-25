# Sketsa Pirate d1-d4 dari banyak sudut.  python pirate_sketch.py [folder render] [nama tampak ...]  -> ../sketches/Pirate_*.png (memanggil Blender sendiri)
# Satuan & sendi sama dengan drowned_sketch.py. Siluet: manusia ramping & sigap, kuda-kuda terbuka, dua senjata ringan (lawan dari Drowned yang bungkuk & berat).
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ALT = ('lance', 'chainshot')   # pilihan senjata d4
TIERS = dict(d1=5.0, d2=5.5, d3=6.5, d4=8.0)
GAP = dict(man=11.4, d1=7.0, d2=1.8, d3=-4.9, d4=-14.5)
LEAN = dict(d1=6, d2=7, d3=4, d4=7)
FAT = dict(d1=.86, d2=1.08, d3=.84, d4=1.26)
COLORS = dict(red=(.27, .035, .035), redd=(.13, .02, .025), redl=(.42, .075, .05), linen=(.52, .46, .34), linend=(.36, .30, .20), leather=(.17, .085, .04), leatherd=(.075, .042, .028), leatherl=(.30, .17, .08),
              pants=(.20, .19, .17), pantsd=(.085, .08, .085), black=(.022, .020, .024), blackl=(.05, .045, .05), white=(.80, .77, .68), pupil=(.02, .015, .012), hairb=(.10, .05, .025), hairr=(.30, .11, .035), hairg=(.22, .21, .20),
              skin1=(.62, .36, .21), skin2=(.36, .185, .10), skin3=(.55, .31, .19), skin4=(.47, .25, .15), lip=(.27, .11, .08), iron=(.12, .14, .17), steel=(.42, .47, .51), brass=(.45, .27, .07), bronze=(.36, .20, .07), wood=(.20, .11, .055), woodd=(.11, .065, .04), rope=(.45, .34, .19),
              flag1=(.42, .30, .12), flag2=(.10, .17, .22), flag3=(.44, .41, .33), fuse=(1, .42, .08), dark=(.015, .015, .018), man=(.55, .66, .74))

def build():
    import sketch_kit as K
    from mathutils import Vector as V
    from figure_kit import Fig, ik, hem, chain, chain_band
    K.COL.update(COLORS); U, H, T = 'UpperTorso', 'Head', 'LowerTorso'
    # ---------- badan
    def limb(f, a, b, prof, m, part, n=12): L = (b - a).length; f.lathe(a, b, [(L * q, r) for q, r in prof], m, part, n)
    def arm(f, J, n, m, part='up', g=1.0, a=-.10, b=1.10):   # lengan atas / bawah; g = longgarnya kain, a..b = bagian yang tertutup
        s0, el, wr, _ = J[n]; k = f.fat; P = [(-.14, .10), (-.05, .20), (.10, .27), (.30, .275), (.60, .235), (1.0, .185), (1.12, .16)] if part == 'up' else [(-.12, .12), (0, .185), (.25, .235), (.55, .20), (1.0, .145), (1.12, .14)]
        at = lambda q: next((r0 + (r1 - r0) * (q - q0) / (q1 - q0) for (q0, r0), (q1, r1) in zip(P, P[1:]) if q <= q1), P[-1][1]); Q = [a] + [q for q, _ in P if a < q < b] + [b]; p, q_ = (s0, el) if part == 'up' else (el, wr)
        v = q_ - p; f.lathe(p + v * a, p + v * b, [((q - a) * v.length, at(q) * k * g) for q in Q], m, n + 'arm', 12)
    def ringat(f, p, q, t, r, h, m, part): v = (V(q) - V(p)); u = v.normalized(); c = V(p) + v * t; f.lathe(c - u * h / 2, c + u * h / 2, [(0, r), (h, r)], m, part, 12)
    def body(f, t, grips, poles, skin, leg, stance, hair):
        k = f.fat = FAT[t]; J = {}
        f.loft([(2.50, 0, 0, .50 * k, .36 * k), (2.85, 0, 0, .56 * k, .39 * k), (3.2, 0, 0, .68 * k, .44 * k), (3.65, 0, .02, .84 * k, .48 * k), (4.0, 0, .05, .86 * k, .42 * k), (4.22, 0, .06, .50 * k, .30 * k), (4.38, 0, .04, .24, .24)], skin, U)
        f.loft([(2.12, 0, 0, .50 * k, .37 * k), (2.4, 0, 0, .60 * k, .43 * k), (2.68, 0, 0, .56 * k, .42 * k)], leg, T)
        f.loft([(4.28, 0, -.16, .24, .30), (4.42, 0, -.11, .37, .42), (4.70, 0, -.03, .47, .50), (5.02, 0, .02, .48, .53), (5.28, 0, .04, .42, .47), (5.457, 0, .05, .18, .22)], skin, H)
        for x in (-1, 1):
            f.mesh([(x * .05, 4.96, -.50), (x * .38, 5.05, -.40), (x * .38, 5.14, -.36), (x * .05, 5.05, -.48), (x * .05, 4.96, -.62), (x * .37, 5.05, -.55), (x * .37, 5.14, -.50), (x * .05, 5.05, -.60)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], hair, H)
            f.loft([(4.68, x * .50, .04, .05, .09), (4.80, x * .53, .05, .06, .13), (4.95, x * .53, .06, .05, .12)], skin, H, 8)   # telinga
        for x in (-1, 1):   # mata: lempeng tipis mengikuti lengkung wajah
            h = f.ray(H, (x * .20, 4.895, -3), (x * .20, 4.895, 0)); n = V((h[1].x, 0, h[1].z)).normalized(); c = h[0]; f.beam(c - n * .12, c + n * .035, .24, .14, 'white', 'deco'); c = c - V((x * .012, .004, 0)); f.beam(c - n * .10, c + n * .055, .11, .128, 'pupil', 'deco')
        f.mesh([(-.09, 4.68, -.46), (.09, 4.68, -.46), (.05, 4.94, -.46), (-.05, 4.94, -.46), (0, 4.67, -.67), (0, 4.92, -.57)], [(0, 1, 4), (0, 4, 5, 3), (1, 2, 5, 4), (2, 3, 5), (0, 3, 2, 1)], skin, H)
        f.beam((-.17, 4.525, -.47), (.17, 4.545, -.47), .12, .055, 'lip', H, (0, 1, 0))
        for n, x in (('R', 1), ('L', -1)):
            g, d = grips[n]; g = V(g); sh = f.bend((x * (.94 * k + .08), 3.96, .05), U); fore = V((0, -1, 0)); pole = poles.get(n, (x * .7, -.4, .9))
            for _ in range(10): s0, el, wr, over = ik(sh, g - fore * .28 * k ** .5, .80, .82, pole); fore = (wr - el).normalized()
            if over > .06: print('LEPAS', t, n, round(over, 2))
            J[n] = (s0, el, wr, g); A = n + 'arm'; arm(f, J, n, skin); arm(f, J, n, skin, 'fore')
            if d:
                d = V(d).normalized(); up = (fore - d * fore.dot(d)); up = up.normalized() if up.length > .1 else V((0, 0, 1)); side = d.cross(up); f.beam(wr - fore * .05, g + up * .02, .29 * k, .25 * k, skin, A, d)
                for i in range(4): c = g + d * (i - 1.5) * .112 * k; f.beam(c - up * .165 * k, c + up * .165 * k, .102 * k, .34 * k, skin, A, side)
                f.beam(g - up * .10 + side * x * -.19 * k + d * -.05, g + up * .10 + side * x * -.19 * k + d * .23, .11 * k, .10 * k, skin, A)
            else:
                f.beam(wr - fore * .05, wr + fore * .25 * k, .30 * k, .15 * k, skin, A, (1, 0, 0)); z = V((0, 0, 1)); z = (z - fore * z.dot(fore)).normalized()
                for i in range(4): b = wr + fore * .23 * k + z * (i - 1.5) * .085 * k; m = b + fore * .14 * k; c = V((-x * .06, 0, 0)); f.beam(b, m, .08 * k, .09 * k, skin, A, z); f.beam(m, m + fore * .11 * k + c, .07 * k, .08 * k, skin, A, z)
                b = wr + fore * .08 * k - z * .16 * k; f.beam(b, b + fore * .19 * k - z * .08 * k, .085 * k, .09 * k, skin, A)
        for n, x in (('R', 1), ('L', -1)):
            w, z = stance[n]; h = V((x * .33 * k, 2.3, 0)); an = V((x * w * k, .28, z)); _, kn, an, _ = ik(h, an, 1.04, 1.05, (x * .30, 0, -1)); J[n + 'k'] = (h, kn, an); A = n + 'leg'
            limb(f, h, kn, [(0, .32 * k), (.4, .30 * k), (1, .21 * k), (1.08, .19 * k)], leg, A)
        return J
    def shin(f, J, n, m, g=1.0, a=0, b=1.0):   # betis / kaki celana bawah
        _, kn, an = J[n + 'k']; v = an - kn; k = f.fat; r = lambda q: (.19 + .035 * math.sin(math.pi * min(1, q * 1.5)) - .065 * max(0, q - .4) / .6) * k * g; Q = [a + (b - a) * i / 5 for i in range(6)]; f.lathe(kn + v * a, kn + v * b, [((q - a) * v.length, r(q)) for q in Q], m, n + 'leg', 12)
    def barefoot(f, J, n, m):
        _, _, an = J[n + 'k']; k = f.fat; A = n + 'leg'; x = 1 if n == 'R' else -1; f.loft([(.0, an.x, an.z - .16, .165 * k, .36), (.13, an.x, an.z - .13, .16 * k, .33), (.30, an.x, an.z, .14 * k, .16)], m, A, 12)
        for i in range(4): c = an.x - x * .12 * k + x * i * .085 * k; f.beam((c, .055, an.z - .42), (c, .05, an.z - .60 + i * .035), .075 * k, .10, m, A)
    def boot(f, J, n, m, top=.30, cup=1.45, sole='black', fold=True):   # sepatu bot, bibir atas terlipat
        _, kn, an = J[n + 'k']; v = an - kn; k = f.fat; A = n + 'leg'; L = v.length; p = kn + v * top; r = .215 * k
        f.lathe(p, an + v.normalized() * .05, [(0, r * 1.10), (L * (1 - top) * .5, r * 1.0), (L * (1 - top), r * .84), (L * (1 - top) + .05, r * .84)], m, A, 12)
        if fold: f.lathe(p - v.normalized() * .14, p + v.normalized() * .16, [(0, r * cup), (.10, r * cup * 1.02), (.30, r * 1.14)], 'leatherl' if m != 'black' else 'blackl', A, 12)
        f.loft([(.06, an.x, an.z - .20, .19 * k, .46), (.20, an.x, an.z - .17, .185 * k, .42), (.34, an.x, an.z - .05, .175 * k, .26), (.46, an.x, an.z, .165 * k, .17)], m, A, 12); f.loft([(0, an.x, an.z - .20, .205 * k, .48), (.075, an.x, an.z - .20, .205 * k, .48)], sole, A, 12)
        f.beam((an.x, .035, an.z + .13), (an.x, .035, an.z + .27), .30 * k, .10, sole, A)
    def on(f, part, x, y, off=.03):   # titik di permukaan depan bagian `part` (sudah berpose), supaya hiasan tidak melayang
        h = f.ray(part, (x, y, -3), (x, y, 0)); return h and h[0] + h[1] * off
    def strip(f, part, L, m, off=.03, top=None):   # pita di permukaan depan: L = [(x kiri, x kanan, y)]
        R = [(top[0], top[1])] if top else []; R += [q for q in ((on(f, part, a, y, off), on(f, part, b, y, off)) for a, b, y in L) if q[0] and q[1]]; f.raw().mesh([p for q in R for p in q], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(R) - 1)], m, 'deco', .03); return R
    def line(f, part, L, r_, m, off=.03): P = [p for p in (on(f, part, x, y, off) for x, y in L) if p]; len(P) > 1 and f.tube(P, r_, m, 'deco', 5)
    def bent(f, pts, part): return [f.bend(p, part) for p in pts]
    def cloth(f, rows, a0, a1, m, part, n=20, cut=(), solid=.05):   # rows = (y, setengah lebar, setengah tebal, cz)
        vs = [(a * math.cos(q), y + (cut[i % len(cut)] if cut and j == len(rows) - 1 else 0), cz + b * math.sin(q)) for j, (y, a, b, cz) in enumerate(rows) for i in range(n + 1) for q in [math.radians(a0 + (a1 - a0) * i / n)]]
        f.mesh(vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(rows) - 1) for i in range(n)], m, part, solid)
    def sash(f, m, k, L=1.0, x=-.42, y0=2.44, y1=2.76):   # selempang pinggang: tiga lilitan + ekor menjuntai
        h = (y1 - y0) / 3
        for i in range(3): r = 1 + .03 * (i % 2); f.loft([(y0 + h * i, .0, 0, .64 * k * r, .47 * k * r), (y0 + h * i + h * .5, 0, 0, .67 * k * r, .50 * k * r), (y0 + h * (i + 1), 0, 0, .64 * k * r, .47 * k * r)], m, T)
        c = V((x * k, (y0 + y1) / 2, -.45 * k)); f.beam(c + V((0, -.13, 0)), c + V((0, .13, 0)), .22, .20, m, T, (0, 0, 1))
        for dx, l, w in ((-.07, L, .22), (.10, L * .74, .19)): f.ribbon([c + V((dx + .04 * math.sin(i * 1.6), -l * i / 5, -.08 - .05 * math.sin(i))) for i in range(6)], [V((0, 0, -1))] * 6, w, m)
    def headwrap(f, m, tails=.75, y=5.12, side=1, knot=True):   # ikat kepala
        f.loft([(y, 0, -.005, .515, .565), (y + .13, 0, .01, .525, .57), (5.36, 0, .04, .47, .52), (5.48, 0, .06, .33, .38), (5.55, 0, .07, .10, .13)], m, H, 16); f.loft([(y - .03, 0, -.005, .54, .59), (y + .10, 0, .005, .545, .595)], m, H, 16)
        if knot:
            c = V((side * .20, y + .04, .60)); f.lathe(f.bend(c - V((.12, 0, 0)), H), f.bend(c + V((.12, 0, 0)), H), [(0, .06), (.08, .11), (.16, .11), (.24, .06)], m, 'deco', 8)
            for dx, l, w in ((-.10, tails, .20), (.12, tails * .75, .17)): f.ribbon([f.bend(c, H) + V((dx * (1 + .4 * i) + .03 * math.sin(i * 1.8), -l * i / 5, .05 + .10 * math.sin(i * .6))) for i in range(6)], [V((0, 0, 1))] * 6, w, m)
    def locks(f, L, m, w=.16, y=4.98, out=.05):   # helai rambut: (sudut, panjang)
        for i, (d, l) in enumerate(L):
            h = f.polar(H, d, y)
            if h: a = V((h[1].x, 0, h[1].z)).normalized(); f.ribbon([h[0] + a * (out + .03 * j) + V((0, .05 - l * j / 4, 0)) + V((-a.z, 0, a.x)) * .035 * math.sin(j * 2 + i) for j in range(5)], [a] * 5, w, m, .06)
    def patch(f, x):   # penutup mata
        f.mesh([(x * .20 + a, 4.90 + b, -.60) for a, b in ((-.15, .10), (.15, .10), (.13, -.06), (0, -.15), (-.13, -.06))], [tuple(range(5))], 'black', H, .07); f.tube(bent(f, [(x * .06, 4.99, -.60), (0, 5.02, -.60), (-x * .30, 5.13, -.56), (-x * .50, 5.18, -.30)], H), .028, 'black', 'deco', 5); f.tube(bent(f, [(x * .32, 4.98, -.58), (x * .48, 4.96, -.34), (x * .53, 4.93, -.05)], H), .028, 'black', 'deco', 5)
    def strap(f, path, w, m, off=.05, sub=8):   # sabuk selempang: kedua tepinya menempel di badan
        Q = [(a[0] + (b[0] - a[0]) * j / sub, a[1] + (b[1] - a[1]) * j / sub) for a, b in zip(path, path[1:]) for j in range(sub)] + [path[-1]]; R = []; m_ = .0145 * f.fat
        for i, (a, y) in enumerate(Q):
            p, q = Q[max(i - 1, 0)], Q[min(i + 1, len(Q) - 1)]; t = V(((q[0] - p[0]) * m_, q[1] - p[1], 0)).normalized() * w / 2; e = [f.polar(U, a + g * -t.y / m_, y + g * t.x) for g in (-1, 0, 1)]
            if all(e): R.append([h[0] + h[1] * off for h in e])
        f.raw().mesh([p for q in R for p in q], [(3 * i + c, 3 * i + c + 1, 3 * i + c + 4, 3 * i + c + 3) for i in range(len(R) - 1) for c in (0, 1)], m, 'deco', .05)
    def hat(f, m, trim, R, pin, lift, crown=.40, tilt=0, y=5.16):   # topi lebar, satu sisi pinggirannya dilipat ke atas (sudut pin)
        N = 28; rows = []
        for q in (0, .35, .7, 1):
            r = [];
            for i in range(N):
                a = 2 * math.pi * i / N; c = max(0, math.cos(a - math.radians(pin))) ** 1.6; s = q * (R + .05 * math.sin(3 * a)); u = c * lift * q ** 1.2; r.append((math.cos(a) * (.50 + s * (1 - .62 * c)), y + u - .10 * q * q * (1 - c) + tilt * math.cos(a) * .1, .02 + math.sin(a) * (.56 + s * (1 - .62 * c))))
            rows.append(r)
        f.mesh([p for r in rows for p in r], [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(3) for i in range(N)], m, H, .06)
        f.tube(bent(f, rows[-1] + rows[-1][:1], H), .038, trim, 'deco', 5)
        f.loft([(y - .06, 0, .02, .53, .585), (y + .16, 0, .03, .53, .58), (y + crown * .75, 0, .05, .49, .54), (y + crown, 0, .06, .36, .41), (y + crown + .05, 0, .06, .14, .17)], m, H, 16); f.loft([(y + .02, 0, .025, .54, .592), (y + .15, 0, .03, .54, .592)], trim, H, 16)
        return rows
    def plume(f, p, D, L, m, w=.30):   # bulu topi melengkung ke belakang
        p = V(p); D = V(D).normalized(); s = V((0, 1, 0)); n = 14; C = [p + D * L * (.25 * q + .75 * q * q) + s * L * (.62 * math.sin(q * 2.35) - .22 * q * q) for q in [i / n for i in range(n + 1)]]; vs = []
        for i, c in enumerate(C):
            q = i / n; d = (C[min(i + 1, n)] - C[max(i - 1, 0)]).normalized(); x = d.cross(D.cross(s)).normalized(); h = w * (.18 + .82 * math.sin(math.pi * min(1, q * 1.02 + .02)) ** .7) * (1 - .55 * q) * (1.12 if i % 2 else .82); vs += [c - x * h - d * h * .35, c + x * h * .7 - d * h * .3]
        f.mesh(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], m, 'deco', .05); f.tube(C, .03, 'linen', 'deco', 5)
    def ropecoil(f, k):   # gulungan tali melintang di badan (bahu kiri -> pinggul kanan)
        for o in (0, .075, .15):
            pts = []
            for i in range(25):
                a = 2 * math.pi * i / 24; hh = f.polar(U, math.degrees(a), 3.42 - .60 * math.cos(a) + .0)
                if hh: pts.append(hh[0] + V((hh[1].x, 0, hh[1].z)).normalized() * (.07 + .02 * (o > .05)) + V((0, o * 1.05 - .08, 0)))
            f.tube(pts, .048, 'rope', 'deco', 6)
    # ---------- senjata: g = genggaman, d = arah bilah / laras, e = sisi tajam (pistol: atas)
    def weapon(f, g, d, e, kind):
        g = V(g); d = V(d).normalized(); e = V(e); e = (e - d * e.dot(d)).normalized(); s = d.cross(e); p = lambda a, b=0, c=0: g + d * a + e * b + s * c; W = 'wpn'
        def plate(out, th, m): n = len(out); f.mesh([p(a, b, c) for c in (-th / 2, th / 2) for a, b in out], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m, W)
        def grip(a0, a1, r, m='rope', st=.10):
            n = max(2, round((a1 - a0) / st)); h = (a1 - a0) / n
            for i in range(n): f.rod(p(a0 + h * i), p(a0 + h * (i + .88)), r, m, W, 8)
        def blade(a0, L, w, curve, th=.05, n=10, m='steel', belly=.25):   # bilah melengkung: punggung + sisi tajam, ujung runcing
            top = []; bot = []
            for i in range(n + 1):
                t = i / n; c = -curve * t * t; q = w * (1 + belly * math.sin(math.pi * t)) * (1 if t < .72 else 1 - ((t - .72) / .28) ** 1.8); top.append((a0 + L * t, c + q * .5)); bot.append((a0 + L * t, c - q * .5 if t < .72 else c - w * .5 * (1 - (t - .72) / .28 * 1.0)))
            top[-1] = bot[-1] = (a0 + L, -curve - .01); plate(top + bot[-2::-1], th, m)
        def ball(c, r, m, n=10): u = (0, r, 0); f.lathe(V(c) - V(u), V(c) + V(u), [(r * (1 - math.cos(q)), max(.01, r * math.sin(q))) for q in [math.pi * i / 8 for i in range(9)]], m, W, n)
        if kind == 'cutlass':   # d1: pedang pendek pelaut
            f.rod(p(-.30), p(-.22), .085, 'iron', W, 8); grip(-.22, .22, .068, 'leather'); blade(.26, 1.95, .21, .24)
            f.tube([p(-.24, .02), p(-.22, .20), p(.0, .27), p(.20, .22), p(.25, .02)], [.035, .05, .055, .06, .05], 'iron', W, 6); f.rod(p(.22), p(.29), .15, 'iron', W, 9); f.tube([p(.25, 0), p(.25, -.24)], .045, 'iron', W, 6)
        if kind == 'axe':   # d2: kapak naik kapal, satu di tiap tangan
            f.tube([p(-.48, .05), p(-.2, 0), p(.6, .03), p(1.72, 0)], [.075, .062, .058, .065], 'wood', W, 8); grip(-.28, .22, .078, 'leather')
            plate([(1.36, -.09), (1.70, -.09), (1.73, .10), (1.79, .30), (1.88, .50), (1.60, .60), (1.30, .54), (1.08, .38), (1.27, .29), (1.35, .14)], .09, 'iron'); plate([(1.88, .50), (1.60, .60), (1.30, .54), (1.08, .38), (1.32, .46), (1.60, .51)], .12, 'steel'); plate([(1.42, -.08), (1.64, -.08), (1.50, -.42)], .09, 'iron'); f.rod(p(1.30), p(1.38), .09, 'rope', W, 8)
        if kind == 'rapier':   # d3: pedang duel tipis panjang
            f.lathe(p(-.42), p(-.26), [(0, .04), (.05, .095), (.11, .095), (.16, .05)], 'brass', W, 8); grip(-.27, .22, .058, 'black'); f.lathe(p(.16), p(.42), [(0, .26), (.05, .285), (.14, .22), (.24, .08)], 'steel', W, 12)
            f.tube([p(.20, -.52), p(.20, .52)], .038, 'brass', W, 6); [f.lathe(p(.20, b), p(.20, b + math.copysign(.12, b)), [(0, .05), (.06, .075), (.12, .03)], 'brass', W, 7) for b in (-.50, .50)]; f.tube([p(-.32, .02), p(-.24, .24), p(.02, .33), p(.20, .27)], .036, 'brass', W, 6)
            f.mesh([p(a, b, c) for a, w in ((.35, .062), (2.9, .036)) for b, c in ((w, 0), (0, .028), (-w, 0), (0, -.028))] + [p(3.12)], [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)] + [(0, 1, 2, 3)], 'steel', W)
        if kind == 'dagger':
            f.lathe(p(-.34), p(-.22), [(0, .04), (.05, .08), (.12, .05)], 'brass', W, 8); grip(-.22, .20, .055, 'black'); f.tube([p(.33, -.36), p(.22, -.24), p(.22, .24), p(.33, .36)], .04, 'brass', W, 6); blade(.24, 1.05, .12, 0, .05, belly=0)
        if kind == 'pistol':   # flintlock satu tangan
            f.tube([p(.30, .15), p(.06, .11), p(-.05, -.02), p(-.12, -.22), p(-.15, -.36)], [.085, .10, .085, .08, .095], 'wood', W, 8); f.lathe(p(-.14, -.33), p(-.165, -.45), [(0, .10), (.07, .115), (.13, .05)], 'brass', W, 8); f.beam(p(.10, .11), p(.95, .13), .13, .13, 'wood', W, e)
            f.lathe(p(.10, .20), p(1.20, .20), [(0, .085), (.3, .075), (1.0, .062), (1.04, .080), (1.10, .080)], 'steel', W, 9); f.lathe(p(1.19, .20), p(1.215, .20), [(0, .045), (.025, .045)], 'dark', W, 8); f.rod(p(.72, .165), p(.80, .165), .10, 'brass', W, 8)
            f.beam(p(.02, .15, .09), p(.34, .15, .09), .05, .11, 'brass', W, e); f.tube([p(.06, .17, .10), p(.0, .34, .10), p(.10, .40, .10)], [.04, .035, .045], 'iron', W, 6); f.tube([p(.20, .05), p(.20, -.10), p(.04, -.14), p(-.04, -.06)], .024, 'brass', W, 5)
        if kind == 'blunderbuss':   # d2 penembak: laras mekar
            f.tube([p(.35, .15), p(.06, .10), p(-.18, -.03), p(-.52, -.12), p(-1.05, -.20)], [.10, .11, .09, .12, .17], 'wood', W, 8); f.beam(p(-1.04, -.20), p(-1.12, -.215), .30, .36, 'brass', W, e); f.beam(p(.10, .11), p(1.15, .13), .16, .15, 'wood', W, e)
            f.lathe(p(.10, .22), p(1.95, .22), [(0, .12), (.5, .105), (1.25, .115), (1.65, .19), (1.80, .26), (1.85, .26)], 'bronze', W, 11); f.lathe(p(1.94, .22), p(1.965, .22), [(0, .19), (.025, .19)], 'dark', W, 10); [f.rod(p(a, .20), p(a + .08, .20), .145, 'iron', W, 9) for a in (.55, 1.05)]
            f.beam(p(.02, .15, .11), p(.40, .15, .11), .05, .13, 'iron', W, e); f.tube([p(.08, .17, .12), p(.0, .38, .12), p(.12, .45, .12)], [.045, .04, .05], 'iron', W, 6); f.tube([p(.24, .04), p(.22, -.14), p(.04, -.18), p(-.06, -.06)], .028, 'brass', W, 5)
        if kind == 'lance':   # d4 A: meriam putar kapal di ujung galah, bilah tombak di bawah larasnya
            f.rod(p(-1.75), p(.95), .115, 'wood', W, 9); f.lathe(p(-1.95), p(-1.68), [(0, .05), (.07, .16), (.27, .16)], 'iron', W, 9); grip(-1.15, -.62, .145); grip(-.26, .28, .145); f.rod(p(.55), p(.66), .17, 'iron', W, 9)
            f.lathe(p(.66), p(3.05), [(0, .10), (.08, .16), (.15, .12), (.22, .29), (.34, .37), (.44, .37), (.46, .33), (1.10, .30), (1.12, .335), (1.24, .335), (1.26, .28), (2.05, .235), (2.10, .29), (2.24, .32), (2.36, .31), (2.39, .27)], 'bronze', W, 14); f.lathe(p(3.03), p(3.065), [(0, .175), (.035, .175)], 'dark', W, 12)
            f.rod(p(1.62, 0, -.46), p(1.62, 0, .46), .085, 'bronze', W, 8)
            for c in (-.41, .41): f.tube([p(1.62, 0, c), p(1.35, -.26, c * .9), p(1.05, -.36, c * .3)], .055, 'iron', W, 6)
            for a, r in ((1.30, .355), (2.35, .30)): f.lathe(p(a), p(a + .13), [(0, r), (.13, r)], 'iron', W, 14); f.beam(p(a + .065, -r + .04), p(a + .065, -.50), .16, .13, 'iron', W, d)
            plate([(1.00, -.40), (1.10, -.36), (3.35, -.36), (3.75, -.33), (4.35, -.40), (3.95, -.66), (3.40, -.76), (2.6, -.70), (1.6, -.62), (1.06, -.55)], .10, 'iron'); plate([(4.35, -.40), (3.95, -.66), (3.40, -.76), (2.6, -.70), (1.2, -.575), (2.6, -.62), (3.40, -.66), (3.86, -.57)], .13, 'steel')
            q = p(1.08, .33); f.tube([q, q + V((.05, .16, 0)), q + V((.16, .26, -.03)), q + V((.25, .22, -.06))], .035, 'rope', W, 5); ball(q + V((.27, .20, -.07)), .06, 'fuse', 7)   # sumbu
        if kind == 'chainshot':   # d4 B: peluru rantai meriam jadi cambuk bola besi
            f.rod(p(-1.25), p(1.55), .115, 'wood', W, 9); f.lathe(p(-1.42), p(-1.18), [(0, .06), (.06, .16), (.24, .16)], 'iron', W, 9); grip(-1.02, -.52, .145); grip(-.26, .28, .145); [f.rod(p(a), p(a + .12), .155, 'iron', W, 9) for a in (.62, 1.05)]
            f.lathe(p(1.35), p(1.75), [(0, .15), (.08, .20), (.28, .20), (.36, .14), (.40, .05)], 'iron', W, 9); o = p(1.72)
            for dx, L, z in ((.42, 1.55, -.10), (-.28, 2.30, .16)):
                x = d * dx + V((0, 0, z)); e_ = o + x * 1.0 + V((0, -L, 0)); chain(f, [o, o + x * .7 + V((0, -L * .35, 0)), e_], .095); c = e_ - V((0, .36, 0)); f.rod(e_ - V((0, .10, 0)), e_ + V((0, .06, 0)), .10, 'iron', W, 8)
                ball(c, .40, 'iron', 14); f.lathe(c + V((0, -.075, 0)), c + V((0, .075, 0)), [(0, .425), (.15, .425)], 'bronze', W, 14)
                for i in range(6): q = math.pi * i / 3; u = V((math.cos(q), 0, math.sin(q))); f.lathe(c + u * .40, c + u * .50, [(0, .06), (.10, .03)], 'bronze', W, 6)
    # ---------- pose
    HOLD = dict(d1=dict(R=('cutlass', (1.28, 2.75, -1.02), (.36, .86, -.36), (.8, -.3, -.5)), L=(None, (-1.32, 2.55, -.62), None)),
                d2=dict(R=('axe', (1.36, 2.72, -1.0), (.42, .86, -.30), (.9, -.4, -.2)), L=('axe', (-1.42, 2.35, -.82), (-.52, .80, -.30), (-.9, -.5, -.2))),
                d3=dict(R=('rapier', (1.18, 2.72, -1.05), (.64, -.50, -.50), (0, 1, 0)), L=('dagger', (-1.05, 3.20, -1.05), (-.34, .88, -.30), (-1, 0, 0))),
                d4=dict(two='lance', rh=(.80, 2.80, -1.22), d=(.86, -.20, -.36), e=(.2, 1, 0), off=-.80))
    AIM = V((-.06, .03, -1))
    def figure(t, ox=0, mode='hold', kind=None):   # mode: hold / bare / aim
        f = Fig(TIERS[t], ox, LEAN[t]); k = FAT[t]; h = HOLD[t]; poles = {}; W = []
        skin, leg, hair = dict(d1=('skin1', 'pants', 'hairb'), d2=('skin2', 'pantsd', 'black'), d3=('skin3', 'pantsd', 'hairb'), d4=('skin4', 'pantsd', 'black'))[t]; rest = lambda x: ((x * 1.16 * k ** .6, 2.16, -.22), None); st = dict(R=(.62, .34), L=(.62, -.30))
        if mode == 'bare': g = dict(R=rest(1), L=rest(-1)); st = dict(R=(.46, .04), L=(.46, -.04))
        elif mode == 'aim' and t == 'd2':
            gd = V((-.42, .02, -1)).normalized(); q = V((.62, 3.55, -.88)); g = dict(R=(q + V((0, -.14, 0)), (.05, 1, -.35)), L=(q + gd * .92 + V((0, .02, 0)), (1, .05, 0))); poles = dict(R=(1, -.5, .2), L=(-1, -.9, 0)); W = [('blunderbuss', q, gd, (0, 1, 0))]
        elif mode == 'aim':
            q = V((.72, 4.02, -1.62)) if t == 'd1' else V((.70, 4.02, -1.55)); g = dict(R=(q + V((0, -.12, 0)), (.0, 1, -.28)), L=rest(-1)); poles = dict(R=(1, -.8, .1)); W = [('pistol', q, AIM, (0, 1, 0))]
            if t == 'd3': q2 = V((-.95, 2.95, -1.30)); d2 = V((-.30, .10, -1)); g['L'] = (q2 + V((0, -.12, 0)), (0, 1, -.28)); poles['L'] = (-1, -.5, .6); W.append(('pistol', q2, d2, (0, 1, 0)))
        elif t == 'd4':
            kind = kind or h['two']; rh, d, e = V(h['rh']), V(h['d']).normalized(), h['e']
            if kind == 'chainshot': rh, d, e = V((.82, 3.05, -1.24)), V((.72, .66, -.18)).normalized(), (-.6, .7, 0)
            g = dict(R=(rh, d), L=(rh + d * h['off'], d)); poles = dict(L=(-1, -.1, -.1)); W = [(kind, rh, d, e)]
        else: g = {n: (h[n][1], h[n][2]) for n in 'RL'}; W = [h[n] for n in 'RL' if h[n][0]]
        J = body(f, t, g, poles, skin, leg, st, hair)
        for q in W: weapon(f, q[1], q[2], q[3], q[0])
        if t == 'd1':   # kelasi perampok: kemeja kebesaran, ikat kepala, tanpa alas kaki
            for n in 'RL': shin(f, J, n, skin); shin(f, J, n, 'pants', 1.42, -.06, .42); _, kn, an = J[n + 'k']; ringat(f, kn, an, .40, .275 * k, .09, 'linend', n + 'leg'); barefoot(f, J, n, skin); arm(f, J, n, 'linen', 'up', 1.36, -.17, .92); s0, el, _, _ = J[n]; ringat(f, s0, el, .90, .325 * k, .16, 'linend', n + 'arm')
            f.loft([(2.62, 0, 0, .64 * k, .47 * k), (2.95, 0, -.02, .70 * k, .50 * k), (3.3, 0, 0, .80 * k, .52 * k), (3.7, 0, .02, .92 * k, .54 * k), (4.0, 0, .05, .94 * k, .48 * k), (4.18, 0, .06, .66 * k, .38 * k)], 'linen', U); hem(f, 2.50, 2.12, .61 * k, .45 * k, 'linen', T, 2, 0, 360, 18, 1.12, .04, 0, .5)
            top = [f.bend((x * .25, 4.24, -.24), U) for x in (-1, 1)]; YS = (4.14, 4.0, 3.85, 3.7, 3.58); wd = lambda y: .05 + .19 * (y - 3.58) / .56
            strip(f, U, [(-wd(y), wd(y), y) for y in YS], skin, .02, top); [line(f, U, [(x * (wd(y) + .02), y) for y in YS], .034, 'linend') for x in (-1, 1)]; [line(f, U, [(-wd(y), y + .03), (0, y), (wd(y), y - .03)], .02, 'leather', .05) for y in (4.0, 3.86, 3.72)]
            sash(f, 'red', k * 1.10, .90, .40); headwrap(f, 'red', .70); locks(f, [(20, .42), (45, .5), (70, .45), (95, .5), (120, .46), (145, .5), (162, .42)], 'hairb')
            h_ = f.polar(H, 184, 4.70); c = f.bend((-.55, 4.60, .04), H); c += V((-.03, 0, 0)); f.tube([c + V((0, .085 * math.cos(q), .085 * math.sin(q))) for q in [2 * math.pi * i / 10 for i in range(11)]], .022, 'brass', 'deco', 5)
        if t == 'd2':   # penyerbu kapal: rompi kulit, gulungan tali + kait, janggut lebat, penutup mata
            for n in 'RL':
                boot(f, J, n, 'leatherd', .34); arm(f, J, n, 'leather', 'fore', 1.18, .30, .92); s0, el, wr, _ = J[n]; [ringat(f, el, wr, q, .275 * k * (1 - .25 * q), .06, 'leatherl', n + 'arm') for q in (.40, .80)]
                _, kn, an = J[n + 'k']; shin(f, J, n, 'pantsd', 1.12, -.05, .45)
            f.loft([(2.60, 0, 0, .60 * k, .45 * k), (2.95, 0, 0, .64 * k, .47 * k), (3.3, 0, 0, .77 * k, .51 * k), (3.7, 0, .02, .90 * k, .535 * k), (4.02, 0, .05, .90 * k, .47 * k), (4.16, 0, .06, .66 * k, .37 * k)], 'leather', U); hem(f, 2.62, 2.02, .60 * k, .45 * k, 'leather', T, 3, 290, 610, 16, 1.18, .06, 0, .35)
            YS = (4.12, 3.9, 3.65, 3.4, 3.15, 2.9); wd = lambda y: .11 + .09 * (y - 2.9) / 1.22; strip(f, U, [(-wd(y), wd(y), y) for y in YS], skin, .02, [f.bend((x * .22, 4.24, -.24), U) for x in (-1, 1)])
            [line(f, U, [(x * (wd(y) + .02), y) for y in YS], .042, 'leatherl') for x in (-1, 1)]; [line(f, U, [(-wd(y), y + .04), (0, y), (wd(y), y - .04)], .024, 'rope', .05) for y in (3.55, 3.3, 3.05)]
            s0, el, _, _ = J['R']; c = s0 + V((.02, .06, 0))   # bahu kanan: tiga lapis kulit berpaku
            for y0, z in ((-.30, .56), (-.12, .48), (.06, .36)): f.rings([[c + V((R * z / .5 * math.cos(q), y0 + y - .28 * R * math.cos(q), R * z / .5 * math.sin(q))) for q in [2 * math.pi * i / 14 for i in range(14)]] for y, R in ((0, .40), (.10, .39), (.26, .27), (.32, .10))], 'leatherd' if y0 != -.12 else 'leather', 'pad')
            for a in (-70, -35, 0, 35, 70): q = math.radians(a); hh = f.ray('pad', c + V((2 * math.cos(q), -.42, 2 * math.sin(q))), c + V((0, -.26, 0))); hh and f.raw().lathe(hh[0] - hh[1] * .01, hh[0] + hh[1] * .06, [(0, .055), (.05, .035), (.07, .01)], 'steel', 'deco', 7)
            ropecoil(f, k); sash(f, 'red', k, .95, .44); f.loft([(2.40, 0, 0, .67 * k, .50 * k), (2.53, 0, 0, .68 * k, .51 * k)], 'leatherd', T); f.beam((0, 2.465, -.50 * k), (0, 2.465, -.58 * k), .26, .22, 'iron', T)
            o = V((-.70 * k, 2.46, .06)); f.rod(o, o - V((0, .62, 0)), .045, 'iron', T, 7)   # kait serbu di pinggul kiri
            for q in (0, 1, 2, 3): u = V((math.cos(q * math.pi / 2 + .5), 0, math.sin(q * math.pi / 2 + .5))); b = o - V((0, .60, 0)); f.tube([b, b + u * .15 - V((0, .06, 0)), b + u * .27 + V((0, .06, 0)), b + u * .26 + V((0, .24, 0))], [.045, .045, .04, .012], 'iron', T, 6)
            headwrap(f, 'redd', .55, side=-1); patch(f, -1); BR(f, 'black', [(-.36, .38), (-.24, .60), (-.12, .74), (0, .80), (.12, .74), (.24, .60), (.36, .38)], .17)
        if t == 'd3':   # pendekar pedang: topi lebar berbulu, kain penutup wajah, jubah sebahu, bot tinggi
            for n in 'RL':
                arm(f, J, n, 'linen', 'up', 1.42, -.12, 1.06); arm(f, J, n, 'linen', 'fore', 1.45, -.06, .52); arm(f, J, n, 'leatherd', 'fore', 1.40, .46, 1.06); s0, el, wr, _ = J[n]; ringat(f, el, wr, .47, .32 * k, .10, 'leatherl', n + 'arm'); shin(f, J, n, 'pantsd', 1.0, -.06, .1); boot(f, J, n, 'leatherd', .06, 1.62)
            f.loft([(2.60, 0, 0, .57 * k, .44 * k), (2.95, 0, 0, .61 * k, .46 * k), (3.3, 0, 0, .74 * k, .50 * k), (3.7, 0, .02, .90 * k, .54 * k), (4.0, 0, .05, .92 * k, .48 * k), (4.18, 0, .06, .60 * k, .36 * k)], 'redd', U); hem(f, 2.62, 1.72, .57 * k, .44 * k, 'redd', T, 1, 292, 608, 18, 1.30, .05, 0, .25)
            line(f, U, [(0, 4.12 - .19 * i) for i in range(8)], .028, 'leatherl')
            for y in (3.95, 3.65, 3.35, 3.05):
                for x in (-.14, .14): p = on(f, U, x, y, 0); p and f.lathe(p, p + V((0, 0, -.05)), [(0, .05), (.05, .035)], 'brass', 'deco', 7)
            f.loft([(2.44, 0, 0, .62 * k, .48 * k), (2.62, 0, 0, .62 * k, .48 * k)], 'leatherd', T); f.beam((0, 2.53, -.46 * k), (0, 2.53, -.58 * k), .25, .24, 'brass', T)
            strap(f, [(228, 4.08), (248, 3.75), (270, 3.4), (296, 3.02), (318, 2.72)], .20, 'leatherl', .06, 10)
            JAG = (.05, .24, .10, .34, .0, .18, .40, .08, .28, .02); cloth(f, [(4.36, .44, .40, .06), (4.26, .92, .56, .08), (4.06, 1.36, .66, .09), (3.5, 1.60, .76, .13), (2.6, 1.66, .90, .20), (1.55, 1.70, 1.04, .28)], 62, 214, 'red', U, 20, JAG)   # jubah menutup bahu kiri & punggung
            f.tube(bent(f, [(-.44, 4.30, -.36), (-.10, 4.16, -.52), (.26, 4.20, -.46), (.46, 4.34, -.16), (.36, 4.42, .22), (.10, 4.40, .42)], U), .045, 'brass', 'deco', 6); q = f.bend((-.42, 4.24, -.42), U); f.lathe(q, q + V((0, 0, -.07)), [(0, .13), (.05, .11), (.07, .04)], 'brass', 'deco', 9)
            f.loft([(4.18, 0, -.16, .42, .44), (4.34, 0, -.14, .47, .52), (4.56, 0, -.09, .505, .575), (4.78, 0, -.05, .515, .60)], 'red', H, 16); f.mesh([(-.10, 4.74, -.62), (.10, 4.74, -.62), (.0, 4.80, -.70), (0, 4.60, -.72)], [(0, 2, 3), (1, 2, 3)], 'red', H, .03)   # kain wajah
            locks(f, [(35, .55), (58, .7), (80, .8), (100, .8), (122, .7), (145, .55)], 'hairb', .18, 4.96); hat(f, 'blackl', 'leatherl', .72, 0, .60, .46)
            plume(f, f.bend((.56, 5.34, -.10), H), (-.18, 0, 1), 1.55, 'redl', .30); q = f.bend((.60, 5.36, -.14), H); f.lathe(q, q + V((.08, 0, 0)), [(0, .11), (.05, .10), (.08, .04)], 'brass', 'deco', 8)
            if mode != 'aim':
                a_, b_ = V((-.62 * k, 2.46, -.05)), V((-.95, 1.05, .95)); f.rod(a_, b_, .062, 'leatherd', T, 7); f.rod(b_, b_ + (b_ - a_).normalized() * .10, .07, 'brass', T, 7)   # sarung pedang
        if t == 'd4':   # kapten miniboss: bendera rampasan di punggung, kaki kayu, janggut kepang dua
            for n in 'RL':
                arm(f, J, n, 'red', 'up', 1.36, -.14, 1.08); arm(f, J, n, 'red', 'fore', 1.42, -.06, .58); s0, el, wr, _ = J[n]; v = wr - el; f.lathe(el + v * .34, el + v * .78, [(0, .33 * k), (.06, .36 * k), (v.length * .44, .30 * k)], 'redd', n + 'arm', 12); ringat(f, el, wr, .36, .368 * k, .06, 'brass', n + 'arm')
            boot(f, J, 'R', 'leatherd', .20, 1.45); shin(f, J, 'R', 'pantsd', 1.12, -.05, .35); _, kn, an = J['Lk']; v = (an - kn).normalized(); foot = V((an.x, 0, an.z)); shin(f, J, 'L', 'pantsd', 1.25, -.06, .22)   # kaki kiri kayu dari potongan tiang
            f.lathe(kn + v * .12, foot, [(0, .30), (.18, .27), (.30, .17), ((foot - kn).length - .30, .12), ((foot - kn).length - .12, .15)], 'wood', 'Lleg', 9); [ringat(f, kn, foot, q, r, .09, 'iron', 'Lleg') for q, r in ((.16, .315), (.34, .20), (.95, .165))]
            f.loft([(2.55, 0, 0, .60 * k, .46 * k), (3.2, 0, 0, .72 * k, .50 * k), (3.65, 0, .02, .87 * k, .54 * k), (4.05, 0, .05, .86 * k, .47 * k)], 'linen', U)
            cloth(f, [(4.24, .60 * k, .38 * k, .06), (4.05, .94 * k, .52 * k, .06), (3.65, .98 * k, .60 * k, .04), (3.1, .84 * k, .57 * k, .02), (2.62, .74 * k, .54 * k, 0)], 292, 608, 'red', U, 26, (), .08); hem(f, 2.64, .72, .74 * k, .55 * k, 'red', T, 2, 298, 602, 22, 1.42, .07, 0, .8)
            for x in (-1, 1):   # kerah & lis mantel
                f.tube(bent(f, [(x * .30, 4.26, -.38), (x * .40, 4.02, -.56), (x * .46, 3.6, -.70), (x * .40, 3.1, -.68), (x * .34, 2.66, -.66)], U), .05, 'brass', 'deco', 6); f.mesh(bent(f, [(x * .28, 4.30, -.36), (x * .78, 4.16, -.42), (x * .84, 3.78, -.64), (x * .46, 3.50, -.74), (x * .40, 3.95, -.62)], U), [tuple(range(5))], 'redd', 'deco', .08)
            f.loft([(2.38, 0, 0, .76 * k, .58 * k), (2.66, 0, 0, .77 * k, .59 * k)], 'leatherd', T); f.beam((0, 2.52, -.56 * k), (0, 2.52, -.68 * k), .42, .36, 'brass', T); f.beam((0, 2.52, -.6 * k), (0, 2.52, -.69 * k), .24, .18, 'leatherd', T)
            hem(f, 2.42, 1.35, .62 * k, .55 * k, 'linend', T, 5, 236, 304, 7, 1.12, .05)
            strap(f, [(222, 4.02), (243, 3.7), (268, 3.32), (292, 3.0), (314, 2.74)], .26, 'leatherl', .07); hs = [f.polar(U, a, y) for a, y in ((240, 3.74), (296, 2.96))]   # selempang berisi dua pistol
            for hh in hs:
                if hh: Fg = Fig(TIERS[t] * .82, ox); weapon(Fg, Fg.world(f.P(hh[0] + hh[1] * .22 + V((.18, .06, 0)))), (-.80, -.58, .0), (-.5, .8, 0), 'pistol')
            BR(f, 'black', [(-.40, .45), (-.30, .72), (-.18, .85), (-.06, .80), (.06, .80), (.18, .85), (.30, .72), (.40, .45)], .19)
            for x in (-1, 1):
                pts = [f.bend((x * .17, 4.30, -.56), H) + V((x * (.03 * i), -.17 * i, -.10 - .07 * math.sin(i * .5))) for i in range(6)]; f.tube(pts, [.15, .19, .14, .17, .11, .04], 'black', 'deco', 8); [f.lathe(pts[i] + V((0, .05, 0)), pts[i] - V((0, .05, 0)), [(0, .155), (.10, .155)], 'redl' if i == 2 else 'brass', 'deco', 9) for i in (2, 4)]
            locks(f, [(12, .8), (35, 1.0), (60, 1.1), (85, 1.1), (110, 1.1), (135, 1.0), (168, .8)], 'black', .22, 4.96); rows = hat(f, 'black', 'brass', .80, 270, .78, .44)
            c = f.bend(V(rows[2][21]) + V((0, .03, -.09)), H); [f.tube([c + V((x * -.20, -.20, -.02)), c + V((x * .20, .20, -.02))], [.03, .045], 'white', 'deco', 6) for x in (-1, 1)]; f.lathe(c, c + V((0, 0, -.06)), [(0, .09), (.06, .06)], 'brass', 'deco', 8)   # lencana dua pedang silang
            # bendera rampasan: tiga galah serbu di punggung, kainnya menggantung lurus (game tanpa angin)
            B = lambda *q: f.bend(q, U)
            for (x0, x1, y1, z1), m, m2, q0, q1, L in (((.30, 1.75, 6.55, 1.70), 'flag2', 'flag3', .46, .93, 1.7), ((-.30, -1.95, 6.35, 1.70), 'flag1', 'redd', .46, .93, 1.6), ((0, -.22, 7.35, 1.95), 'flag3', 'flag2', .62, .95, 1.2)):
                a_, b_ = B(x0, 2.55, .80), B(x1, y1, z1); u = (b_ - a_).normalized(); f.lathe(a_, b_, [(0, .075), ((b_ - a_).length, .06)], 'woodd', 'deco', 7); f.lathe(b_ - u * .06, b_ + u * .50, [(0, .09), (.10, .09), (.18, .05), (.28, .10), (.56, .01)], 'iron', 'deco', 6)
                if abs(x1) < 1: arm_ = V((1, -.04, 0)); c0 = a_ + (b_ - a_) * .90; f.lathe(c0 - arm_ * .75, c0 + arm_ * .75, [(0, .045), (1.5, .045)], 'woodd', 'deco', 6); top = [c0 + arm_ * (-.66 + 1.32 * i / 8) + V((0, 0, .07)) for i in range(9)]
                else: top = [a_ + (b_ - a_) * (q0 + (q1 - q0) * i / 8) + V((0, 0, .07)) for i in range(9)]
                cut = (0, .28, .08, .36, .14, .30, .02, .24, .05); R = [[p + V((.03 * math.sin(i * 1.4 + j), -(L - cut[i] * (j == 4) * 1.0) * j / 4, .10 * math.sin(i * 1.5) * j / 4)) for i, p in enumerate(top)] for j in range(5)]
                for j in range(4): f.raw().mesh(R[j] + R[j + 1], [(i, i + 1, i + 10, i + 9) for i in range(8)], m2 if j == 1 else m, 'deco', .05)
                for i in (0, 4, 8): f.lathe(top[i] + V((0, -.05, -.07)), top[i] + V((0, .07, -.07)), [(0, .10), (.12, .10)], 'rope', 'deco', 7)
            f.loft([(2.95, 0, .74 * k, .42, .16), (3.12, 0, .74 * k, .42, .16)], 'leatherd', U); f.loft([(3.62, 0, .76 * k, .60, .16), (3.78, 0, .76 * k, .60, .16)], 'leatherd', U)
        return f
    def BR(f, m, L, w):   # janggut: dagu + helai + kumis
        N = 18; vs = []   # cambang tinggi di sisi, rendah di depan (mata & pipi tetap terlihat)
        for q, a, b, cz in ((0, .505, .545, .0), (.35, .505, .54, -.03), (.68, .46, .49, -.10), (.88, .37, .42, -.16), (1, .22, .28, -.20)):
            for i in range(N + 1): t = math.radians(172 + 196 * i / N); y = 4.58 + .30 * abs(math.cos(t)) ** 3; vs.append((a * math.cos(t), y + (4.24 - y) * q, cz + b * math.sin(t)))
        f.mesh(vs, [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(4) for i in range(N)], m, H, .07); f.loft([(4.22, 0, -.36, .16, .14), (4.40, 0, -.34, .26, .22)], m, H, 10)
        for x in (-1, 1): f.tube(bent(f, [(x * .02, 4.63, -.66), (x * .20, 4.60, -.66), (x * .36, 4.48, -.56), (x * .42, 4.34, -.50)], H), [.06, .085, .065, .02], m, 'deco', 7)
        for i, (x, l) in enumerate(L): c = f.bend((x, 4.46, -.62 + .55 * x * x), H); a = V((x * .8, 0, -1)).normalized(); f.ribbon([c + a * (.03 + .05 * math.sin(j * .7)) + V((-x * .10 * j / 4 + .02 * math.sin(j * 2 + i), -l * j / 4, 0)) for j in range(5)], [a] * 5, w, m, .08)
    PT = {'g0': (0, 0, 0)}; K.grp('line'); K.man(GAP['man'], 0); PT['manB'] = (GAP['man'], 0, 0)
    for t in TIERS: figure(t, GAP[t]); PT[t + 'B'] = (GAP[t], 0, 0)
    one = lambda t, kind, off=(0, 0, 0): weapon(Fig(TIERS[t]), off, (1, 0, 0), (0, 1, 0), kind)
    for t in TIERS:
        K.grp(t); figure(t); K.grp(t + 'b'); figure(t, mode='bare')
        if t != 'd4': K.grp(t + 'r'); figure(t, mode='aim'); K.grp(t + 'h'); one(t, 'blunderbuss' if t == 'd2' else 'pistol')
    K.grp('d1w'); one('d1', 'cutlass'); K.grp('d2w'); one('d2', 'axe', (0, .7, 0)); one('d2', 'axe', (0, -.7, 0)); K.grp('d3w'); one('d3', 'rapier', (0, .5, 0)); one('d3', 'dagger', (0, -.6, 0)); K.grp('d4w'); one('d4', 'lance')
    for q in ALT: K.grp('a_' + q); figure('d4', kind=q); K.grp('w_' + q); weapon(Fig(TIERS['d4']), (0, 0, 0), (1, 0, 0), (0, 1, 0), q)
    K.studio(PT); V_ = dict(line=(['line'], (-3.3, 5.2, -60), (-3.3, 5.2, 0), (2500, 1000), 36), back=(['line'], (-3.3, 5.2, 60), (-3.3, 5.2, 0), (2500, 1000), 36))
    for t, h in TIERS.items():
        big = t == 'd4'; c = h * (.68 if big else .60 if t == 'd3' else .52); S = h * (1.62 if big else 1.50 if t == 'd3' else 1.30); sz = (900, 1000)
        for n, p in (('front', (0, c, -60)), ('left', (60, c, 0)), ('back', (0, c, 60)), ('right', (-60, c, 0))): V_[f'{t}_{n}'] = ([t + 'b'], p, (0, c, 0), sz, S)
        V_[t + '_q'] = ([t], (-h * 1.0, h * .80, -h * 2.05), (h * (.10 if t < 'd3' else .16), h * (.62 if big else .54), 0), (1200, 1100), None, 48 if not big else 38); V_[t + '_qb'] = ([t], (h * 1.25, h * 1.0, h * 1.95), (h * .06, h * (.62 if big else .52), 0), (1200, 1100), None, 46 if not big else 38)
        V_[t + '_face'] = ([t + 'b'], (-h * .42, h * .94, -h * 1.0), (0, h * (.90 if t > 'd2' else .84), -h * .06), (900, 900), None, 62 if t < 'd3' else 54)
        V_[t + '_w'] = ([t + 'w'], (h * .2, 0, -40), (h * .2, 0, 0), (1200, 1000), h * 1.7)
        if not big: V_[t + '_r'] = ([t + 'r'], (-h * 1.55, h * .72, -h * 1.75), (0, h * .56, -h * .08), (1400, 1100), None, 40); V_[t + '_h'] = ([t + 'h'], (h * .12, 0, -40), (h * .12, 0, 0), (1200, 700), h * 1.0)
    for q in ALT: h = 8; V_['a_' + q] = (['a_' + q], (-h * 1.0, h * .80, -h * 2.05), (h * .16, h * .62, 0), (1200, 1100), None, 38); V_['af_' + q] = (['a_' + q], (0, 5.4, -60), (0, 5.4, 0), (1200, 1000), 15); V_['aw_' + q] = (['w_' + q], (h * .17, 0, -40), (h * .17, 0, 0), (1200, 1000), h * 1.6); V_['at_' + q] = (['w_' + q], (h * 1.15, h * .5, -h * 1.45), (h * .20, 0, 0), (1200, 1000), None, 46)
    if sys.argv[-1] == '?': print('NAMA', list(V_)); return
    K.run(V_)

INFO = dict(
    d1=('Deckhand', '5 stud', 'Kelasi perampok · 5 stud · polos, tanpa zirah', ['Ikat kepala & selempang merah = tanda Raiders', 'Kemeja kebesaran, lengan digulung', 'Celana sebetis, tanpa alas kaki', 'Badan kurus, kuda-kuda siap menerjang'], 'Cutlass, satu tangan', 'Flintlock, satu tangan'),
    d2=('Marauder', '5,5 stud', 'Penyerbu kapal · 5,5 stud · kulit sebagian', ['Janggut lebat, penutup mata', 'Rompi kulit, bahu kanan berlapis & berpaku', 'Gulungan tali di badan, kait serbu di pinggul', 'Pelindung lengan & bot kulit'], 'Sepasang kapak serbu, satu di tiap tangan', 'Blunderbuss, laras mekar, dua tangan'),
    d3=('Corsair', '6,5 stud', 'Pendekar pedang · 6,5 stud · ramping, tanpa zirah', ['Topi lebar, satu sisi dilipat, bulu merah', 'Kain merah menutup separuh wajah', 'Jubah hanya di bahu kiri & punggung', 'Lengan kemeja gembung, bot tinggi terlipat'], 'Rapier di kanan, belati penangkis di kiri', 'Sepasang flintlock'),
    d4=('Broadside Captain', '8 stud', 'Miniboss · 8 stud · kapten perampok', ['Bendera rampasan di tiga galah punggung', 'Topi berpinggiran depan tegak', 'Janggut hitam dikepang dua', 'Mantel merah, dua pistol di selempang', 'Kaki kiri kayu dari potongan tiang'], 'Broadside Lance: meriam putar + bilah tombak, dua tangan', None))
def sheets(D, dst):
    from enemy_sheet import lineup, tier, options
    N = {t: v[:2] for t, v in INFO.items()}; N['d4'] = ('Broadside Captain (miniboss)', '8 stud')
    lineup(D, dst, 'Pirate', N, 'Satu skala untuk semua. Tinggi dihitung sampai ubun-ubun; topi, bulu, dan bendera menambah di atasnya.')
    for t, (a, _, b, L, w, h) in INFO.items(): tier(D, f'{dst}/Pirate_{t[1]}_{a.replace(" ", "")}.png', t, f'{t} · {a}', b, L, w, h, 'Versi penembak')
    options(D, f'{dst}/Pirate_4b_Pilihan_Senjata.png', 'd4 · Broadside Captain: pilihan senjata', 'Badan sama, hanya senjatanya yang berbeda. Dua-duanya dipegang dua tangan.', (
        ('lance', 'A · Broadside Lance (saran)', 'Meriam putar kapal di ujung galah, bilah tombak di bawahnya.\nSerangan khusus: menerjang menusuk, lalu menembak dan terlontar mundur.'),
        ('chainshot', 'B · Chain-Shot Flail', 'Peluru rantai meriam jadi cambuk dua bola besi.\nSerangan khusus: putaran bola yang makin melebar.')))

if __name__ == '__main__':
    if 'bpy' in sys.modules: build()
    else:
        from enemy_sheet import render
        N = ['line', 'back'] + [f'{t}_{v}' for t in TIERS for v in ('front', 'left', 'back', 'right', 'q', 'qb', 'face', 'w', 'r', 'h') if not (t == 'd4' and v in 'rh')] + [f'{v}_{q}' for q in ALT for v in ('a', 'af', 'aw', 'at')]
        render(os.path.abspath(__file__), N, sheets, f'{HERE}/../sketches')
