# Kit properti Abandoned Harbor: bahan bersama + komponen kapal curian (meriam, gulungan layar, roda kemudi, jangkar, tiang, peti) + jejak Drowned.
# Dipakai harbor_flagship.py (kapal andalan berinterior) & harbor_docks.py (dermaga, bangunan, bangkai). Satuan = stud, y atas.
# Aturan warna: kayu hijau kelabu (Hull) = milik Drowned; cokelat (Timber) & merah (RedWood) = bagian kapal curian; Dock = pelabuhan lama.
import skeleton_ship_shape as _shape
_shape.NB = 22   # papan lambung lebih rapat: kapal andalan 1,5x lebih besar daripada kapal musuh
from drowned_ship_kit import *
for n, t in (('Dock', 'DockWood'), ('Timber', 'ShipWood'), ('RedWood', 'PiShipWood'), ('Stone', 'FortMossStone'), ('Paving', 'FortMossPaving'), ('Plaster', 'Plaster'), ('Roof', 'RoofTile')): MATS[n] = mat(t, 0); MATS[n].name = n
PLANKS = ('Hull', 'Dock', 'Timber', 'RedWood'); FLATS = dict(Stone=16., Paving=16., Plaster=14., Roof=11.)
class HK(SK):
    def uv(s, g, u, v, band):
        n, l = (8, 16.) if g in PLANKS else (8, 8.); return (u / l, 1 - (band + min(max(v, .02), .98)) / n)
    def box(s, c, a, w, L, W, T, band, g='Wood', ch=None, plank=False, taper=1.):   # bevel hanya untuk balok besar
        if min(W, T) >= 1.25: return SK.box(s, c, a, w, L, W, T, band, g, ch, plank, taper)
        c, a, w = V(c), V(a).normalized(), V(w); bar(s, c - a * L / 2, c + a * L / 2, W, T, band, g, up=a.cross(w), end=taper)
# ---------- versi ringan bentuk dasar kit kapal (pulau ini berisi ratusan benda kecil). Hanya berlaku di proses yang memuat harbor_kit.
import skeleton_ship_kit as _sk, drowned_ship_kit as _dk
_sweep, _cyl, _rope = sweep, cyl, rope
def thin(path, scale, e=.05):   # buang titik jalur yang nyaris segaris
    keep = [0]
    for i in range(1, len(path) - 1):
        a = path[keep[-1]]; b = path[i + 1]; d = b - a; f = lambda q: (q - a - d * ((q - a).dot(d) / max(d.dot(d), 1e-9))).length
        if any(f(path[j]) > e for j in range(keep[-1] + 1, i + 1)) or (scale and abs(scale[i] - (scale[keep[-1]] + scale[i + 1]) / 2) > .08): keep.append(i)
    return keep + [len(path) - 1]
