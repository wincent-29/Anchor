import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drowned_kit import *
# Abyssal Drowned (d3): pemburu palung bertudung, ramping, tanpa zirah (sketsa disetujui user). Senjata: AnchorScythe, BrassTrident.
# Kain digambar sebagai 'deco' (bukan bagian badan) supaya polar() selalu mengenai kulit, bukan kain.
U, H, T = 'UpperTorso', 'Head', 'LowerTorso'
JAG = (.04, .34, .10, .46, .0, .24, .40, .08, .30, .02, .44, .16)
mix = lambda a, b, t: a + (b - a) * t

def smooth(P, sub=3):   # titik kasar -> lengkung halus (Catmull-Rom)
    P = [V(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for j in range(sub): t = j / sub; o.append((b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) / 2)
    return o + [P[-1]]
def sheet(f, G, m, solid=.05): n = len(G[0]); f.mesh([p for r in G for p in r], [(j * n + i, j * n + i + 1, j * n + n + i + 1, j * n + n + i) for j in range(len(G) - 1) for i in range(n - 1)], m, 'deco', solid)
def drape(f, rows, a0, a1, n, m, fold=.04, waves=5, hem=None, solid=.05, ph=0):   # rows = (y, setengah lebar, tebal belakang, tebal depan, cz, sudut buka); lipatan membesar ke bawah; hem(sudut, i) = tinggi tepi bawah
    G = []
    for j, (y, a, bb, bf, cz, op) in enumerate(rows):
        r = []; u = j / (len(rows) - 1)
        for i in range(n + 1):
            q = math.radians(mix(a0 + op, a1 - op, i / n)); k = 1 + fold * u * math.sin(waves * 2 * math.pi * i / n + ph); yy = hem(math.degrees(q), i) if hem and j == len(rows) - 1 else y
            r.append(V((a * k * math.cos(q), yy, cz + (bb if math.sin(q) > 0 else bf) * k * math.sin(q))))
        G.append(r)
    sheet(f, G, m, solid); return G

def outfit(f, t):
    k = FAT[t]; J = body(f, t)
    def on(part): f.last = part
    # ---------- tudung: bibir bertebal menjorok di depan wajah, lancip ke belakang
    on(H); G = drape(f, [(6.00, .03, .04, .04, .50, -46), (5.90, .20, .24, .24, .30, -42), (5.70, .43, .50, .56, .10, -25), (5.42, .60, .68, .92, .0, -8), (5.05, .67, .74, 1.10, -.02, 0), (4.68, .67, .71, 1.04, -.01, 0), (4.38, .60, .62, .84, .02, 2), (4.16, .60, .60, .70, .04, 4)], 318, 582, 20, 'cloak', .035, 6)
    L = [r[0] for r in G[::-1]] + [r[-1] for r in G[1:]]; c = V((0, 0, .06)); f.tube([p + c for p in L], [.045, .06, .068, .07, .066, .06, .05, .04] + [.05, .06, .066, .07, .068, .06, .045], 'cloak', 'deco', 5)   # bibir tudung tergulung
    # ---------- umpan menyala di dahi
    L = smooth([(0, 5.24, -.44), (0, 5.62, -.72), (.02, 5.96, -1.00), (.05, 6.13, -1.30), (.07, 6.02, -1.56), (.08, 5.82, -1.64)], 2); f.tube(L, [mix(.088, .032, (i / (len(L) - 1)) ** .8) for i in range(len(L))], 'abyss', 'deco', 7); o = L[-1]
    f.lathe(o + V((0, .10, 0)), o - V((0, .34, 0)), [(0, .04), (.05, .095), (.13, .150), (.22, .172), (.31, .150), (.39, .09), (.44, .025)], 'glow', 'deco', 10); f.lathe(o + V((0, .13, 0)), o - V((0, .1, 0)), [(0, .045), (.05, .085), (.09, .115)], 'abyssd', 'deco', 8)
    for a in (30, 150, 270): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); f.tube([o + V((x * c, y, x * s)) for x, y in ((.07, .07), (.175, -.03), (.198, -.14), (.165, -.27), (.10, -.37))], [.03, .032, .028, .02, .008], 'abyssd', 'deco', 5)
    for x in (-1, 1):
        for a, y, r_ in ((40, 4.60, .028), (47, 4.67, .021)): h = f.polar(H, 270 + x * a, y); h and f.raw().lathe(h[0] - h[1] * .01, h[0] + h[1] * .025, [(0, r_), (.035, r_ * .7)], 'glow', 'deco', 6)
    # ---------- insang: celah menyala di bawah lipatan kulit
    on(U)
    for x in (-1, 1):
        for i in range(3):
            A = [h for h in (f.polar(U, 270 + x * a, 3.58 - i * .20 + dy) for a, dy in ((30, -.05), (37, -.02), (45, .03), (53, .10))) if h]
            f.tube([q + n * .010 for q, n in A], [.010, .030, .030, .010], 'glow', 'deco', 4); f.tube([q + n * .018 + V((0, .046, 0)) for q, n in A], [.012, .034, .034, .012], 'abyssd', 'deco', 4)
    # tali & kerang
    A = [h for h in (f.polar(U, 270 + d, 4.02 + .30 * (abs(d) / 68) ** 1.5) for d in range(-68, 69, 17)) if h]; f.tube([p + n * .045 for p, n in A], .042, 'rope', 'deco', 6)
    p, n = f.polar(U, 270, 3.90); p = p + n * .07; up = V((0, 1, 0)); up = (up - n * n.y).normalized(); s = up.cross(n); fan = [math.radians(-155 + 310 * i / 14) for i in range(15)]   # kerang kipas berusuk
    R = [[p + s * r * (1.0 if i % 2 == 0 else .84) * math.sin(a) - up * r * (1.0 if i % 2 == 0 else .84) * math.cos(a) + n * z * (1 if i % 2 == 0 else .15) for i, a in enumerate(fan)] for r, z in ((.165, .0), (.12, .045), (.02, .075))]
    b = p - n * .035; vs = [q for r in R for q in r]; m_ = len(fan); f.raw().mesh(vs + [b - up * .02], [(j * m_ + i, j * m_ + (i + 1) % m_, j * m_ + m_ + (i + 1) % m_, j * m_ + m_ + i) for j in (0, 1) for i in range(m_)] + [tuple(range(2 * m_, 3 * m_))] + [(i, (i + 1) % m_, 3 * m_) for i in range(m_)], 'corall')
    # ---------- selendang bahu: badan menutup dada belakang & bahu, lengan baju sobek ikut lengan atas supaya tidak ditembus
    on(U); base = lambda q: 3.34 - .38 * max(0, math.sin(math.radians(q))) ** 1.3
    hem_ = lambda q, i: base(q) + JAG[i % 12] * .66
    G = drape(f, [(4.40, .56, .52, .46, .06, -14), (4.29, .98, .64, .58, .06, -8), (4.14, 1.25, .70, .66, .06, -2), (3.92, 1.36, .74, .70, .06, 0), (3.70, 1.39, .75, .70, .04, 2), (3.2, 1.41, .72, .68, .0, 4)], 330, 570, 24, 'cloak', .045, 7, hem_)
    for e in (0, -1): f.tube([r[e] for r in G[:-1]] + [mix(G[-2][e], G[-1][e], .9)], [.05, .055, .05, .045, .04, .02], 'cloak', 'deco', 5)
    f.tube([V((.66 * math.cos(q), 4.30 + .05 * math.sin(3 * q), .05 + .62 * math.sin(q))) for q in (math.radians(322 + 256 * i / 12) for i in range(13))], [.03] + [.085 + .02 * (i % 2) for i in range(11)] + [.03], 'cloak', 'deco', 5)   # gulungan kerah
    for q in (38, 146): q = math.radians(q); f.ribbon([V((a * math.cos(q), y, .06 + b * math.sin(q))) for y, a, b in ((4.37, .70, .64), (4.28, 1.04, .74), (4.10, 1.32, .81), (3.80, 1.44, .84))], [V((math.cos(q), .5, math.sin(q))).normalized()] * 4, .34, 'cloak', .04)   # sobekan tudung menimpa selendang (ikut badan, aman saat kepala menoleh)
    for n, x in (('R', 1), ('L', -1)):
        on(n + 'arm'); X = x * SX[t]; N = 11; R = []   # menutup sisi luar & belakang lengan, terbuka di depan
        for y, r in ((4.13, .17), (4.02, .32), (3.76, .37), (3.2, .42)): R.append([V((X + x * r * (1 + .07 * math.sin(i * 2.2)) * math.cos(q), y if y > 3.4 else 3.08 + JAG[(i * 5 + (x > 0) * 3) % 12] * .9, r * (1 + .07 * math.sin(i * 2.2)) * math.sin(q))) for i in range(N + 1) for q in [math.radians(-62 + 235 * i / N)]])
        sheet(f, R, 'cloak', .045)
    # ---------- sirip punggung keluar dari celah selendang
    on(U); F_ = [(4.10, .46, .62), (3.86, .50, 1.02), (3.58, .50, 1.22), (3.28, .44, 1.16), (2.98, .38, .94), (2.72, .32, .64)]; B_ = [V((0, y, z)) for y, z, _ in F_]; E_ = [b + V((0, .52 - .09 * i, 1)).normalized() * l for i, (b, (_, _, l)) in enumerate(zip(B_, F_))]
    for i in range(5):
        a, b, c, d = B_[i], E_[i], E_[i + 1], B_[i + 1]; g = lambda u, w: mix(mix(a, b, w), mix(d, c, w), u); f.mesh([a, g(0, .97), g(.22, .82), g(.5, .73), g(.78, .82), g(1, .97), d], [tuple(range(7))], 'abyssd', 'deco', .035)
    for b, e in zip(B_, E_): l = (e - b).length; f.tube([b, mix(b, e, .5) + V((0, -.03, 0)), e + (e - b).normalized() * .07], [.052, .036, .008], 'corall', 'deco', 6)
    c = [(3.96, .75), (3.80, .79), (3.60, .79), (3.40, .775), (3.22, .755)]
    for x in (-1, 1): f.tube([V((x * (.085 + .02 * (i in (1, 2, 3))), y, z)) for i, (y, z) in enumerate(c)], [.02, .045, .05, .045, .02], 'cloak', 'deco', 5)   # tepi celah
    for x, y, l, m in ((-.82, 3.72, .95, 'kelp'), (.72, 3.74, 1.05, 'kelp'), (-.42, 3.62, 1.05, 'kelpl')):   # rumput laut tersangkut; ditarik ke badan supaya jatuh lurus saat membungkuk
        z = .06 + .74 * math.sqrt(1 - (x / 1.36) ** 2); f.ribbon([V((x + .035 * math.sin(i * 1.7), y - l * i / 6, z + .075 - .16 * i / 6 * l + .02 * (i == 0))) for i in range(7)], [V((x * .4, 0, 1)).normalized()] * 7, .13, m)
    # ---------- lengan & kaki: balutan kain miring bertumpuk
    for n in 'RL':
        x = 1 if n == 'R' else -1; s0, el, wr, _ = J[n]; a = (wr - el).normalized(); armfin(f, J, n, 'abyssd', 1.25)
        for i, q in enumerate((.38, .46, .54, .62, .70)): c = el + a * q; w = (a + V((.10 * (-1) ** i, 0, .13 * math.cos(i * 1.9)))).normalized(); r_ = .300 - .018 * i; f.lathe(c - w * .055, c + w * .055, [(0, r_ - .02), (.03, r_ + .006 * (i % 2)), (.08, r_ + .006 * (i % 2)), (.11, r_ - .025)], 'sail' if i != 2 else 'rope', n + 'arm', 9)
        b = (el - s0).normalized()
        for q in (.44, .56): h = f.ray(n + 'arm', s0 + b * q + V((-x * .5, 0, -2)), s0 + b * q); h and f.raw().lathe(h[0] - h[1] * .01, h[0] + h[1] * .028, [(0, .032), (.038, .022)], 'glow', 'deco', 6)
        cuff(f, J, n, 'woodd', -.06, .40, .27); _, kn, an = J[n + 'k']; v = (an - kn); u = v.normalized()
        for i, q in enumerate((.50, .585, .67, .755, .84)): c = kn + v * q; w = (u + V((.12 * (-1) ** i, 0, .10 * math.cos(i * 1.7)))).normalized(); r_ = .236 - .010 * i; f.lathe(c - w * .05, c + w * .05, [(0, r_ - .02), (.028, r_), (.074, r_), (.10, r_ - .025)], 'sail' if i % 2 == 0 else 'rope', n + 'leg', 8)
    # ---------- pinggang: tali bersimpul, kain panjang sobek berlipat, jaring ikan berpelampung di pinggul kiri
    on(T); hb = lambda q, i: .74 + JAG[(i * 5 + 2) % 12] * .95
    f.loft([(2.50, 0, 0, .55, .42), (2.28, 0, 0, .645, .44), (2.02, 0, 0, .62, .36)], 'woodd', T, 12); drape(f, [(2.53, .585, .46, .5, 0, 0), (2.1, .725, .57, .5, 0, 0), (.8, .79, .64, .5, 0, -2)], 8, 172, 18, 'cloak', .06, 5, hb)
    drape(f, [(2.53, .58, .5, .465, 0, 0), (2.2, .68, .5, .57, 0, 0), (1.7, .69, .5, .60, 0, 1), (1.2, .70, .5, .62, 0, 2)], 250, 291, 7, 'cloak', .05, 1.5, lambda q, i: 1.12 + JAG[(i * 5 + 1) % 12] * .8)
    for i, y in enumerate((2.53, 2.63, 2.73)): f.loft([(y - .055, 0, -.01, .590, .460), (y - .02, 0, -.01, .622, .492), (y + .02, 0, -.01, .622, .492), (y + .055, 0, -.01, .590, .460)], 'rope' if i != 1 else 'woodd', T)
    h = V((.30, 2.62, -.50)); f.lathe(h + V((-.10, .02, -.02)), h + V((.10, -.02, -.02)), [(0, .06), (.05, .105), (.15, .105), (.20, .06)], 'rope', T, 8)
    for x, l in ((-.04, .62), (.07, .46)): f.tube([h + V((x, -.06, -.04)), h + V((x * 1.6, -.24, -.10)), h + V((x * 1.8, -l * .7, -.12)), h + V((x * 1.8, -l, -.12))], [.038, .036, .036, .05], 'rope', T, 6)
    S_ = lambda a, v: V(((.66 + .17 * v) * math.cos(math.radians(a)), 2.56 - 1.26 * v - .16 * math.sin(math.radians((a - 130) * 1.6)) * v, (.54 + .17 * v) * math.sin(math.radians(a))))
    for i in range(-4, 9):
        for sg in (1, -1):
            Q = [(130 + (i + sg * v * 4) * 13, v) for v in (0, .33, .67, 1)]; Q = [S_(*q) for q in Q if 128 <= q[0] <= 236]
            if len(Q) > 1: f.tube(Q, .021, 'rope', T, 3)
    f.tube([S_(a, 1) for a in range(130, 236, 13)], .033, 'rope', T, 5); [f.lathe(S_(a, 1) + V((0, .10, 0)), S_(a, 1) - V((0, .10, 0)), [(0, .05), (.04, .095), (.16, .095), (.20, .05)], 'wood', T, 8) for a in (143, 169, 195, 221)]

def coil(f, p, a0, a1, r, W, step=.13):   # lilitan tali beralur dalam satu bentuk
    n = round((a1 - a0) / step); s = (a1 - a0) / n; f.lathe(p(a0), p(a1), [(0, r * .7)] + [q for i in range(n) for q in ((s * (i + .5), r), (s * (i + 1), r * .78))] + [(a1 - a0, r * .6)], 'rope', W, 7)

def melee(f):
    p, plate, ring, grip, anchor, crust, sect, spike, d, e, s, g, W = weapon_tools(f)
    # gagang kayu apung bengkok; lengan jangkar patah = sabit ramping, sisi dalam diasah
    f.tube(smooth([p(-1.75, .05), p(-.9, 0), p(0, 0), p(1.0, .05), p(2.0, -.03), p(3.12, .0)], 2), [.062, .072, .078, .08, .08, .08, .078, .076, .08, .08, .062], 'wood', W, 7); coil(f, p, -1.0, .32, .116, W)
    f.lathe(p(1.32, .02), p(1.40, .19), [(0, .055), (.13, .042), (.19, .02)], 'wood', W, 6)   # bekas ranting
    C = [V((q[0], q[1], 0)) for q in smooth([(2.98, -.34, 0), (3.04, .16, 0), (2.97, .72, 0), (2.70, 1.28, 0), (2.24, 1.72, 0), (1.66, 1.98, 0)], 2)]; n = len(C) - 1; A, B = [], []
    for i, c in enumerate(C):
        tn = (C[min(i + 1, n)] - C[max(i - 1, 0)]).normalized(); q = V((-tn.y, tn.x, 0)); u = i / n; w = .36 * (1 - u ** 2.4) * (.72 + .28 * min(1, u * 4)) + .012; h = .062 * (1 - .75 * u ** 2)
        at = lambda k, z: p(c.x + q.x * w * k, c.y + q.y * w * k, z)
        K_ = mix(.62, 1, min(1, max(0, i - 2) / 2)); A.append([at(0, h * .55), at(.20, h), at(.58, h * .8), at(.58, -h * .8), at(.20, -h), at(0, -h * .55)]); B.append([at(.50, h * .62), at(K_, .004), at(K_, -.004), at(.50, -h * .62)])
    f.rings(A, 'rust', W); f.rings(B[2:], 'iron', W)
    plate([(2.62, 1.36), (3.02, 1.66), (2.36, 1.60)], .075, 'rust')   # sisa telapak jangkar
    f.lathe(p(2.895, -.26), p(2.93, -.52), [(0, .072), (.12, .078), (.26, .015)], 'rust', W, 7)   # pangkal patah
    coil(f, p, 2.36, 2.70, .122, W); coil(f, p, 2.985, 3.09, .115, W, .1)
    for x in (1, -1): f.tube([p(2.60, -x * .13, .07), p(2.86, 0, .125), p(3.05, x * .12, .07)], .034, 'rope', W, 5); f.tube([p(2.60, -x * .13, -.07), p(2.86, 0, -.125), p(3.05, x * .12, -.07)], .034, 'rope', W, 5)
    for a, b, l in ((2.44, -.06, .62), (2.56, .06, .42)): f.ribbon([p(a, b) + V((.03 * math.sin(i * 1.8 + a), 0, 0)) + d * (-.25 * l * i / 5) + e * (l * i / 5) + s * .12 for i in range(6)], [s] * 6, .10, 'kelp')

def ranged(f):
    p, plate, ring, grip, anchor, crust, sect, spike, d, e, s, g, W = weapon_tools(f)
    f.rod(p(-2.1), p(2.0), .07, 'woodd', W, 8); f.lathe(p(-2.22), p(-2.0), [(0, .04), (.06, .09), (.17, .09), (.22, .075)], 'brass', W, 8); coil(f, p, -.28, .30, .106, W)
    f.lathe(p(1.62), p(2.06), [(0, .08), (.04, .115), (.12, .115), (.16, .092), (.30, .092), (.34, .11), (.40, .11), (.44, .07)], 'brass', W, 8); f.lathe(p(2.0), p(3.1), [(0, .075), (.4, .055), (1.1, .04)], 'patina', W, 7)
    f.tube(smooth([p(2.98, -.40), p(2.62, -.40), p(2.40, -.24), p(2.34, 0), p(2.40, .24), p(2.62, .40), p(2.98, .40)], 2), [.036, .042, .048, .052, .058, .062, .066, .062, .058, .052, .048, .042, .036], 'patina', W, 6); f.lathe(p(2.25), p(2.44), [(0, .07), (.05, .10), (.14, .10), (.19, .07)], 'brass', W, 8)
    for b, l in ((-.40, 3.28), (0, 3.52), (.40, 3.28)): plate([(l, b), (l - .40, b + .115), (l - .33, b + .03), (l - .42, b + .03), (l - .42, b - .03), (l - .33, b - .03), (l - .40, b - .115)], .06, 'patina')

HOLDS['melee'] = dict(rh=(.50, 2.98, -1.10), d=(.56, .80, -.20), e=(.76, -.54, -.36), poles=dict(L=(-1, -.2, .1)))
HOLDS['throw'] = dict(THROW, rh=(1.50, 5.36, .12), d=(-.02, .16, -1))
run('d3', 6.5, outfit, dict(AnchorScythe=(melee, 'melee', -0.78), BrassTrident=(ranged, 'throw', None)))
