import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skeleton_kit import *
# d2 Armored Skeleton (5,5 stud): helm bertepi lebar, pelat dada, satu pelindung bahu & lengan kiri, celana pelaut sobek; IronHalberd / SteelMusket.
import random
import skeleton_kit as K
# pose peraga d2: tongkat halberd lewat di samping kepala (mata tetap terlihat) dan lengan tidak menembus pelat dada
HOLDS['halberd'] = dict(rh=(.79, 2.47, -1.15), d=(-.76, .53, -.17))
HOLDS['gun'] = dict(rh=(.51, 3.31, -.81), d=(-.40, .02, -1), Right=((1.10, 4.05, -.13), (.97, .11, .28)), Left=((-1.08, 3.92, -.35), (-.65, -.22, .38)))
def solve(w, kit=K.solve):   # + tiga perbaikan atas kit: (1) lengan atas diputar lewat jalan terpendek (kit membaliknya 180 derajat saat terangkat ke depan, pelindung bahu jadi terbalik); (2) 'gun': tangan kanan tegak (kit membuat musket terbalik), tangan kiri menopang dari bawah; (3) 'gun' boleh menggeser pangkal lengan: {sisi: (pangkal, arah siku)}
    W, G, miss = kit(w); h = HOLDS[w['hold']] if w else {}; put = lambda p, R, at: W.__setitem__(p, Matrix.Translation(at) @ R.to_4x4() @ Matrix.Translation(-V(JOINTS[p][2]))); short = lambda y: V((0, 1, 0)).rotation_difference(y).to_matrix()
    if 'Left' in h:
        d = V(h['d']).normalized(); miss = 0
        for S, g, up in (('Right', V(h['rh']), V((.12, 1, 0))), ('Left', V(h['rh']) + d * w['off'], V((-.8, -.75, 0)))):
            sh, po = V(h[S][0]), V(h[S][1]); up = (up - d * up.dot(d)).normalized(); wr = g + up * .29; v = wr - sh; L = min(v.length, 1.579); u = v.normalized(); miss = max(miss, v.length - L); sh = wr - u * L
            f = (po - u * po.dot(u)).normalized(); c = (.774 ** 2 + L * L - .807 ** 2) / (2 * L); el = sh + u * c + f * math.sqrt(max(.774 ** 2 - c * c, 0)); put(S + 'UpperArm', short((sh - el).normalized()), sh); put(S + 'LowerArm', short((el - wr).normalized()), el); z = -d; put(S + 'Hand', Matrix((up.cross(z), up, z)).transposed(), wr)
        G = W['RightHand'] @ Matrix.Translation((SHX, GRIP, 0))
    else:
        for p in ('LeftUpperArm', 'RightUpperArm'): at = W[p] @ V(JOINTS[p][2]); put(p, short(W[p].to_3x3() @ V((0, 1, 0))), at)
    return W, G, miss
K.solve = solve
U, T, H, LA, LF = 'UpperTorso', 'LowerTorso', 'Head', 'LeftUpperArm', 'LeftLowerArm'

def ring(y, cx, cz, a, b, n, e=.8, f=None, off=0, dy=None):   # cincin; sudut 0 = +x, 270 = depan; f(derajat, y) = tonjolan / penyok
    R = []
    for i in range(n):
        d = 360 * i / n; t = math.radians(d); q = off + (f(d, y) if f else 0); R.append((cx + (a + q) * sg(math.cos(t), e), y + (dy[i] if dy else 0), cz + (b + q) * sg(math.sin(t), e)))
    return R
def skin(m, rows, th, mat, part, n=16, e=.8, f=None, dy=None, top=False):   # kulit bertebal dari atas ke bawah; top=True -> puncaknya tertutup (kubah), selain itu tabung terbuka
    L = len(rows) - 1; O = [ring(*r, n, e, f, 0, dy if k == L else None) for k, r in enumerate(rows)]; I = [ring(*(r if not (top and k == 0) else (r[0] - th, *r[1:])), n, e, f, -th if not (top and k == 0) else 0, dy if k == L else None) for k, r in enumerate(rows) if k in (0, L) or (top and k == 2)]
    R = O + I[::-1]; m.rings(R if top else R + [O[0]], mat, part, (top, top))