def sweep(k, path, W, H, band, g='Hull', ch=.09, side=None, scale=None, smooth=False):   # batang kecil: 4 sisi, bukan 8
    path = [V(p) for p in path]; q = thin(path, scale); path = [path[i] for i in q]; scale = [scale[i] for i in q] if scale else None
    if smooth or min(W, H) >= 1.25: return _sweep(k, path, W, H, band, g, ch, side, scale, smooth)
    rings = []; L = 0; x, y = W / 2, H / 2; ring = (path[0] - path[-1]).length < .02   # ring = jalur tertutup (roda kemudi)
    for i, p in enumerate(path):
        t = (path[1] - path[-2] if ring and i in (0, len(path) - 1) else path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized(); w = V(side) if side else t.cross(UP).normalized(); w = (w - t * w.dot(t)).normalized(); u = w.cross(t).normalized(); L += (p - path[i - 1]).length if i else 0; e = scale[i] if scale else 1
        rings.append((p, [p + (w * a * x + u * b * y) * e for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], L))
    for (c, A, u0), (_, B, u1) in zip(rings, rings[1:]):
        for i in range(4): j = (i + 1) % 4; k.face(g, [A[i], A[j], B[j], B[i]], [k.uv(g, u0, .06, band), k.uv(g, u0, .94, band), k.uv(g, u1, .94, band), k.uv(g, u1, .06, band)], (A[i] + A[j]) / 2 - c)
    if not ring:
        for (c, A, _), d in ((rings[0], path[0] - path[1]), (rings[-1], path[-1] - path[-2])): k.face(g, A, [k.uv(g, a, b, band) for a, b in ((0, .2), (.6, .2), (.6, .8), (0, .8))], d)
def cyl(k, p, q, prof, band, g='Hull', n=10, smooth=True, vert=True):
    r = max(a for a, _ in prof); _cyl(k, p, q, prof, band, g, min(n, 5 if r < .3 else 6 if r < .75 else 8 if r < 1.6 else n), smooth, vert)
def rope(k, pts, r=.08, n=3): pts = [V(p) for p in pts]; _rope(k, [pts[i] for i in thin(pts, None, max(.04, r * .5))], r, 3)
for _m in (_sk, _dk): _m.sweep, _m.cyl, _m.rope = sweep, cyl, rope
def _barnacle(s, k, p, n, r):   # kerucut 5 sisi berlubang gelap: 15 segitiga
    n = V(n).normalized(); a = n.orthogonal().normalized(); b = n.cross(a); h = r * k.r.uniform(.85, 1.2); o = V(p) - n * .22; t = V(p) + n * h; w = k.r.uniform(0, 6); d = [a * math.cos(w + i * 1.2566) + b * math.sin(w + i * 1.2566) for i in range(5)]
    for i in range(5):
        x, y = d[i], d[(i + 1) % 5]; k.face('Trim', [o + x * r, o + y * r, t + y * r * .46, t + x * r * .46], [k.uv('Trim', *q, BARN) for q in ((i * .5, .1), (i * .5 + .5, .1), (i * .5 + .4, .9), (i * .5 + .1, .9))], x + y)
        k.face('Trim', [t + x * r * .46, t + y * r * .46, t - n * h * .45], [k.uv('Trim', *q, VOID) for q in ((0, .2), (.4, .2), (.2, .7))], n)
def _branch(s, k, p, d, l, w, m, dep=2):   # karang bercabang ringan
    p, d = V(p), V(d).normalized(); cyl(k, p, p + d * l, [(w, 0), (w * .66, .92), (0, 1)], m, 'Sea', 5)
    if dep:
        ax = d.cross(V((k.r.uniform(-1, 1), .15, k.r.uniform(-1, 1)))).normalized()
        for g in (-1, 1): s.branch(k, p + d * l * (.86 if g > 0 else .58), d + ax * g * k.r.uniform(.45, .75) + UP * .18, l * k.r.uniform(.58, .76), w * .66, m, dep - 1)
Drown.barnacle, Drown.branch = _barnacle, _branch
G_ = Drown.__new__(Drown); G_.slots = dict(Lantern=[])   # peminjam bentuk rumput laut, teritip, karang, lentera
pt = lambda c: c(0, 0, 0) if callable(c) else V(c)   # titik atau frame
strand = lambda k, p, l, w=1.: G_.strand(k, p, l, w)
coral = lambda k, p, d, l, w=.5, m=None, dep=2: G_.branch(k, p, d, l, w, CORAL if m is None else m, dep)
lamp = lambda k, o, c=1.: G_.lamp(k, o, c)
def frame(o, yaw=0):   # W(x, y, z) lokal -> dunia; yaw derajat, arah sama dengan Studio
    o = V(o); R = Matrix.Rotation(math.radians(yaw), 3, 'Y'); f = lambda x, y=0, z=0: R @ V((x, y, z)) + o; f.R = R; f.X = R @ X; f.Z = R @ V((0, 0, 1)); f.yaw = yaw; return f
def solid(k, W, c, s, g, ch=.12, top=None):   # balok bertekstur rata (batu, plester) dengan bevel
    n = {q: len(k.f[q]) for q in (g, top or g)}; h = [q / 2 for q in s]; block(k, g, c[0] - h[0], c[0] + h[0], c[1] - h[1], c[1] + h[1], c[2] - h[2], c[2] + h[2], 0, ch, FLATS[g])
    k.f[g][n[g]:] = [([W(*p) for p in q], u, sm) for q, u, sm in k.f[g][n[g]:]]
def barn(k, c, n, R, r, up=UP):   # gerombol teritip di bidang ber-normal `up`
    c, up = pt(c), V(up).normalized(); a = up.orthogonal().normalized(); b = up.cross(a); put = []
    for _ in range(n * 12):
        if len(put) >= n: break
        t, d = k.r.uniform(0, 6.283), k.r.random() ** .6; x, y, q = math.cos(t) * d * R, math.sin(t) * d * R, r * (1.15 - .65 * d) * k.r.uniform(.8, 1.15)
        if all((x - u) ** 2 + (y - v) ** 2 > ((q + w) * .86) ** 2 for u, v, w in put): put.append((x, y, q)); G_.barnacle(k, c + a * x + b * y, (up + a * x / R * .25 + b * y / R * .25).normalized(), q)
def slimepad(k, c, R, h=.16, n=12, side=None):   # bercak lumut di lantai: lonjong, bercabang tidak rata, menipis di tepi (bukan cakram)
    c = pt(c); ph, tn = k.r.uniform(0, 6), k.r.uniform(0, 3.14); ex = side or k.r.uniform(.42, .62); P = []
    for i in range(n):
        a = 6.2832 * i / n; rr = R * (.80 + .20 * math.sin(a * 3 + ph) + .11 * math.sin(a * 5 + ph * 1.7)); x, z = math.cos(a) * rr * 1.25, math.sin(a) * rr * ex; P.append(c + V((x * math.cos(tn) - z * math.sin(tn), 0, x * math.sin(tn) + z * math.cos(tn))))
    u = lambda p: k.uv('Sea', p.x * .8, .5 + (p.z - c.z) / R * .28, MOSS)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; A, B = c + (a - c) * .72 + UP * h, c + (b - c) * .72 + UP * h; k.face('Sea', [c + UP * h, A, B], [u(c), u(A), u(B)], UP); k.face('Sea', [A, a, b, B], [u(A), u(a), u(b), u(B)], UP + ((a + b) / 2 - c) * .05)
def kelp(k, p, l, w=1.):   # helai rumput laut ringan (dua muka tipis), untuk tempat yang banyak
    p = pt(p); n = 3; ph, a = k.r.uniform(0, 6), k.r.uniform(-.7, .7) + k.r.choice((0, 1.57)); d = V((math.cos(a), 0, math.sin(a))); m = V((-d.z, 0, d.x)); band = k.r.choice((KELP, KELPL)); w *= .55
    C = [(p - UP * l * i / n + m * math.sin(ph + i * 1.4) * .34 * min(1, i), w * (1 - .75 * (i / n) ** 2 + .12 * math.sin(i * 2.4 + ph))) for i in range(n + 1)]
    for i, ((c, e), (q, f)) in enumerate(zip(C, C[1:])):   # dua muka saling membelakangi, nyaris berimpit: tanpa sisi tipis
        for g in (-1, 1): k.face('Sea', [v + m * g * .012 for v in (c - d * e, c + d * e, q + d * f, q - d * f)], [k.uv('Sea', i * l / n, .06, band), k.uv('Sea', i * l / n, .94, band), k.uv('Sea', (i + 1) * l / n, .94, band), k.uv('Sea', (i + 1) * l / n, .06, band)], m * g, True)
def ribbon(k, pts, w, h, band, g, side):   # balok 4 sisi menerus tanpa sambungan bertumpuk (gading); w searah `side`
    pts = [V(p) for p in pts]; side = V(side); R = []; L = 0
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); s = (side - d * side.dot(d)).normalized(); u = s.cross(d); L += (p - pts[i - 1]).length if i else 0; R.append((p, [p + s * a * w / 2 + u * b * h / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], L))
    for (c, A, u), (q, B, v) in zip(R, R[1:]):
        for i in range(4): j = (i + 1) % 4; k.face(g, [A[i], A[j], B[j], B[i]], [k.uv(g, u, .1, band), k.uv(g, u, .9, band), k.uv(g, v, .9, band), k.uv(g, v, .1, band)], (A[i] + A[j]) / 2 - c)
    for (c, A, _), d in ((R[0], pts[0] - pts[1]), (R[-1], pts[-1] - pts[-2])): k.face(g, A, [k.uv(g, x, y, band) for x, y in ((0, .2), (.6, .2), (.6, .8), (0, .8))], d)
