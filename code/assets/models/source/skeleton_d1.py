import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skeleton_kit import *
# Skeleton d1: tulang polos + kain pelaut sobek, cutlass berkarat, musket tua.  python skeleton_d1.py [folder render]
T, U = 'LowerTorso', 'UpperTorso'
WOOD = 'leather'   # serat petak 'wood' melintang terhadap popor (proyeksi kit), jadi dipakai cokelat berbercak yang sewarna
# hem rok: (sudut derajat, tinggi tepi bawah). 0 = kanan badan, 90 = belakang, 270 = depan. Sengaja tak beraturan
HEM = [(0, 1.60), (13, 1.47), (25, 1.62), (38, 1.52), (50, 1.40), (64, 1.58), (76, 1.50), (88, 1.90), (97, 1.55), (110, 1.42), (124, 1.56), (138, 1.47), (150, 1.70), (163, 1.52), (176, 1.44), (190, 1.60),
       (203, 1.86), (214, 1.54), (228, 1.40), (242, 1.48), (254, 1.60), (264, 1.88), (270, 2.06), (277, 1.80), (287, 1.50), (299, 1.36), (312, 1.50), (324, 1.44), (337, 1.72), (349, 1.50)]
ROWS = [(2.64, .70, .42), (2.36, .745, .455), (2.05, .775, .48), (1.75, .825, .51), (1.35, .87, .545)]
def skirt_at(deg, y, off=0):   # titik permukaan rok; makin ke bawah makin berlipat
    k = next((i for i in range(len(ROWS) - 1) if y >= ROWS[i + 1][0]), len(ROWS) - 2); (y0, a0, b0), (y1, a1, b1) = ROWS[k], ROWS[k + 1]; f = (y0 - y) / (y1 - y0) * -1
    a, b = a0 + (a1 - a0) * f, b0 + (b1 - b0) * f; t = math.radians(deg); w = max(0, 2.45 - y) * (.030 * math.sin(6 * t + .6) + .018 * math.sin(11 * t))
    return (a + w + off) * sg(math.cos(t), .75), y, .02 + (b + w + off) * sg(math.sin(t), .75)