def gap(a, b): return abs((a - b + 180) % 360 - 180)
def dents(L): return lambda d, y: -sum(k * math.exp(-(gap(d, a) / w) ** 2 - ((y - c) / h) ** 2) for a, c, w, h, k in L)
def rivet(m, p, d, r, mat, part): p, d = V(p), V(d).normalized(); m.lathe(p - d * .03, p + d * .03, [(0, r * 1.15), (.06, r * .75)], mat, part, 5)

# ---------- pelat dada: satu permukaan, dipakai juga oleh pita, tali, dan paku
CR = [(2.70, .62, .43, .41), (2.90, .60, .43, .39), (3.28, .69, .49, .41), (3.62, .77, .52, .43), (3.86, .78, .46, .42), (4.00, .72, .43, .40), (4.10, .44, .33, .32)]; CN = 20
CD = dents([(303, 3.42, 17, .15, .07), (232, 3.74, 14, .11, .045), (75, 3.5, 20, .16, .06)])
def cur(i, y, off=0):
    k = next(k for k in range(len(CR) - 1) if y <= CR[k + 1][0] + 1e-6); (y0, *p), (y1, *q) = CR[k], CR[k + 1]; P = []
    for yy, (a, zf, zb) in ((y0, p), (y1, q)):
        d = 360 * (i % CN) / CN; t = math.radians(d); o = off + CD(d, yy); z = -(zf + o) if d > 180 else zb + o
        x = (a + o) * sg(math.cos(t), .82); w = abs(sg(math.sin(t), .82)) * z; w -= (.065 * max(0, 1 - gap(d, 270) / 32) if 2.8 < yy < 4.05 else 0); P.append(V((x, yy, w)))
    return P[0].lerp(P[1], (y - y0) / (y1 - y0))
def band(m, i0, i1, y0, y1, a, b, mat):   # pita mengikuti pelat dada
    R = [[cur(i, y0, a), cur(i, y0, b), cur(i, y1, b), cur(i, y1, a)] for i in range(i0, i1 + 1)]; full = i1 - i0 == CN; m.rings(R, mat, U, (not full, not full))
def stud(m, i, y, mat='iron', r=.034, off=0): p = cur(i, y, off); rivet(m, p, p - V((0, y, 0)), r, mat, U)