# ---------- komponen kapal curian
def cannon(k, W, c=1., carriage=True, g='Timber'):   # moncong ke -z
    q = lambda *f: [(a * c, b) for a, b in f]; y = 1.55 * c if carriage else .62 * c
    cyl(k, W(0, y, 2.1 * c), W(0, y + .1 * c, -2.9 * c), q((0, 0), (.30, .03), (.62, .08), (.62, .3), (.46, .84), (.62, .89), (.56, 1), (.33, 1), (0, .86)), IRON, 'Trim', 10, vert=False)
    if carriage:
        for d in (-1, 1): beam(k, W(d * .62 * c, .95 * c, 1.9 * c), W(d * .62 * c, .95 * c, -1.2 * c), .34 * c, 1.0 * c, 5, g)
        for z in (-.8, 1.4): cyl(k, W(-1.05 * c, .45 * c, z * c), W(1.05 * c, .45 * c, z * c), q((0, 0), (.45, 0), (.45, .2), (.16, .2), (.16, .8), (.45, .8), (.45, 1), (0, 1)), 6, g, 8, False)
def sailroll(k, W, L, r, green=False):   # layar tergulung berikat tali, sepanjang x
    n = 2; b = 7 if green else 3; prof = [(0, 0), (r * .72, 0)] + [(r * (1 + .10 * math.sin(i * 2.1 + L)), (i + .5) / n) for i in range(n)] + [(r * .72, 1), (0, 1)]
    cyl(k, W(-L / 2, r, 0), W(L / 2, r, 0), prof, SAIL if green else BARN, 'Trim', 8)
    for q in (-.28, .28): cyl(k, W(L * q - .2, r, 0), W(L * q + .2, r, 0), [(r * .95, 0), (r * 1.24, .5), (r * .95, 1)], ROPE, 'Trim', 8)