def frame(m, c, w, h, bar, d, mat, part):   # bingkai persegi berlubang menghadap depan (-z)
    x, y, z = c; vs = [(x + i * (w - q), y + j * (h - q), z + k) for k in (0, -d) for q in (0, bar) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; fs = []
    for i in range(4): j = (i + 1) % 4; fs += [(i, j, 4 + j, 4 + i), (8 + i, 8 + j, 12 + j, 12 + i), (i, j, 8 + j, 8 + i), (4 + i, 4 + j, 12 + j, 12 + i)]
    m.mesh(vs, fs, mat, part)
def grid(m, P, Q, mat, part):   # lembar bertebal dari dua kisi titik (luar, dalam) baris x kolom, tertutup
    R, C = len(P), len(P[0]); vs = [p for G in (P, Q) for r in G for p in r]; o = R * C; fs = []
    for r in range(R - 1):
        for c in range(C - 1): i = r * C + c; f = (i, i + 1, i + C + 1, i + C); fs += [f, tuple(o + v for v in f[::-1])]
    E = list(range(C)) + [r * C + C - 1 for r in range(1, R)] + [(R - 1) * C + c for c in range(C - 2, -1, -1)] + [r * C for r in range(R - 2, 0, -1)]
    for a, b in zip(E, E[1:] + E[:1]): fs.append((a, b, o + b, o + a))
    m.mesh(vs, fs, mat, part)

def clothes(m):
    n = len(HEM); L = []; K = 4; fs = []
    for off in (0, -.045):
        for k in range(K):
            for a, h in HEM: L.append(skirt_at(a, 2.64 + (h - 2.64) * k / (K - 1), off))
    o = K * n
    for i in range(n):
        j = (i + 1) % n
        for k in range(K - 1): f = (k * n + i, k * n + j, k * n + n + j, k * n + n + i); fs += [f, tuple(o + v for v in f[::-1])]
        fs += [(i, j, o + j, o + i), (o - n + i, o - n + j, 2 * o - n + j, 2 * o - n + i)]
    m.mesh(L, fs, 'cloth', T)
    A = (228, 242, 254); Y = ((2.16, 2.20, 2.13), (1.98, 1.99, 1.96), (1.78, 1.75, 1.81))   # tambalan jahitan di paha kiri-depan
    grid(m, [[skirt_at(a, y, .028) for a, y in zip(A, r)] for r in Y], [[skirt_at(a, y, -.02) for a, y in zip(A, r)] for r in Y], 'navy', T)
    m.shell([(2.77, 0, .02, .755, .475), (2.67, 0, .02, .775, .495), (2.56, 0, .02, .77, .49)], .09, 'leather', T, n=20, e=.75)
    frame(m, (0, 2.665, -.46), .17, .15, .05, .085, 'rust', T); m.box((-.13, 2.665, -.535), (.13, 2.665, -.535), .05, .045, 'rust', T)
    m.box((.24, 2.665, -.44), (.30, 2.665, -.435), .06, .25, 'leather', T)   # gelang sabuk
    m.plate([(.31, 2.60, -.50), (.42, 2.61, -.485), (.46, 2.33, -.505), (.40, 2.24, -.525), (.33, 2.31, -.525)], .04, 'leather', T)   # ujung sabuk menjuntai

# jalur selempang: pusat (x, y, z) & sudut lebar (0 = mendatar di bahu, 90 = tegak di pinggul), setengah lebar atas & bawah
SASH = [(-.62, 4.285, -.02, 0, .16, .15), (-.60, 4.245, -.29, 12, .16, .17), (-.49, 4.11, -.47, 33, .17, .15), (-.36, 3.98, -.525, 42, .16, .17), (-.23, 3.85, -.55, 44, .17, .10), (-.10, 3.72, -.565, 45, .165, .165), (.04, 3.58, -.57, 45, .13, .17), (.17, 3.45, -.565, 45, .165, .16),
        (.32, 3.30, -.55, 46, .17, .17), (.46, 3.15, -.51, 48, .16, .12), (.60, 3.02, -.41, 56, .16, .15), (.72, 2.94, -.25, 72, .15, .14), (.785, 2.92, .02, 90, .15, .13), (.72, 2.95, .31, 72, .15, .14), (.58, 3.05, .47, 56, .11, .16),
        (.42, 3.20, .565, 47, .16, .16), (.25, 3.36, .605, 45, .17, .17), (.08, 3.53, .62, 45, .165, .12), (-.10, 3.71, .62, 45, .17, .17), (-.28, 3.89, .605, 43, .12, .17), (-.45, 4.07, .54, 35, .17, .16), (-.58, 4.22, .33, 14, .16, .16)]
def sash(m):
    n = len(SASH); vs = []; fs = []
    for i, (x, y, z, a, up, dn) in enumerate(SASH):
        c = V((x, y, z)); d = (V(SASH[(i + 1) % n][:3]) - V(SASH[i - 1][:3])).normalized(); a = math.radians(a); w = V((math.cos(a), math.sin(a), 0)); w = (w - d * w.dot(d)).normalized(); o = d.cross(w).normalized()
        if o.dot(c - V((0, 3.4, .02))) < 0: o = -o
        vs += [c + w * up, c + o * .022, c - w * dn, c - w * dn - o * .045, c - o * .04, c + w * up - o * .045]
    for i in range(n):
        j = (i + 1) % n
        for k in range(6): q = (k + 1) % 6; fs.append((i * 6 + k, i * 6 + q, j * 6 + q, j * 6 + k))
    m.mesh(vs, fs, 'cloth', U)
    m.orb((.60, 2.95, -.49), .13, 'cloth', U, 7, 4, (1.05, .85, .75))   # simpul + dua ujung sobek
    grid(m, [[(.50, 2.92, -.53), (.63, 2.93, -.53)], [(.47, 2.72, -.60), (.62, 2.70, -.60)], [(.50, 2.42, -.62), (.60, 2.52, -.61)]], [[(.50, 2.92, -.49), (.63, 2.93, -.49)], [(.47, 2.72, -.56), (.62, 2.70, -.56)], [(.50, 2.42, -.585), (.60, 2.52, -.575)]], 'cloth', U)
    grid(m, [[(.62, 2.94, -.51), (.72, 2.92, -.46)], [(.67, 2.75, -.56), (.80, 2.72, -.50)], [(.71, 2.62, -.57), (.80, 2.54, -.50)]], [[(.60, 2.94, -.475), (.70, 2.92, -.425)], [(.65, 2.75, -.525), (.78, 2.72, -.465)], [(.69, 2.62, -.535), (.78, 2.54, -.465)]], 'cloth', U)

def cutlass(m):
    w = m.weapon('RustyCutlass', 'onehand')
    def row(z, nick=0, wd=None, t=.034): s = (-z - .3) / 2.6; c = .36 * s * s - .05 * s; k = .104 + .022 * math.sin(s * 3); k = k if wd is None else wd; return (z, c - k + nick, c + k * .92, t * (1 - .45 * s))
    R = [row(-.28), row(-.70), row(-1.06), row(-1.12, .065), row(-1.20, .01), row(-1.60), row(-1.86), row(-1.95, .055), row(-2.0, .035), row(-2.06), row(-2.40), row(-2.62, .035)]
    a = row(-2.9)[2]; R += [(-2.78, a - .13, a - .03, .014), (-2.90, a - .035, a - .012, .005)]; m.blade(R, 'rust', w)
    m.lathe((0, 0, .27), (0, 0, -.25), [(0, .058), (.10, .072), (.26, .066), (.42, .070), (.52, .060)], WOOD, w, 8)
    for z in (-.20, .21): m.rod((0, 0, z - .02), (0, 0, z + .02), .082, 'iron', w, 8)
    m.rings([[(x * q * .92, y * q * .84 - .02, z) for x, y in ((.05, .24), (.12, .15), (.15, 0), (.13, -.18), (.06, -.27), (-.06, -.27), (-.13, -.18), (-.15, 0), (-.12, .15), (-.05, .24))] for z, q in ((-.245, .86), (-.265, 1), (-.295, 1), (-.32, .55))], 'iron', w)   # pelat pelindung
    m.tube([(0, -.20, -.27), (0, -.29, -.15), (0, -.305, .06), (0, -.23, .23), (0, -.05, .325)], [(.05, .022), (.042, .020), (.036, .020), (.034, .020), (.034, .022)], 'iron', w, 6)   # busur pelindung jari
    m.lathe((0, 0, .26), (0, 0, .40), [(0, .055), (.03, .088), (.09, .088), (.14, .045)], 'iron', w, 8)

def musket(m):
    w = m.weapon('OldMusket', 'gun', .85); S = [(1.00, -.27, .070, .215), (.80, -.215, .072, .185), (.50, -.125, .066, .125), (.22, -.03, .050, .080), (0, 0, .046, .070), (-.22, .035, .072, .100), (-.40, .045, .078, .110), (-.70, .045, .074, .095), (-1.60, .055, .062, .075), (-2.62, .065, .048, .055)]
    P = ((.45, -1), (1, -.5), (1, .45), (.6, 1), (-.6, 1), (-1, .45), (-1, -.5), (-.45, -1))
    m.rings([[(a * x, y + b * h, z) for a, b in P] for z, y, x, h in S], WOOD, w)
    m.rings([[(a * x, y + b * h, z) for a, b in P] for z, y, x, h in ((1.045, -.28, .062, .205), (1.03, -.277, .080, .228), (.965, -.262, .080, .222))], 'iron', w)   # pelat popor
    B = .155; m.lathe((0, B, -.30), (0, B, -3.4), [(0, .060), (.03, .084), (.55, .080), (1.6, .066), (2.86, .058), (2.94, .064), (3.06, .090), (3.10, .090), (3.10, .062), (2.98, .040)], 'rust', w, 8)
    m.rod((0, B, -3.33), (0, B, -3.375), .064, 'socket', w, 6); m.box((0, B + .05, -3.16), (0, B + .05, -3.24), .03, .10, 'iron', w)   # lubang laras, pisir
    m.rod((0, -.005, -1.7), (0, .035, -3.02), .021, WOOD, w, 6)   # batang pelantak
    for z, y0 in ((-1.25, -.055), (-1.95, -.035), (-2.56, -.025)):   # gelang laras
        x = .088 - (abs(z) - 1.25) * .011; m.rings([[(a * x, (b + 1) / 2 * (B + .085 - y0) + y0, q) for a, b in ((.5, -1), (1, -.6), (1, .55), (.45, 1), (-.45, 1), (-1, .55), (-1, -.6), (-.5, -1))] for q in (z + .045, z - .045)], 'iron', w)
    m.plate([(.082, .10, -.20), (.082, .13, -.45), (.082, .10, -.68), (.082, .02, -.62), (.082, .0, -.40), (.082, .03, -.22)], .03, 'iron', w)   # pelat kunci
    m.tube([(.115, .085, -.31), (.115, .17, -.25), (.115, .25, -.27), (.115, .29, -.35)], [(.024, .040), (.022, .030), (.022, .030), (.026, .034)], 'rust', w, 4)   # pelatuk pemukul
    m.box((.115, .285, -.34), (.115, .262, -.42), .045, .045, 'socket', w); m.box((.115, .15, -.42), (.115, .14, -.56), .07, .045, 'iron', w)   # batu api, mangkuk mesiu
    m.box((.115, .16, -.53), (.115, .30, -.50), .055, .028, 'rust', w, (0, 0, 1))   # frizzen
    m.tube([(0, -.045, -.10), (0, -.15, -.16), (0, -.19, -.28), (0, -.15, -.41), (0, -.05, -.50)], (.026, .014), 'iron', w, 4)   # pelindung picu
    m.tube([(0, -.04, -.27), (0, -.10, -.26), (0, -.145, -.29)], [(.016, .016), (.013, .013), (.010, .010)], 'iron', w, 4)
    for vs, _, _ in m.g[(w, 'tex')]:   # geser ke arah telapak supaya jari terlihat melingkari popor, bukan tenggelam di kayu
        for v in vs: v.x -= .04

def body(m):   # kerangka kit dengan sisi pipa dikurangi supaya muat anggaran
    tube, lathe = m.tube, m.lathe
    m.tube = lambda p, r, mat, part, n=6, caps=(True, True): tube(p, r, mat, part, {6: 5 if part == U else 6, 5: 4}.get(n, n), caps)
    m.lathe = lambda p, q, prof, mat, part, n=10: lathe(p, q, prof, mat, part, 6 if part == U else n)
    m.skeleton(); del m.tube, m.lathe
    m.box((0, 4.47, -.17), (0, 4.47, -.31), .36, .20, 'bone', 'Head', ch=.3)   # tutup belakang mulut: tanpa ini kotak hitamnya terlihat dari belakang
def build(m): body(m); clothes(m); sash(m); cutlass(m); musket(m)
def fix_gun():   # kit: saat membidik lengan bawah naik ke pergelangan, jadi 'atas' tangan (dan musketnya) terbalik. Tangan kanan dikunci tegak, siku ke samping
    import inspect, skeleton_kit as K
    s = inspect.getsource(K.solve); g = "(S == 'Right' and w and w['hold'] == 'gun')"
    for a, b in (('up = -fore;', f'up = V((.12, 1, 0)) if {g} else -fore;'), ('f = V((x * .55, -.35, .9));', f'f = V((1, .1, .35)) if {g} else V((x * .55, -.35, .9));')):
        assert s.count(a) == 1, 'solve di kit berubah: periksa lagi apakah fix_gun masih perlu'; s = s.replace(a, b)
    exec(s, K.__dict__); K.HOLDS['gun'] = dict(rh=(.76, 3.42, -.60), d=(-.31, .02, -1))   # digeser keluar supaya popor tidak menembus rusuk
if bpy: fix_gun()
run('d1', 5.0, build)
