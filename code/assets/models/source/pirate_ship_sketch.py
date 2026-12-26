# Sketsa kapal faksi Pirate (Raiders) d1-d4 (tingkat = jumlah tiang). Blok kasar, bukan aset final. Ukuran sama dengan kapal Skeleton (SPEC).
#   blender --background --python pirate_ship_sketch.py -- <folder render> [nama tampak ...]
# Tema (user 2026-12-26): gagah & seram, TANPA kemewahan (tanpa emas, kuningan, ukiran, singa). Kayu hitam berlapis ter, besi tempa, layar merah kusam bertambal.
# Tiap tingkat mengikuti tokoh Pirate setingkat (kelasi -> penyerbu berkapak -> pendekar -> kapten bermeriam tombak).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from enemy_ship_sketch_kit import *
COL.update(rust=(.24, .13, .085), wood=(.092, .068, .056), plank=(.20, .135, .09), dark=(.024, .020, .020), sail=(.205, .026, .026), soot=(.085, .016, .018), canvas=(.50, .44, .34), paint=(.17, .028, .025), iron=(.13, .14, .16), steel=(.30, .32, .35),
           hide=(.155, .080, .045), black=(.035, .033, .038), feather=(.055, .050, .056), featherl=(.115, .105, .11), beast=(.105, .060, .046), skin=(.62, .38, .24), blue=(.10, .15, .21), ochre=(.24, .17, .085), glow=(1., .52, .14))
mat('glow').node_tree.nodes['Color Ramp'].color_ramp.elements[1].color = (*COL['glow'], 1); mat('glow').node_tree.nodes['Color Ramp'].color_ramp.elements[0].color = (*COL['glow'], 1)

def tube(P, R, m, n=8, flat=1.):   # batang melengkung meruncing: P = titik, R = jari-jari, flat = gepeng ke samping
    P = [V(p) for p in P]; vs = []; u = None
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        if u is None: u = V((1, 0, 0)) if abs(d.x) < .8 else UP
        u = (u - d * u.dot(d)).normalized(); w = d.cross(u)
        for j in range(n): a = 2 * math.pi * (j + .5) / n; vs.append(p + (u * math.cos(a) * flat + w * math.sin(a)) * R[i])
    mesh(vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)] + [tuple(range(n)), tuple(range((len(P) - 1) * n, len(P) * n))], m)