def body(m):
    m.skeleton(fat=1.05, ribs=False)
    # tulang selangka kit menembus pelat dan ruas punggung tersembunyi di dalamnya: buang, sisakan leher & ujung bahu
    h = m.g[(H, 'tex')]; h.pop(0); m.loft([(4.55, 0, -.05, .26, .30), (4.66, 0, -.05, .36, .43), (4.80, 0, -.02, .45, .52), (4.98, 0, .02, .52, .57), (5.24, 0, .045, .50, .55)], 'bone', H, 16, .82)   # ubun-ubun tersembunyi di dalam helm
    m.box((0, 4.47, -.17), (0, 4.47, -.31), .36, .20, 'bone', H, ch=.3)   # tutup belakang mulut
    g = m.g[(U, 'tex')]; lo = lambda q: min(v.y for v in q[0]); hi = lambda q: max(v.y for v in q[0]); wide = lambda q: max(abs(v.x) for v in q[0]) > .5
    g[:] = [q for q in g if not wide(q) and hi(q) > 4.1]; m.g[(T, 'tex')] = [q for q in m.g[(T, 'tex')] if wide(q)]
    for P in ([(.60, 3.93, -.02), (.84, 4.06, -.02), (1.0, 4.13, 0)], [(-.58, 3.93, -.02), (-.72, 4.02, -.02), (-.81, 4.06, 0)]): m.tube(P, [(.07, .06), (.065, .055), (.085, .065)], 'bone', U, 6)
    m.rings([[cur(i, r[0]) for i in range(CN)] for r in CR], 'steel', U)
    m.rings([[cur(i, y, .035) for i in range(CN)] for y in (2.745, 2.87)], 'iron', U)
    skin(m, [(4.19, 0, 0, .40, .32), (4.05, 0, 0, .47, .37)], .06, 'iron', U, 14, .85); m.loft([(4.06, 0, 0, .36, .28), (4.12, 0, 0, .36, .28)], 'socket', U, 8, .85)
    for i0, i1 in ((-2, 2), (8, 12)):
        for y in (3.06, 3.42): band(m, i0, i1, y, y + .10, -.03, .03, 'leather'); stud(m, i0, y + .05, off=.03); stud(m, i1, y + .05, off=.03)
    for i in (12, 18, 2, 8): stud(m, i, 3.88)
    # pelindung bahu kiri: kubah + dua lapis; sisi dalamnya terbuka ke arah dada
    skin(m, [(4.44, -1.13, 0, .09, .11), (4.40, -1.14, 0, .23, .26), (4.26, -1.18, 0, .36, .40), (4.09, -1.22, 0, .39, .45), (3.95, -1.25, 0, .39, .46)], .05, 'steel', LA, 12, .8, dents([(200, 4.2, 25, .12, .05)]), top=True)
    for y0, y1, a0, a1, b0, b1, mt in ((4.02, 3.75, .33, .40, .39, .46, 'steel'), (3.83, 3.56, .34, .40, .40, .46, 'iron')): m.shell([(y0, -1.24, 0, a0, b0), (y1, -1.26, 0, a1, b1)], .045, mt, LA, 62, 298, 8, .8)
    for a in (110, 180, 250): t = math.radians(a); d = V((sg(math.cos(t), .8) * .39, 0, sg(math.sin(t), .8) * .46)); rivet(m, V((-1.245, 4.02, 0)) + d, d, .034, 'iron', LA)
    # pelindung lengan kiri
    X = -SHX; skin(m, [(3.12, X, 0, .285, .25), (2.60, X, 0, .235, .20)], .045, 'steel', LF, 10, .9)
    skin(m, [(3.13, X, 0, .315, .28), (3.05, X, 0, .307, .272)], .06, 'iron', LF, 10, .9); m.rings([ring(2.67, X, 0, .268, .233, 10, .9), ring(2.585, X, 0, .26, .225, 10, .9)], 'iron', LF)
    # sabuk + gesper
    m.loft([(2.56, 0, 0, .715, .505), (2.76, 0, 0, .705, .495)], 'leather', T, 18, .8)
    for p, q in (((-.14, 2.55), (-.14, 2.77)), ((.14, 2.55), (.14, 2.77))): m.box((*p, -.525), (*q, -.525), .05, .05, 'iron', T, (0, 0, 1))
    for y in (2.565, 2.755): m.box((-.13, y, -.522), (.13, y, -.522), .035, .045, 'iron', T, (0, 0, 1))
    m.box((-.13, 2.66, -.53), (.10, 2.66, -.55), .03, .03, 'iron', T, (0, 0, 1))
    # kain: lipatan makin dalam ke bawah, tepi sobek tak beraturan
    rnd = random.Random(11); N = 32; hem = [rnd.uniform(-.09, .13) for _ in range(N)]
    for i, h in ((2, .30), (6, .18), (9, .52), (10, .20), (15, .34), (19, .20), (22, .62), (23, .24), (27, .30), (30, .16)): hem[i] = h
    fold = lambda d, y: min(1, max(0, (2.45 - y) / 1.0)) * (.055 * math.sin(math.radians(d * 7 + 20)) + .035 * math.sin(math.radians(d * 11 + 70)))
    skin(m, [(2.62, 0, 0, .69, .47), (2.28, 0, 0, .755, .51), (1.92, 0, 0, .80, .55), (1.48, 0, 0, .85, .61)], .03, 'cloth', T, N, .8, fold, hem)
    # helm: tepi lebar sedikit penyok, kubah, pita, jambul rendah
    wob = lambda d, y: .025 * math.sin(math.radians(d * 2 + 40)) + .018 * math.sin(math.radians(d * 5)); D = dents([(318, 5.45, 22, .12, .06), (120, 5.42, 26, .14, .05)]); c = .04
    m.rings([ring(5.20, 0, c, .50, .56, 18, .9), ring(5.145, 0, c, .88, .92, 18, .95, wob, 0, [.03 * math.sin(i * .70 + 1) for i in range(18)]), ring(5.185, 0, c, .90, .94, 18, .95, wob, 0, [.03 * math.sin(i * .70 + 1) for i in range(18)]), ring(5.27, 0, c, .59, .66, 18, .9)], 'iron', H)
    m.rings([ring(y, 0, c, a, b, 18, .9, D) for y, a, b in ((5.22, .60, .67), (5.40, .585, .65), (5.55, .50, .56), (5.66, .34, .39), (5.72, .13, .16))], 'steel', H)
    m.rings([ring(5.345, 0, c, .622, .692, 18, .9), ring(5.235, 0, c, .632, .702, 18, .9)], 'iron', H)
    m.tube([(0, 5.30, c - .70), (0, 5.60, c - .51), (0, 5.73, c - .22), (0, 5.755, c), (0, 5.73, c + .22), (0, 5.60, c + .51), (0, 5.30, c + .70)], [(.045, .05)] * 7, 'iron', H, 4)
    for a in (225, 315, 45, 135, 0, 180): t = math.radians(a); d = V((sg(math.cos(t), .9) * .627, 0, sg(math.sin(t), .9) * .697)); rivet(m, V((0, 5.29, c)) + d, d, .034, 'steel', H)