def wheel(k, o, n, R, g='Timber'):   # roda kemudi; o pusat, n arah poros
    o, n = V(o), V(n).normalized(); a = n.cross(UP).normalized() if abs(n.y) < .9 else X.copy(); b = n.cross(a); at = lambda t, r: o + (a * math.cos(t) + b * math.sin(t)) * r
    sweep(k, [at(6.2832 * i / 14, R) for i in range(15)], R * .24, R * .24, 3, g, side=n, ch=.05); cyl(k, o - n * R * .2, o + n * R * .2, [(0, 0), (R * .26, 0), (R * .26, 1), (0, 1)], 6, g, 8)
    for i in range(8): t = i * math.pi / 4 + .39; bar(k, at(t, R * .2), at(t, R * 1.45), R * .13, R * .13, 5, g, up=n)
def anchor(k, W, c):   # berdiri di bidang xy, puncak di atas
    q = lambda x, y: W(x * c, y * c, 0); z = W(0, 0, 1) - W(0, 0, 0)
    sweep(k, [q(0, 5.4), q(0, .62)], .34 * c, .5 * c, BONED, 'Trim', side=z); sweep(k, [q(-1.7, 4.5), q(1.7, 4.5)], .6 * c, .6 * c, 6, 'Timber', side=z)
    sweep(k, [q(2.3 * math.sin(g), 2.5 - 2.1 * math.cos(g)) for g in [-1.3 + 2.6 * i / 8 for i in range(9)]], .6 * c, .55 * c, BONED, 'Trim', side=z)
    for d in (-1, 1): sweep(k, [q(d * 1.75, 1.7), q(d * 2.2, 2.4), q(d * 2.5, 3.3)], 1.2 * c, .36 * c, BONED, 'Trim', side=z, scale=[.8, 1, .15], ch=.06)
    sweep(k, [q(.5 * math.cos(g), 5.85 + .5 * math.sin(g)) for g in [i * math.pi / 5 for i in range(11)]], .11 * c, .17 * c, IRON, 'Trim', side=z, ch=.03)
