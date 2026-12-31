# Meriam 10 set komponen kapal. Laras, kereta, roda, & trunnion SAMA untuk semua set (barrel_, carriage); tiap set = warna + fungsi hiasan di SETS.
# Titik asal = tengah kereta di lantai, laras ke -z. Poros, trunnion, & mulut = StarterCannon (player_ship_kit.build_cannon), jadi Attachment Muzzle dipakai ulang.
# Mesh: CannonBase_Paint (kereta) & CannonBarrel_Paint (laras + hiasannya). Dijalankan lewat ship_set.py.
from ship_sets_kit import *
CHECK = ('Cannon',); G = 'Paint'; TZ = -1.1; REAR = MUZZLE + 6.65   # trunnion & ujung belakang laras (z)
IN, CHK, PAN, ORN = .92, 1.32, 1.44, 1.56   # sisi x: dalam pipi, luar pipi, luar pelat, luar hiasan; antarlapisan >= .1
CHEEK = [(1.95, .6), (1.95, 1.12), (1.25, 1.12), (1.25, 1.56), (.5, 1.56), (.5, 1.98), (-.28, 1.98), (-.54, 2.22), (-1.66, 2.22), (-1.88, 1.86), (-1.98, .6)]   # (z, y)
WHEELS = ((-1.2, .7), (1.25, .62))

def inset(pts, d):   # geser semua tepi poligon ke dalam sejauh d
    n = len(pts); s = 1 if sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) > 0 else -1; out = []
    for i in range(n):
        p, q, r = [V((*pts[j % n], 0)) for j in (i - 1, i, i + 1)]; a, b = (q - p).normalized(), (r - q).normalized(); na, nb = [V((-e.y, e.x, 0)) * s for e in (a, b)]; m = na + nb; m = m * (d / max(m.dot(na), .3)); out.append((q.x + m.x, q.y + m.y))
    return out
def panel(k, pts, x0, x1, b, bev=.05, both=False):   # lempeng tegak (z, y) dari x0 ke x1 (sisi luar) dengan bevel tipis yang terang di tepi
    d = 1 if x1 > x0 else -1; n = len(pts); I = inset(pts, bev); c = [sum(p[i] for p in pts) / n for i in (0, 1)]; ar = 1 if sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) > 0 else -1
    P = lambda q, x: V((x, q[1], q[0])); k.facet([P(q, x1) for q in I], b, V((d, 0, 0))); xb = x0 + d * bev if both else x0; k.facet([P(q, x0) for q in (I if both else pts)], b, V((-d, 0, 0)))
    for i in range(n):
        j = (i + 1) % n; a, e = pts[i], pts[j]; L = math.dist(a, e); u = a[0] + a[1]; o = V((0, -(e[0] - a[0]), e[1] - a[1])) * ar; w = abs(x1 - x0) * .5
        k.face(G, [P(a, xb), P(e, xb), P(e, x1 - d * bev), P(a, x1 - d * bev)], [k.uv(G, u, .3, b), k.uv(G, u + L, .3, b), k.uv(G, u + L, .3 + w, b), k.uv(G, u, .3 + w, b)], o)
        for x, y, side in ((x1 - d * bev, x1, d),) + (((xb, x0, -d),) if both else ()): k.face(G, [P(a, x), P(e, x), P(I[j], y), P(I[i], y)], [k.uv(G, u, .06, b), k.uv(G, u + L, .06, b), k.uv(G, u + L, 0, b), k.uv(G, u, 0, b)], o.normalized() + V((side, 0, 0)))
def disc(k, prof, n, b, x, y, z, s):   # benda putar berporos x; prof (r, jarak keluar dari x)
    turned(k, lambda: k.lathe((0, 0, 0), prof, n, b, G, False), RZ @ Matrix.Rotation(math.pi if s > 0 else 0, 3, 'X'), (x, y, z))

def carriage(wood, trim, wheel, hub):   # trim = lis pipi yang mengintip di anak tangga & depan; wood = pelat luar; kembalikan K supaya hiasan bisa ditambah
    k = SK('CannonBase', 5); trim, wood, wheel, hub = map(band, (trim, wood, wheel, hub))
    for s in (-1, 1):
        panel(k, CHEEK, s * IN, s * CHK, trim); panel(k, inset(CHEEK, .15), s * (CHK - .02), s * PAN, wood, .04)
        for z, r in WHEELS:
            disc(k, [(0, 0), (r - .05, 0), (r, .05), (r, .37), (r - .05, .42), (0, .42)], 16, wheel, s * 1.6, r, z, s)
            disc(k, [(.5 * r, .4), (.5 * r, .5), (.5 * r - .04, .54), (0, .54)], 10, hub, s * 1.6, r, z, s)
        for e in (-1, 1): k.box((s * 1.2, 2.38, TZ + e * .45), (0, 1, 0), (1, 0, 0), .5, .46, .14, hub, G, ch=.03)   # kaki topi trunnion, bertumpu di puncak pipi
        k.box((s * 1.2, 2.7, TZ), (0, 0, 1), (1, 0, 0), 1.2, .62, .2, hub, G, ch=.04)
    k.box((0, .9, .02), (0, 0, 1), (1, 0, 0), 3.4, 2, .34, trim, G, ch=.04)   # lantai kereta
    for z, r in WHEELS: k.beam((-1.7, r, z), (1.7, r, z), .4, .4, wheel, G)
    panel(k, [(1.6, .96), (1.6, 1.3), (1.42, 1.42), (.1, 1.2), (.1, .96)], -.52, .52, wood, .04, True)   # baji di bawah pangkal laras
    return k