def halberd(m):
    W = m.weapon('IronHalberd', 'halberd', 1.45); Z = [1.45, .95, .45, 0, -.5, -1.0, -1.45, -1.9, -2.35, -2.8]
    m.rings([[(r * math.cos(t), r * math.sin(t), z) for t in [math.pi * (k + .5) / 4 for k in range(8)]] for z in Z for r in (.064,)], 'wood', W)
    m.lathe((0, 0, 1.30), (0, 0, 1.75), [(0, .082), (.20, .085), (.30, .05), (.38, .018)], 'iron', W, 8)
    m.box((0, 0, -2.70), (0, 0, -3.62), .17, .19, 'iron', W, ch=.22); m.box((0, 0, -2.64), (0, 0, -2.76), .20, .22, 'rust', W, ch=.25); m.box((0, 0, -3.56), (0, 0, -3.68), .20, .22, 'rust', W, ch=.25)
    m.rings([[(a, 0, z), (0, a * 1.15, z), (-a, 0, z), (0, -a * 1.15, z)] for z, a in ((-3.62, .062), (-3.78, .055), (-3.90, .085), (-4.45, .055), (-5.0, .006))], 'steel', W)   # mata tombak
    for x in (-1, 1):
        m.box((x * .068, 0, -1.95), (x * .068, 0, -2.72), .035, .062, 'iron', W, ch=.2)
        for z in (-2.08, -2.34, -2.60): rivet(m, (x * .09, 0, z), (x, 0, 0), .022, 'rust', W)
    def axe(us, th, mat):   # kisi (u ke arah mata, v sepanjang tongkat); mata melengkung, leher menyempit
        S = 6; G = []
        for u, t in zip(us, th):
            q = []
            for j in range(S + 1):
                v = 2 * j / S - 1; hz = .27 + .02 * u + .29 * u * u; y1 = -.93 + .17 * v * v; q.append((t, -.07 + (y1 + .07) * u, -3.16 - .06 * u + v * hz - .05 * u * v * v))
            G.append(q + [(-x, y, z) for x, y, z in q[::-1]])
        m.rings(G, mat, W)
    axe((0, .42, .82), (.048, .036, .028), 'iron'); axe((.74, .80, 1), (.031, .036, .003), 'steel')
    m.rings([[(a, y, z - b), (a, y, z + b), (-a, y, z + b), (-a, y, z - b)] for y, z, a, b in ((.06, -3.16, .045, .20), (.26, -3.16, .040, .12), (.44, -3.11, .032, .080), (.60, -3.01, .022, .05), (.74, -2.87, .006, .010))], 'iron', W)   # kait belakang