def crate(k, W, s, g='Timber', band=1):
    k.box(W(0, s / 2, 0), W.X, W.Z, s - .22, s - .22, s - .2, band, g, ch=.02)
    for y in (.16, s - .16):
        for d in (-1, 1) if y > 1 else (): bar(k, W(-s / 2, y, d * (s / 2 - .12)), W(s / 2, y, d * (s / 2 - .12)), .34, .34, 5, g); bar(k, W(d * (s / 2 - .12), y, -s / 2 + .29), W(d * (s / 2 - .12), y, s / 2 - .29), .34, .34, 5, g)
    for a in (-1, 1):
        for b in (-1, 1): bar(k, W(a * (s / 2 - .14), .04, b * (s / 2 - .14)), W(a * (s / 2 - .14), s - .33, b * (s / 2 - .14)), .3, .3, 6, g, up=X)
def barrel(k, W, r=1.35, h=3.5, g='Timber', lying=False):
    p, q = (W(0, r, -h / 2), W(0, r, h / 2)) if lying else (W(0, 0, 0), W(0, h, 0)); cyl(k, p, q, [(0, .03), (r * .72, .03), (r * .8, 0), (r * .95, .25), (r, .5), (r * .95, .75), (r * .8, 1), (r * .72, .97), (0, .97)], 1, g, 10)
    for y in (.16, .84): cyl(k, V(p).lerp(V(q), y - .035), V(p).lerp(V(q), y + .035), [(r * .8, 0), (r * .985, .05), (r * .985, .95), (r * .8, 1)], IRON, 'Trim', 10, vert=False)
def chest(k, W, c=1.):   # peti jarahan: kayu gelap berikat besi
    k.box(W(0, .85 * c, 0), W.X, W.Z, 3.4 * c, 2.2 * c, 1.7 * c, 5, 'Timber', ch=.06)
    for i in range(4): a, b = math.pi * i / 4, math.pi * (i + 1) / 4; P = [W(x * 1.7 * c, 1.72 * c + math.sin(t) * .8 * c, math.cos(t) * 1.08 * c) for x, t in ((-1, a), (1, a), (1, b), (-1, b))]; k.face('Timber', P, [k.uv('Timber', *u, 0) for u in ((0, .1), (3.4, .1), (3.4, .9), (0, .9))], sum(P, V()) / 4 - W(0, 1.6 * c, 0), True)
    for x in (-1, 1): P = [W(x * 1.7 * c, 1.72 * c + math.sin(math.pi * i / 4) * .8 * c, math.cos(math.pi * i / 4) * 1.08 * c) for i in range(5)]; k.face('Timber', P, [k.uv('Timber', i, .5, 0) for i in range(5)], W.X * x)
    for x in (-1.1, 1.1): sweep(k, [W(x * c, .1 * c, 1.2 * c), W(x * c, 1.7 * c, 1.2 * c)] + [W(x * c, 1.74 * c + math.sin(math.pi * i / 6) * .9 * c, math.cos(math.pi * i / 6) * 1.2 * c) for i in range(1, 6)] + [W(x * c, 1.7 * c, -1.2 * c), W(x * c, .1 * c, -1.2 * c)], .34 * c, .16 * c, IRON, 'Trim', side=W.X, ch=.03)
    k.box(W(0, 1.65 * c, 1.22 * c), W.X, UP, .6 * c, .7 * c, .22 * c, SAIL2 if 0 else BONED, 'Trim', ch=.04)