class Pirate(Ship):
    flagc = 'black'
    # ---- kain: utuh, tepi bawah terkikis, bagian bawah menghitam kena asap mesiu, tambalan kain layar
    patches = 1
    def ragged(s, n, tear, a, b, c):
        ph = s.r.uniform(0, 6); return [1 - tear * (.16 + .14 * math.sin(i * .8 + ph) + (s.r.uniform(.25, .7) if s.r.random() < .16 else 0)) for i in range(n + 1)]
    def sew(s, vs, tri, ny):
        a = {}; ph = s.r.uniform(0, 6)
        for (i, j, k), f in tri.items(): a.setdefault('soot' if j / ny > .80 + .06 * math.sin(i * .7 + ph) else 'sail', []).append(f)
        for m, F in a.items():
            use = sorted({v for f in F for v in f}); ix = {v: q for q, v in enumerate(use)}; mesh([vs[v] for v in use], [tuple(ix[v] for v in f) for f in F], m, True, .1)
        n = len(vs) // (ny + 1)
        used = set()
        for _ in range(s.patches):   # tambalan mengikuti lengkung kain, tidak menutupi lambang (tengah) atau lubang
            for _ in range(40):
                w, h = s.r.choice(((3, 2), (4, 2), (3, 3))); i, j = s.r.choice((s.r.randrange(1, max(2, n // 3 - 2)), s.r.randrange(min(n * 2 // 3, n - w - 2), n - w - 1))), s.r.randrange(1, ny - h - 2)
                
                if all((i + a_, j + b_, 0) in tri for a_ in range(w) for b_ in range(h)) and not used & {(i + a_, j + b_) for a_ in range(-1, w + 1) for b_ in range(-1, h + 1)}: used |= {(i + a_, j + b_) for a_ in range(w) for b_ in range(h)}; break
            else: continue
            P = [V(vs[(j + b_) * n + i + a_]) for b_ in range(h + 1) for a_ in range(w + 1)]; mesh(P, [(b_ * (w + 1) + a_, b_ * (w + 1) + a_ + 1, (b_ + 1) * (w + 1) + a_ + 1, (b_ + 1) * (w + 1) + a_) for b_ in range(h) for a_ in range(w)], 'canvas', True, .42)
    def emblem(s, patch):   # lambang d4: dua meriam bersilang, dicat kasar
        for g in (-1, 1):
            a = math.radians(90 - g * 47); d = lambda r_, q: (r_ * math.cos(a) - q * math.sin(a), r_ * math.sin(a) + q * math.cos(a)); o = .5 if g < 0 else .62
            patch([d(-.95, -.20), d(.85, -.135), d(.85, .135), d(-.95, .20)], o, 'canvas', 4); patch([d(.85, -.21), d(1.1, -.21), d(1.1, .21), d(.85, .21)], o, 'canvas', 3)
            patch([d(-1.04, -.25), d(-.90, -.25), d(-.90, .25), d(-1.04, .25)], o + .05, 'canvas', 3); patch([d(-1.25, -.09), d(-1.04, -.09), d(-1.04, .09), d(-1.25, .09)], o, 'canvas', 2)
    # ---- lambung
    def paintband(s, gap=.12):   # pita cat merah kusam di antara dua lis, terkelupas
        for side in (-1, 1):
            n = 40; b = lambda t, d: s.b(t, s.top(t) - d); d0, d1 = s.rail + .55, s.rail + .5 + .30 * s.D; vs = [s.P(i / n, b(i / n, d), side, .27) for i in range(n + 1) for d in (d0, (d0 + d1) / 2, d1)]
            mesh(vs, [(i * 3 + j, i * 3 + 3 + j, i * 3 + 4 + j, i * 3 + 1 + j) for i in range(n) for j in (0, 1) if s.r.random() > gap], 'paint', True)
    def plate(s, side, t0, t1, b0, b1, m, out=.35, rivet='iron', wav=0., step=1.6, flare=0.):   # lempeng yang mengikuti kulit lambung + paku di tepinya
        n, k = 6, 5; ph = s.r.uniform(0, 6); lo = lambda u: b0 + wav * abs(math.sin(ph + u * 5)); at = lambda u, v, o=0.: s.P(t0 + (t1 - t0) * u, lo(u) + (b1 - lo(u)) * v, side, out + o + flare * u)
        mesh([at(i / n, j / k) for i in range(n + 1) for j in range(k + 1)], [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k)], m, True, .3)
        if rivet:
            c = max(2, round((t1 - t0) * s.L / step)); q = max(1, round((b1 - b0) * (s.top(t0) - s.keel(t0)) / step))
            for u, v in [((i + .5) / c, f) for i in range(c) for f in (.08, .92)] + [(f, (j + .5) / q) for j in range(q) for f in (.06, .94)]: p = V(at(u, v)); nn = V((side, 0, 0)); lathe(p, p + nn * .24, [(0, .24), (.24, .14)], rivet, 6)
    def stakes(s, T, b, l, w, m='plank'):   # pancang runcing penolak penyerbu
        for t in T:
            for g in (-1, 1): p = V(s.P(t, b, g, -.5)); d = (V((g, .42, -.30))).normalized(); cyl(p, p + d * l * .72, w, m, 7, w * .85); cyl(p + d * l * .68, p + d * l * 1.05, w * 1.12, 'iron', 7, .03)
    def grapple(s, side, t, drop, k=1.):   # kait serbu tergantung di pagar
        a = V(s.P(t, 1.02, side, .35)); y = s.top(t) - drop; e = V(s.P(t, clamp(s.b(t, y)), side, .75)); beam(a, e, .22 * k, .22 * k, 'rope')
        lathe(e + UP * .3 * k, e - UP * 1.5 * k, [(0, .16 * k), (.3 * k, .26 * k), (1.8 * k, .2 * k)], 'steel', 7); o = e - UP * 1.45 * k
        for d in (V((0, 0, 1)), V((0, 0, -1)), V((side, 0, 0))): tube([o, o + (d * .62 - UP * .30) * k, o + (d * 1.15 + UP * .15) * k, o + (d * 1.22 + UP * .95) * k], [.2 * k, .19 * k, .16 * k, .03], 'steel', 6)
        c = V(s.P(t + 1.1 / s.L, 1.0, side, .5))   # gulungan tali di pagar
        for r_ in (.95, .62):
            for i in range(10): p, q = [c + V((0, r_ * k * math.sin(j * .628) - .5 * k, r_ * k * math.cos(j * .628))) for j in (i, i + 1.1)]; beam(p, q, .24 * k, .24 * k, 'rope')
    def gangway(s, side, t0, t1, b, h):   # papan penyeberangan terikat di sisi buritan, ujungnya bercakar besi
        n = 8; at = lambda u, v, o=0.: V(s.P(t0 + (t1 - t0) * u, b + (v - .5) * h / (s.top(t0) - s.keel(t0)) + .02 * u, side, .75 + o))
        for j in (0, 1, 2): mesh([at(i / n, (j + q) / 3) for i in range(n + 1) for q in (.03, .97)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], 'plank', True, .3)
        for u in (.08, .29, .5, .71, .92): beam(at(u, -.04, .25), at(u, 1.04, .25), .4, .3, 'dark')
        for v in (.14, .86): p = at(0, v, .1); tube([p + V((0, 0, .8)), p - V((0, 0, .8)), p - V((-side * .9, 0, 1.9)), p - V((-side * 2., 0, 2.))], [.24, .24, .2, .04], 'iron', 6)
        for u in (.2, .8): q = at(u, 1); beam(at(u, -.1, .35), V(s.P(t0 + (t1 - t0) * u, 1.01, side, .3)), .22, .22, 'rope')
    def cutter(s, y0, y1, k):   # mata kapak besi di linggi (seperti kapak Marauder)
        a = s.stem(y1, -.3); c = s.stem(y0, -.3); m = s.stem((y0 + y1) / 2, 0); h = (y1 - y0) / 2; mid = V((0, (y0 + y1) / 2, 0)); f = lambda z, y: V((0, mid.y + y * h, m.z - z * k))
        body = [a, f(1.1, .80), f(2.5, 1.18), f(3.15, .55), f(3.35, 0), f(3.1, -.55), f(2.3, -1.12), f(.95, -.80), c]; mesh(body, [tuple(range(9))], 'iron', False, .75)
        E = body[2:7]; I = [p + V((0, 0, .75 * k)) + V((0, (mid.y - p.y) * .10, 0)) for p in E]; mesh(E + I, [(i, i + 1, i + 6, i + 5) for i in range(4)], 'steel', False, .95)
        for y in (.55, 0, -.55): p = s.stem(mid.y + y * h, .3 * k); lathe(p - V((.75, 0, 0)), p + V((.75, 0, 0)), [(0, .3), (1.5, .3)], 'steel', 8)
        for y in (.5, -.4):   # pengikat besi memeluk haluan
            for g in (-1, 1):
                P = [V(s.P(t, clamp(s.b(t, mid.y + y * h)), g, .3)) for t in (.0, .02, .045, .08)]
                for p, q in zip(P, P[1:]): beam(p, q, .3, .8, 'iron')
        return f(2.8, 0)
    # ---- kepala haluan
    def raptor(s, y, k):   # burung pemangsa hitam: separuh belakang terbenam di haluan, paruh besi terbuka
        c = s.stem(y, -.30 * k); q = lambda x, h, z: c + V((x, h, -z)) * k; g = ellip(c, (.98 * k, 1.0 * k, 1.35 * k), 0, 180, 'feather', 8)
        tube([q(0, .12, .85), q(0, .20, 1.55), q(0, .08, 2.15), q(0, -.32, 2.55), q(0, -.92, 2.58)], [.66 * k, .56 * k, .42 * k, .25 * k, .03], 'steel', 8, .82)
        tube([q(0, -.52, .80), q(0, -.66, 1.40), q(0, -.80, 1.95)], [.42 * k, .28 * k, .04], 'steel', 8, .95); tube([q(0, -.25, .9), q(0, -.34, 1.75)], [.36 * k, .14 * k], 'paint', 6)
        for d in (-1, 1):
            e = q(d * .74, .28, .98); lathe(e, e + V((d * .30, .02, -.16)) * k, [(0, .28 * k), (.2 * k, .24 * k), (.33 * k, .10 * k)], 'canvas', 9); lathe(e + V((d * .26, .02, -.14)) * k, e + V((d * .38, .03, -.2)) * k, [(0, .11 * k), (.12 * k, .08 * k)], 'black', 7)
            tube([q(d * .98, .92, .10), q(d * 1.02, .70, .75), q(d * .66, .44, 1.45), q(d * .30, .34, 1.75)], [.16 * k, .26 * k, .22 * k, .06 * k], 'feather', 6)   # alis menukik = marah
        for i in range(5):   # jambul tersapu ke belakang, rebah di haluan
            for d in (-1, 1): p = V(g(28 + i * 26, d * (80 + i * 5), .92)); w = (V((d * .75, .55 - i * .24, 1.05))).normalized(); tube([p, p + w * .8 * k, p + w * 1.45 * k + UP * .05 * k], [.26 * k, .20 * k, .02], ('feather', 'featherl')[i % 2], 5, .6)
        return q(0, .1, 2.2)
    def wing(s, side):   # sayap menyapu ke belakang di kulit lambung; ujung bulunya terangkat
        def quill(t0, b0, t1, b1, w, o, m, lift):
            n = 7; vs = []
            for i in range(n + 1):
                f = i / n; k = w * (.55 + .45 * math.sin(min(1, f * 1.6 + .15) * math.pi / 2)) * (1 - max(0, f - .72) / .28 * .92); t = t0 + (t1 - t0) * f; b = b0 + (b1 - b0) * f + .05 * math.sin(math.pi * f); out = o + lift * f ** 2
                vs += [s.P(t, b - k, side, out), s.P(t + .008 * (1 - f), b + k, side, out + .22)]
            mesh(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], m, True, .28)
        for i in range(8): quill(.055 + .004 * i, .90 - .052 * i, .385 - .026 * i, .93 - .073 * i, .036, .35 + .07 * (8 - i), 'feather', 1.5)
        for i in range(7): quill(.045 + .004 * i, .89 - .052 * i, .235 - .012 * i, .92 - .062 * i, .034, .95 + .06 * (7 - i), 'featherl', .9)
        for i in range(6): quill(.035 + .003 * i, .88 - .056 * i, .135 - .006 * i, .90 - .06 * i, .036, 1.35 + .05 * (6 - i), 'feather', .5)
        ps = [V(s.P(t, b, side, o)) for t, b, o in ((.012, .60, .5), (.022, .74, 1.1), (.045, .87, 1.7), (.09, .955, 1.7), (.15, .985, 1.2))]; tube(ps, [.5, .75, .8, .6, .15], 'feather', 6)
    def bull(s, y, k):   # kepala banteng kayu gelap berpelat besi, menggeram, hidungnya bercincin besi (user: tanpa meriam di mulut)
        c = s.stem(y, -.25 * k); q = lambda x, h, z: c + V((x, h, -z)) * k; ellip(c, (1.12 * k, 1.12 * k, 1.25 * k), 0, 180, 'wood', 5)
        def block(R, m):   # balok bertingkat: (z, y, setengah lebar, setengah tinggi)
            vs = [q(a * w * e, h + b * t * f, z) for z, h, w, t in R for a, b, e, f in ((-1, -1, .72, 1), (1, -1, .72, 1), (1, -1, 1, .55), (1, 1, 1, .55), (1, 1, .72, 1), (-1, 1, .72, 1), (-1, 1, 1, .55), (-1, -1, 1, .55))]
            n = 8; mesh(vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(R) - 1) for j in range(n)] + [tuple(range(n)), tuple(range((len(R) - 1) * n, len(R) * n))], m)
        block([(.25, .56, 1.12, .72), (.95, .42, .92, .66), (1.70, .16, .72, .54), (2.10, .06, .90, .56), (2.50, .00, .80, .42)], 'beast')   # moncong atas: menyempit lalu melebar di hidung
        block([(.25, -.92, .92, .34), (1.2, -1.06, .72, .24), (1.95, -1.00, .70, .20), (2.2, -.92, .54, .13)], 'beast')   # rahang bawah
        block([(.15, 1.10, .84, .20), (.95, 1.04, .60, .14), (1.75, .68, .34, .11), (1.98, .60, .12, .06)], 'steel')   # pelat dahi meruncing ke hidung
        for d in (-1, 1):
            for z in (.35, .75, 1.15): p = q(d * .36, 1.20 - (z - .35) * .25, z); lathe(p, p + UP * .16 * k, [(0, .09 * k), (.16 * k, .05 * k)], 'iron', 6)
            e = q(d * .90, .66, 1.0); lathe(e, e + V((d * .30, .02, -.16)) * k, [(0, .27 * k), (.30 * k, .15 * k)], 'glowless', 8)
            tube([q(d * 1.20, 1.24, .30), q(d * 1.18, 1.04, .90), q(d * .92, .74, 1.45), q(d * .66, .60, 1.72)], [.16 * k, .24 * k, .18 * k, .04 * k], 'dark', 6)   # alis menukik
            p = q(d * .80, .10, 2.24); lathe(p, p + V((d * .16, .0, -.10)) * k, [(0, .17 * k), (.15 * k, .12 * k)], 'void', 7)   # lubang hidung di sisi
            tube([q(d * .70, .86, .05), q(d * 1.60, 1.16, .0), q(d * 2.35, 1.16, .45), q(d * 2.70, 1.40, 1.35), q(d * 2.45, 2.00, 2.25)], [.50 * k, .47 * k, .38 * k, .25 * k, .03], 'canvas', 9)   # tanduk ke depan
            tube([q(d * .72, .87, .05), q(d * 1.25, 1.06, .02)], [.60 * k, .58 * k], 'iron', 9); tube([q(d * 2.60, 1.31, 1.05), q(d * 2.72, 1.44, 1.45), q(d * 2.42, 2.06, 2.38)], [.31 * k, .25 * k, .03], 'steel', 9)
            for z in (.95, 1.45, 1.95): p = q(d * .58, -.90, z); tube([p, p + UP * .42 * k], [.13 * k, .02], 'canvas', 5)   # gigi bawah
        R = [q(.40 * math.sin(a), -.42 - .40 * math.cos(a), 2.46) for a in [i * math.pi / 6 for i in range(13)]]   # cincin hidung
        for u, w in zip(R, R[1:]): beam(u, w, .13 * k, .13 * k, 'steel', (0, 0, 1))
        lathe(q(0, -.66, .5), q(0, -.66, 1.8), [(0, .5 * k), (1.3 * k, .42 * k)], 'void', 8)
        return q(0, -.75, 2.46), q(2.7, 1.4, 1.35)
    def trophy(s, x, l, lean, m, k):   # bendera rampasan: tiang miring di pagar buritan, kain robek
        a = V(s.S(x, s.rows[-1][1], -.2)) - UP * .6; d = V((lean, 1, .34)).normalized(); b = a + d * l; cyl(a, b, .26 * k, 'plank', 7, .16 * k); cyl(b, b + d * 1.5 * k, .3 * k, 'iron', 6, .03)
        o = b - d * .4; w = V((.42, -.10, .9)).normalized(); n = 9; L = 6.4 * k; H = 4.3 * k; wave = lambda f: V((1, 0, -.4)) * math.sin(f * 6 + x) * .45 * k * f; vs = []
        for i in range(n + 1):   # tepi bawah & ujung kain tercabik
            f = i / n; g = 1 - (.10 + (.42 if i % 3 == 1 else .06) * s.r.uniform(.7, 1.2) + .28 * f); vs += [o + w * L * f + wave(f) - UP * H * .10 * f, o + w * L * f * .96 + wave(f) - UP * H * .46, o + w * L * f * (1 - .20 * (i % 2)) + wave(f) - UP * H * g]
        for j, c in ((0, m), (1, 'canvas' if m != 'canvas' else 'black')): mesh([vs[i * 3 + j + h] for i in range(n + 1) for h in (0, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], c, True, .14)
        return o + w * L * .5 - UP * H * .5
COL.update(glowless=(.42, .05, .035))   # mata cat merah, tidak menyala

def pcrew(x, y, z, face=0, t=1):   # awak patung Pirate: balok R15, ikat kepala merah / topi
    q = lambda a, b, c: (x + a * math.cos(face) - c * math.sin(face), y + b, z + a * math.sin(face) + c * math.cos(face)); sh, sl = {1: ('blue', 'canvas'), 2: ('hide', 'skin'), 3: ('sail', 'canvas')}[t]
    for d in (-.5, .5): beam(q(d, 0, 0), q(d, 2, 0), .9, .9, 'dark'); beam(q(d * 3, 3.9, 0), q(d * 3, 2., -.2), .85, .85, sl)
    beam(q(0, 2, 0), q(0, 3.95, 0), 1.95, 1., sh); beam(q(-1, 2.15, 0), q(1, 2.15, 0), 1.15, .35, 'soot'); beam(q(0, 4., 0), q(0, 5.1, 0), 1.15, 1.15, 'skin')
    if t == 3: beam(q(-1.1, 5.1, 0), q(1.1, 5.1, 0), 2., .22, 'black'); beam(q(0, 5.1, 0), q(0, 5.75, 0), 1.2, 1.2, 'black')
    else: beam(q(0, 4.75, 0), q(0, 5.25, 0), 1.3, 1.3, 'sail')
    if t == 2: beam(q(0, 4., -.6), q(0, 4.5, -.6), 1., .2, 'black')
def barrel(x, y, z, k=1.): lathe((x, y, z), (x, y + 2.4 * k, z), [(0, .75 * k), (.6 * k, .95 * k), (1.8 * k, .95 * k), (2.4 * k, .75 * k)], 'hide', 10); [cyl((x, y + h * k, z), (x, y + (h + .2) * k, z), .97 * k, 'iron', 10) for h in (.5, 1.7)]
def crate(x, y, z, k=1.):
    beam((x, y, z), (x, y + 1.8 * k, z), 1.9 * k, 1.9 * k, 'plank')
    for h in (.12, 1.68): beam((x - 1.02 * k, y + h * k, z), (x + 1.02 * k, y + h * k, z), 2.05 * k, .22 * k, 'dark')

# ================= d1 SLOOP (Deckhand: kelasi, paling polos)
A = Pirate(**SPEC['A'], win=(5.35, 7.75), aura=False, inner=(), holes={}); z = A.z(.42)
grp('A'); A.shell(); A.paintband(.2); A.deck(A.D, .05, 1); [A.port(t, A.D + .55, .78) for t in (.50, .69)]; A.mast(.42, 29, .62); A.patch(1, .36, .46, 3, 2.3); A.patch(-1, .60, .46, 2, 2.1); A.patch(1, .84, .60, 2, 1.6)
A.bowsprit(8.5, 3.4, .75); A.beak(.62); A.bigwin(5.35, 7.75, .60, 4); sternlamp(A, .75); wheel(A.D, A.z(.88), .9); A.shroud(.42, 20, .04)
p_ = A.P(.17, .52, 1, .75); e_ = A.anchor(p_, .85); beam(e_, A.P(.17, 1.01, 1, .3), .2, .2, 'rope')
barrel(3.2, A.D, A.z(.30), .9); barrel(3.6, A.D, A.z(.36), .9); crate(-3.4, A.D, A.z(.30)); crate(-3.3, A.D, A.z(.36), .8)
grp('As'); A.patches = 1; A.flag(.42, 26.6, .7); A.square(.42, 26, 5.2, 7.5, 10, 1.3, holes=0); A.patches = 3; A.square(.42, 20, 9.6, 10.5, 12.5, 2.2, holes=1); A.patches = 1; A.side((0, 18.6, z + .8), (0, A.D + 5.4, z + .8), (1.2, 23.6, z + 8.6), (2.2, A.D + 6.6, z + 13.6), 1.7, spar=True, holes=0); jibs(A, .42, (22,), .22, 2.2)
grp('Ac'); pcrew(-1.2, A.D, A.z(.83)); pcrew(1.2, A.D, A.z(.22), .4)

# ================= d2 BRIGANTINE (Marauder: sepasang kapak, bahu kulit, gulungan tali + kait serbu)
C = Pirate(**SPEC['C'], win=(9.2, 12.5), aura=False, inner=(), holes={}); z = C.z(.62)
grp('C'); C.shell(); C.paintband(); C.deck(C.D, .05, .74); QC = C.top(.80) + .5; C.deck(QC, .74, 1); C.bulkhead(.74, C.D, QC); [C.port(t, C.D + .5, .9) for t in (.42, .545, .67)]
C.mast(.30, 39, .82); C.mast(.62, 40, .82); C.nest(.62, 28.5, 1.5); C.bowsprit(13, 5.4, 1.); C.bigwin(9.2, 12.5, .66, 5); sternlamp(C, 1.); wheel(QC, C.z(.88)); C.patch(-1, .56, .42, 2, 2.4)
axe = C.cutter(1.6, 8.4, 1.55); C.shroud(.30, 27, .03); C.shroud(.62, 28, .03)
for g_ in (-1, 1):
    for i_, (a_, b_) in enumerate(((.235, .335), (.145, .25), (.05, .16))): C.plate(g_, a_, b_, .60 - .02 * i_, 1.0, 'hide', .30 + .16 * i_, 'steel', .07, 1.7)   # kulit bersusun seperti bahu Marauder
    for t_, l_ in ((.365, 4.2), (.482, 5.4), (.61, 4.6)): C.grapple(g_, t_, l_, 1.05)
C.gangway(1, .75, .96, .70, 2.5); C.gangway(-1, .75, .96, .70, 2.5)
grp('Cs'); C.flag(.62, 37, .95); C.flag(.30, 36.2, .8); C.square(.30, 35.4, 7, 9.5, 12.5, 1.6, holes=0); C.square(.30, 27.4, 12, 13, 15.5, 2.6, holes=1); C.patches = 0; C.square(.62, 36.4, 7, 9.5, 12, 1.6, holes=1); C.patches = 2
C.side((0, 26.5, z + .9), (0, QC + 5.4, z + .9), (1.2, 32.5, z + 12), (2.6, QC + 6.8, z + 18.5), 2., spar=True, holes=1); C.patches = 0; jibs(C, .30, (30, 24), .19, 2.8); y_ = C.z(.30); C.side((0, 27, z - 1.1), (0, 15.5, y_ + 3), (0, 26.6, z - .9), (1.8, 16, z - 2), 1.8)
grp('Cc'); pcrew(-1.6, QC, C.z(.85), 0, 2); pcrew(2.6, C.D, C.z(.46), .5); pcrew(-2.8, C.D, C.z(.38), -.6)

# ================= d3 GALLEON (Corsair: pendekar bertopi bulu, jubah, pedang tipis)
G = Pirate(**SPEC['G'], win=(12.6, 17.2), aura=False, inner=(), holes={}); z = G.z(.79); y_ = G.z(.51)
grp('G'); G.shell(); G.paintband(); G.deck(G.D, .05, .70); QG = G.top(.76) + 1.8; G.deck(QG, .70, 1); G.bulkhead(.70, G.D, QG); [G.port(t, G.D - 1.7, .98) for t in (.555, .635, .715, .795, .87)]
G.mast(.25, 47, 1.02); G.mast(.51, 52, 1.12); G.mast(.79, 43, .9, QG); G.nest(.51, 30.6, 1.9); G.bowsprit(17, 7., 1.3); G.bigwin(12.6, 17.2, .68, 6); sternlamp(G, 1.3); wheel(QG, G.z(.90), 1.1); G.patch(1, .47, .40, 2, 2.6); G.patch(-1, .62, .40, 2, 2.6)
face = G.raptor(G.nose.y - 5.0, 3.1); [G.wing(g_) for g_ in (-1, 1)]
d_ = (G.tip - G.nose).normalized(); tube([G.tip - d_ * 1.2, G.tip + d_ * .3, G.tip + d_ * 1.4, G.tip + d_ * 5.4], [.55, .55, .95, .03], 'steel', 4)   # ujung tiang haluan = mata tombak
for t_, y0_ in ((.25, 33), (.51, 36), (.79, 31)): G.shroud(t_, y0_, .024)
grp('Gs'); G.flag(.51, 48.6, 1.2); G.flag(.25, 44, 1.); G.flag(.79, 40.2, .9); G.patches = 0
for t_, top_, k_ in ((.25, 43.4, .92), (.51, 48, 1.)): G.square(t_, top_, 6 * k_, 9.5 * k_, 12 * k_, 1.4, holes=0); G.square(t_, top_ - 7.4 * k_, 9.5 * k_, 13 * k_, 16 * k_, 2.2, holes=1); G.patches = 1; G.square(t_, top_ - 18.6 * k_, 12.5 * k_, 17 * k_, 19.5 * k_, 2.9, holes=1); G.patches = 0
G.square(.79, 39.6, 7, 9, 11.5, 1.5, holes=0); G.patches = 1; G.side((0, 30.4, z + 1), (0, QG + 5.6, z + 1), (1.4, 36.5, z + 11.5), (2.8, QG + 7, z + 18.5), 2.2, spar=True, holes=1); G.patches = 0
jibs(G, .25, (39, 32, 25), .15, 3.2); G.side((0, 34, z - 1), (0, 19.5, y_ + 3), (0, 33.6, z - .8), (1.8, 20, z - 2), 1.8)
grp('Gc'); pcrew(-1.8, QG, G.z(.875), 0, 3); pcrew(3.9, G.D, G.z(.43), .6); pcrew(-3.9, G.D, G.z(.36), -.5, 2); pcrew(3.2, G.D, G.z(.6), .4)

# ================= d4 MAN O' WAR (Broadside Captain: meriam tombak, tiga bendera rampasan di punggung)
M = Pirate(**SPEC['M'], win=(16.6, 23.2), aura=False, inner=(), holes={}); z = M.z(.85); y_ = M.z(.65)
grp('M'); M.shell(); M.paintband(); M.deck(M.D, .05, .68); QM = M.top(.74) + 2.8; M.deck(QM, .68, 1); M.bulkhead(.68, M.D, QM)
for t in (.60, .665, .73, .795): M.port(t, M.D - 4.6, 1.02)
for t in (.632, .697, .762): M.port(t, M.D - 1.2, .92)
M.mast(.21, 56, 1.2); M.mast(.43, 63, 1.35); M.mast(.65, 57, 1.2); M.mast(.85, 41, .95, QM); M.nest(.43, 37.4, 2.2); M.nest(.21, 32.4, 1.9); M.bowsprit(22, 9, 1.6); M.bigwin(16.6, 23.2, .70, 7); sternlamp(M, 1.7); wheel(QM, M.z(.925), 1.2)
ring_, horn = M.bull(10.4, 4.1)
for g_ in (-1, 1):   # haluan berlapis pelat besi berpaku, tepi belakangnya tidak rata
    for i_, (b0, b1, T) in enumerate(((.80, .985, (.035, .12, .215, .30)), (.60, .785, (.035, .11, .19, .275, .35)), (.40, .585, (.05, .13, .22, .30)))):
        for a_, b_ in zip(T, T[1:]): M.plate(g_, a_ + .002, b_ - .002, b0, b1, 'iron', .28 + .1 * (i_ % 2), 'steel', 0, 2.4)
    M.patch(g_, .52, .36, 3, 3.2)
M.stakes((.385, .43, .475, .52, .565), .74, 6.6, .62)
lamp = [M.trophy(*a_) for a_ in ((-8.4, 13, -.42, 'ochre', 1.75), (3.4, 20, .10, 'blue', 2.), (8.4, 13, .42, 'canvas', 1.75))]
for t_, y0_ in ((.21, 40), (.43, 45), (.65, 41), (.85, 34)): M.shroud(t_, y0_, .02)
grp('Ms'); M.flag(.43, 59, 1.5); M.flag(.21, 52.6, 1.2); M.flag(.65, 53.6, 1.2); M.patches = 0
for t_, top_, k_ in ((.21, 52, 1.0), (.43, 58.6, 1.12), (.65, 53, 1.0)):
    M.square(t_, top_, 6.6 * k_, 10 * k_, 13 * k_, 1.6, holes=0); M.patches = 1; M.square(t_, top_ - 8 * k_, 10.4 * k_, 14 * k_, 17 * k_, 2.4, holes=1); M.patches = 0; M.square(t_, top_ - 20.4 * k_, (13.4 if t_ < .6 else 10) * k_, 18 * k_, 20.5 * k_, 3.2, holes=0 if t_ == .43 else 2, emblem=t_ == .43)
M.side((0, 35, z + 1), (0, QM + 6.6, z + 1), (1.2, 41, z + 9.5), (2.4, QM + 8.4, z + 13), 2., spar=True, holes=1, tear=.13)
jibs(M, .21, (47, 39, 31), .12, 3.8); M.side((0, 37, z - 1), (0, 25, y_ + 3.4), (0, 36.6, z - .8), (1.8, 26, z - 2), 1.8)
grp('Mc'); pcrew(-2.2, QM, M.z(.90), 0, 3); pcrew(4.8, M.D, M.z(.36), .6); pcrew(-4.8, M.D, M.z(.31), -.5, 2); pcrew(4.4, M.D, M.z(.55), .4); pcrew(4, QM, M.z(.76), .3, 2); pcrew(0, 37.8, M.z(.43) - 1.3)

SH = dict(A=A, C=C, G=G, M=M); pts = {'sea0': (0, 0, 0)}
for n_, q_ in SH.items(): pts.update({n_ + 'bow': q_.P(0, 1, 0), n_ + 'stern': (0, 0, q_.P(1, 1, 0)[2]), n_ + 'L': (-q_.W, 0, 0), n_ + 'R': (q_.W, 0, 0), n_ + 'win': q_.S(q_.W * .3, q_.top(1) - .5, .4), n_ + 'lamp': tuple(V(q_.S(0, q_.rows[-1][1])) + V((0, 2, 1)))})
pts.update(Asail=(3, 15, A.z(.42) - 1), Apatch=A.P(.36, .50, 1, .5), Ajib=(1.5, A.top(0) + 6, A.z(.06)), Aanchor=tuple(p_), Caxe=tuple(axe), Chide=C.P(.16, .80, 1, .6), Chook=tuple(V(C.P(.482, clamp(C.b(.482, C.top(.482) - 5.4)), 1, .8)) - UP * 1.4), Cgang=C.P(.86, .70, 1, 1),
           Gface=tuple(face), Gwing=G.P(.20, .78, 1, 1.5), Gtip=tuple(G.tip + d_ * 2.6), Mring=tuple(ring_), Mhorn=tuple(horn), Mplate=M.P(.23, .62, 1, .5), Mstake=tuple(V(M.P(.475, .80, 1)) + V((4, 1.6, -1.2))), Mtrophy=tuple(lamp[1]), Memb=(4, 30, M.z(.43) - 3))
studio(pts); sc.view_layers[0].freestyle_settings.linesets[0].linestyle.thickness = 1.7
v = ship_views(SH)
for n_, q_ in SH.items(): v[n_ + '_top'] = ([n_, n_ + 'c'], (0, 200, .01), (0, 0, 0), (1600, 700), q_.L * 1.6)   # hanya untuk diperiksa sendiri
run(v)