def musket(m):
    W = m.weapon('SteelMusket', 'gun', .85); oc = lambda z, lo, hi, w, k=.3: [(x * w, lo + (hi - lo) * y, z) for x, y in ((-1 + 2 * k, 0), (1 - 2 * k, 0), (1, k), (1, 1 - k * .7), (1 - k, 1), (-1 + k, 1), (-1, 1 - k * .7), (-1, k))]
    m.rings([oc(*r) for r in ((.98, -.45, -.06, .068), (.70, -.38, -.015, .072), (.42, -.255, .025, .066), (.20, -.135, .035, .056), (.02, -.082, .045, .052), (-.14, -.085, .09, .062), (-.26, -.085, .135, .075), (-.66, -.080, .135, .073), (-.95, -.062, .13, .064), (-1.6, -.035, .125, .060), (-2.2, -.022, .125, .057), (-2.9, -.008, .12, .054))], 'wood', W)
    m.rings([oc(*r) for r in ((1.02, -.465, -.045, .066), (.955, -.46, -.045, .078))], 'steel', W)
    m.lathe((0, .155, -.20), (0, .155, -3.5), [(0, .070), (.45, .072), (1.1, .060), (1.9, .055), (2.7, .051), (3.18, .049), (3.19, .062), (3.27, .062), (3.30, .050), (3.302, .028), (3.24, .024)], 'steel', W, 8)
    for z, lo, w in ((-1.30, -.082, .072), (-2.02, -.075, .069), (-2.80, -.066, .066)): m.rings([oc(z, lo, .226, w), oc(z - .09, lo, .222, w)], 'steel', W)
    m.tube([(0, -.050, -1.1), (0, -.042, -2.0), (0, -.034, -2.8), (0, -.026, -3.36)], [.018, .018, .018, .024], 'iron', W, 6)
    m.box((0, .20, -3.30), (0, .20, -3.38), .022, .06, 'iron', W)
    # kunci batu api di sisi kanan
    m.plate([(.078, .085, -.12), (.078, .10, -.40), (.078, .095, -.62), (.078, .02, -.68), (.078, -.04, -.40), (.078, .00, -.10)], .035, 'iron', W)
    m.tube([(.115, .03, -.24), (.115, .13, -.19), (.115, .22, -.22), (.115, .28, -.30)], [(.026, .035), (.024, .032), (.022, .028), (.022, .024)], 'steel', W, 6); rivet(m, (.105, .04, -.25), (1, 0, 0), .042, 'steel', W)
    m.box((.112, .255, -.255), (.112, .245, -.36), .06, .07, 'steel', W); m.box((.112, .245, -.34), (.112, .235, -.41), .035, .028, 'socket', W)
    m.box((.112, .10, -.40), (.112, .105, -.56), .07, .045, 'steel', W); m.box((.112, .125, -.50), (.112, .29, -.455), .062, .026, 'steel', W, (0, 0, 1))
    # pelindung picu
    m.tube([(0, -.075, .10), (0, -.115, .03), (0, -.19, -.08), (0, -.21, -.20), (0, -.17, -.33), (0, -.095, -.40), (0, -.076, -.52)], (.026, .013), 'steel', W, 6)
    m.tube([(0, -.07, -.17), (0, -.125, -.175), (0, -.165, -.145)], (.013, .016), 'iron', W, 5)


def check(m):   # bagian yang saling menembus, saat diam & di kedua pose
    from mathutils.bvhtree import BVHTree
    for k, L in m.g.items():   # tiap bentuk wajib tertutup & tanpa muka gepeng
        for vs, fs, mt in L:
            b = bmesh.new(); vv = [b.verts.new(v) for v in vs]; [b.faces.new([vv[i] for i in f]) for f in fs]; bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); o = sum(len(e.link_faces) != 2 for e in b.edges); z = sum(f.calc_area() < 1e-6 for f in b.faces); b.free()
            if o or z: print('SENJATA bocor', k, mt, 'tepi terbuka', o, 'muka gepeng', z)
    for w in (None, *m.weapons):
        P, G, _ = solve(m.weapons.get(w)); B = [(k[0], mt, BVHTree.FromPolygons([(G if k[0][:2] == 'W:' else P[k[0]]) @ v for v in vs], fs)) for k, L in m.g.items() for vs, fs, mt in L if k[0][:2] != 'W:' or k[0][2:] == w]; hit = {}
        for i, (a, ma, ta) in enumerate(B):
            for b, mb, tb in B[i + 1:]:
                if a != b and (n := len(ta.overlap(tb))): hit[f'{a}.{ma}/{b}.{mb}'] = hit.get(f'{a}.{ma}/{b}.{mb}', 0) + n
        print('SENJATA tembus', w, {k: v for k, v in hit.items() if 'bone/' not in k or 'bone' not in k.split('/')[1]})

def build(m): body(m); halberd(m); musket(m); check(m)
run('d2', 5.5, build)