def spars(k, W, L, n, r, g='Timber'):   # tumpukan tiang kapal sepanjang x, bersandar pasak
    rows = []; y = r + .1
    while n > 0: rows.append((n, y)); y += r * 1.76; n -= 1
    for j, (m, y) in enumerate(rows):
        for i in range(m): e = k.r.uniform(-.06, .06) * L; cyl(k, W(-L / 2 + e, y, (i - (m - 1) / 2) * 2.05 * r), W(L / 2 + e, y, (i - (m - 1) / 2) * 2.05 * r), [(0, 0), (r, 0), (r * .97, .5), (r * .8, 1), (0, 1)], 3 + (i + j) % 2, g if (i + j) % 3 else 'RedWood', 8)
    m = rows[0][0]
    for x in (-.3, .3):
        for d in (-1, 1): bar(k, W(L * x, 0, d * (m * 1.025 * r + .35)), W(L * x, r * 2.6, d * (m * 1.025 * r + .35)), .5, .5, 6, g, up=X)
def boards(k, W, L, w, n, g='Timber'):   # papan lambung bertumpuk, tidak rapi
    for j in range(n):
        for i in range(2): f = frame(W(k.r.uniform(-.5, .5), .22 + .46 * j, (i - .5) * w * .52), W.yaw + k.r.uniform(-4, 4)); bar(k, f(-L / 2, 0, 0), f(L / 2, 0, 0), w * .46, .36, k.r.choice((0, 1, 2)), g if (j * 2 + i) % 3 else 'RedWood')
# ---------- kolisi: kotak pas tiap benda padat dicatat dari titik mesh-nya sendiri, lalu dibaca tools/island_abandoned_harbor.py (jadi balok 'Prop')
SOLIDS = []
def note(yaw, P, name=''):   # kotak searah yaw yang membungkus titik P
    R = Matrix.Rotation(math.radians(-yaw), 3, 'Y'); Q = [R @ V(p) for p in P]; lo = [min(q[i] for q in Q) for i in range(3)]; hi = [max(q[i] for q in Q) for i in range(3)]; c = Matrix.Rotation(math.radians(yaw), 3, 'Y') @ V([(a + b) / 2 for a, b in zip(lo, hi)])
    SOLIDS.append(dict(n=name, c=[round(v, 3) for v in (c.x, lo[1], c.z)], s=[round(b - a, 3) for a, b in zip(lo, hi)], yaw=round(yaw, 2)))
def tracked(fn):
    def run(k, W, *a, **o):
        n = {g: len(f) for g, f in k.f.items()}; fn(k, W, *a, **o); P = [p for g, f in k.f.items() for face in f[n.get(g, 0):] for p in face[0]]
        if callable(W): yaw = W.yaw
        else: d = V(a[0]); yaw = math.degrees(math.atan2(d.x, d.z))   # roda: poros `n`
        note(yaw, P, fn.__name__)
    return run
cannon, sailroll, wheel, anchor, crate, barrel, chest, boards = map(tracked, (cannon, sailroll, wheel, anchor, crate, barrel, chest, boards))
def place(o, s=1., M=None):   # skala / pindahkan objek jadi (titik Blender)
    for v in o.data.vertices: v.co = v.co * s
def merge_kits(kits, s=1.):
    for k in kits:
        k.done()
        for g in k.f:
            o = bpy.data.objects.get(f'{k.n}_{g}')
            if o and s != 1: place(o, s)