def tube(k, prof, b, n=20):   # benda putar berporos laras; serat cat memanjang searah laras, tanpa garis tepi baris
    M = lambda r, d, t: V((r * math.cos(t), AXIS + r * math.sin(t), REAR - d)); wave = lambda i: .22 + .56 * abs((i * .13) % 2 - 1)
    for (r0, d0), (r1, d1) in zip(prof, prof[1:]):
        for i in range(n):
            a, e = [2 * math.pi * (q + .5) / n for q in (i, i + 1)]; m = (a + e) / 2; P = [M(r0, d0, a), M(r1, d1, a), M(r1, d1, e), M(r0, d0, e)]; o = V((math.cos(m) * (d1 - d0), math.sin(m) * (d1 - d0), r1 - r0)); L0, L1 = d0 - r0, d1 - r1
            U = [k.uv(G, L0, wave(i), b), k.uv(G, L1, wave(i), b), k.uv(G, L1, wave(i + 1), b), k.uv(G, L0, wave(i + 1), b)]; q = [0, 1, 2] if r0 < 1e-5 else [0, 1, 3] if r1 < 1e-5 else [0, 1, 2, 3]; k.face(G, [P[j] for j in q], [U[j] for j in q], o)
def radius(d): return .87 - (d - 1.12) * (.87 - .63) / (5.72 - 1.12)   # jari-jari badan laras di jarak d dari ujung belakang
RINGS = ((1.2, .3), (2.45, .32), (4.38, .27))
def barrel_(body, ring, muzzle, bore='black', glow=None):   # satu permukaan putar menerus; tiap ruas punya warna. glow = warna dasar lubang untuk set yang menyala
    k = SK('CannonBarrel', 6); R = radius; runs = [(body, [(0, 0), (.2, 0), (.34, .1), (.36, .2), (.24, .4), (.26, .46), (.78, .54), (.96, .6), (1.0, .66), (1.0, 1.0), (.96, 1.05), (R(1.05), 1.05)])]; at = R(1.05), 1.05
    for d, w in RINGS:
        a, b = R(d) + .1, R(d + w) + .1; runs += [(body, [at, (R(d), d)]), (ring, [(R(d), d), (a - .03, d), (a, d + .03), (b, d + w - .03), (b - .03, d + w), (R(d + w), d + w)])]; at = R(d + w), d + w
    runs += [(body, [at, (R(5.72), 5.72), (.70, 5.86), (.84, 6.17)]), (muzzle, [(.84, 6.17), (.90, 6.17), (.94, 6.21), (.94, 6.6), (.89, 6.65), (.64, 6.65), (.60, 6.6), (.60, 6.52)]), (bore, [(.60, 6.52), (.60, 5.3)]), (glow or bore, [(.60, 5.3), (0, 5.3)])]
    for c, prof in runs: tube(k, prof, band(c))
    for s in (-1, 1): disc(k, [(.36, 0), (.36, .82), (.32, .86), (0, .86)], 12, band(ring), s * .72, AXIS - .02, TZ, s)   # trunnion
    return k
def fin(k, pts, b, t=.2):   # sirip di punggung laras: titik (jarak dari ujung belakang, tinggi dari poros)
    panel(k, [(REAR - d, AXIS + y) for d, y in pts], -t / 2, t / 2, band(b), .05, True)

# ---------- hiasan per set
def marlin_base(k):   # ombak dua puncak di pelat pipi
    for s in (-1, 1): panel(k, [(1.74, .84), (1.74, .98), (.82, 1.37), (.12, 1.02), (-.74, 1.74), (-1.68, 1.24), (-1.7, .84)], s * (PAN - .02), s * ORN, band('blue'), .04)
def marlin_barrel(k): fin(k, [(1.66, .55), (1.4, 2.12), (2.3, 1.72), (3.1, 1.34), (4.1, .5)], 'steel')
SETS = dict(marlin=dict(carriage=('navy', 'white', 'navy', 'steel'), barrel=('blue', 'steel', 'steel'), base_extra=marlin_base, barrel_extra=marlin_barrel))
def build(name):
    s = SETS[name]; k = carriage(*s['carriage']); s['base_extra'](k); k.done(); k = barrel_(*s['barrel']); s['barrel_extra'](k); k.done()
def preview(name):
    six('cannon', 'Cannon', ((9, 6.6, -10.4), (0, 2.05, -1.1), 68))
    # di samping StarterCannon & pemain 5 stud
    old = set(bpy.data.objects); build_cannon('PreviewOld'); iron = [o for o in bpy.data.objects if o not in old]
    for o in iron: o.location.x -= 5.5
    b = SK('PreviewMan', 1); man(b, 4.2, 0, 0); b.done(); f = SK('PreviewFloor', 1); f.box((-1, -.32, -1), (1, 0, 0), (0, 0, 1), 18, 12, .6, 3); f.done()
    six('cannon', 'Cannon', extra=[('beside', (7, 9, -19), (-1, 1.8, -1), 48), ('besideflat', (-1, 2.4, -40), (-1, 2.4, 0), 90), ('rear', (-9, 7, 11), (0, 1.8, -.8), 60), ('bore', (2.2, 3.4, -10), (0, 2, 0), 60)]) if 'BESIDE' in sys.argv else None
