# Meriam 10 set komponen kapal. Laras, kereta, roda, & trunnion SAMA untuk semua set (barrel_, carriage); tiap set = warna + fungsi hiasan di SETS.
# Titik asal = tengah kereta di lantai, laras ke -z. Poros, trunnion, & mulut = StarterCannon (player_ship_kit.build_cannon), jadi Attachment Muzzle dipakai ulang.
# Mesh: CannonBase_Paint (kereta) & CannonBarrel_Paint (laras + hiasannya). Dijalankan lewat ship_set.py.
from ship_sets_kit import *
CHECK = ('CannonBase', 'CannonBarrel'); G = 'Paint'; TZ = -1.1; REAR = MUZZLE + 6.65   # trunnion & ujung belakang laras (z)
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
def tube(k, prof, b, n=20, smooth=False):   # benda putar berporos laras; serat cat memanjang searah laras, tanpa garis tepi baris
    M = lambda r, d, t: V((r * math.cos(t), AXIS + r * math.sin(t), REAR - d)); wave = lambda i: .22 + .56 * abs((i * .13) % 2 - 1)
    for (r0, d0), (r1, d1) in zip(prof, prof[1:]):
        for i in range(n):
            a, e = [2 * math.pi * (q + .5) / n for q in (i, i + 1)]; m = (a + e) / 2; P = [M(r0, d0, a), M(r1, d1, a), M(r1, d1, e), M(r0, d0, e)]; o = V((math.cos(m) * (d1 - d0), math.sin(m) * (d1 - d0), r1 - r0)); L0, L1 = d0 - r0, d1 - r1
            U = [k.uv(G, L0, wave(i), b), k.uv(G, L1, wave(i), b), k.uv(G, L1, wave(i + 1), b), k.uv(G, L0, wave(i + 1), b)]; q = [0, 1, 2] if r0 < 1e-5 else [0, 1, 3] if r1 < 1e-5 else [0, 1, 2, 3]; k.face(G, [P[j] for j in q], [U[j] for j in q], o, smooth)
def radius(d): return .87 - (d - 1.12) * (.87 - .63) / (5.72 - 1.12)   # jari-jari badan laras di jarak d dari ujung belakang
RINGS = ((1.2, .3), (2.45, .32), (4.38, .27))
def barrel_(body, ring, muzzle, bore='black', glow=None, cascabel=None, smooth=False):   # satu permukaan putar menerus; tiap ruas punya warna. glow = warna dasar lubang untuk set yang menyala
    k = SK('CannonBarrel', 6); R = radius
    if cascabel:
        runs = [(cascabel, [(0, 0), (.2, 0), (.34, .1), (.36, .2), (.24, .4), (.26, .46)]),
                (body, [(.26, .46), (.78, .54), (.96, .6), (1.0, .66), (1.0, 1.0), (.96, 1.05), (R(1.05), 1.05)])]
    else:
        runs = [(body, [(0, 0), (.2, 0), (.34, .1), (.36, .2), (.24, .4), (.26, .46), (.78, .54), (.96, .6), (1.0, .66), (1.0, 1.0), (.96, 1.05), (R(1.05), 1.05)])]
    at = R(1.05), 1.05
    for d, w in RINGS:
        a, b = R(d) + .1, R(d + w) + .1; runs += [(body, [at, (R(d), d)]), (ring, [(R(d), d), (a - .03, d), (a, d + .03), (b, d + w - .03), (b - .03, d + w), (R(d + w), d + w)])]; at = R(d + w), d + w
    runs += [(body, [at, (R(5.72), 5.72), (.70, 5.86), (.84, 6.17)]), (muzzle, [(.84, 6.17), (.90, 6.17), (.94, 6.21), (.94, 6.6), (.89, 6.65), (.64, 6.65), (.60, 6.6), (.60, 6.52)]), (bore, [(.60, 6.52), (.60, 6.0 if glow else 5.3)]), (glow or bore, [(.60, 6.0), (.46, 5.9), (0, 5.84)] if glow else [(.60, 5.3), (0, 5.3)])]   # dasar lubang menyala dibuat dangkal supaya terlihat dari samping
    for c, prof in runs: tube(k, prof, band(c), 28 if smooth else 20, smooth and c == body)
    for s in (-1, 1): disc(k, [(.36, 0), (.36, .82), (.32, .86), (0, .86)], 12, band(ring), s * .72, AXIS - .02, TZ, s)   # trunnion
    return k
def fin(k, pts, b, t=.2):   # sirip di punggung laras: titik (jarak dari ujung belakang, tinggi dari poros)
    panel(k, [(REAR - d, AXIS + y) for d, y in pts], -t / 2, t / 2, band(b), .05, True)

# ---------- hiasan per set
def marlin_base(k):   # ombak dua puncak di pelat pipi
    for s in (-1, 1): panel(k, [(1.74, .84), (1.74, .98), (.82, 1.37), (.12, 1.02), (-.74, 1.74), (-1.68, 1.24), (-1.7, .84)], s * (PAN - .02), s * ORN, band('blue'), .04)
    bs = band('steel')
    for s in (-1, 1):   # ban besi roda
        for z, r in WHEELS: disc(k, [(r - .02, .10), (r + .11, .10), (r + .11, .32), (r - .02, .32)], 16, bs, s * 1.6, r, z, s)
def marlin_barrel(k):   # sirip baja menyapu ke belakang + tulang sirip timbul + paku keling di gelang
    fin(k, [(1.66, .55), (1.4, 2.12), (2.3, 1.72), (3.1, 1.34), (4.1, .5)], 'steel')
    for (d0, y0), (d1, y1) in (((2.05, .7), (1.72, 1.76)), ((2.62, .7), (2.34, 1.5)), ((3.2, .66), (3.0, 1.2))):
        panel(k, [(REAR - d, AXIS + y) for d, y in ((d0 - .07, y0), (d1 - .04, y1), (d1 + .04, y1), (d0 + .07, y0))], -.21, .21, band('blued'), .025, True)
    for d, w in RINGS:
        rr = radius(d + w * .5) + .1
        for i in range(8): a = 2 * math.pi * (i + .5) / 8; n = (math.cos(a), math.sin(a)); _rivet(k, (n[0] * rr, AXIS + n[1] * rr, REAR - d - w * .5), (*n, 0), 'steel', r=.055, h=.042)

def ram_base(k):   # tanduk melingkar di tiap pipi: tumbuh dari puncak pipi di belakang trunnion, menyapu ke belakang, bawah, lalu depan
    for s in (-1, 1):
        c = (.20, 1.93); P = horncurl(c, .93, .27, 118, 1.42, 1.26, 2.0, 44, s, .95); P = [V((s * 1.12, 2.0, -.42))] + P; ramhorn(k, P, .41, .09, 'horn', 14)
        for z, r in WHEELS: disc(k, [(r - .02, .10), (r + .11, .10), (r + .11, .32), (r - .02, .32)], 16, band('iron_warm'), s * 1.6, r, z, s)   # ban besi roda
def ram_barrel(k):   # kancing runcing kuningan + paku keling di gelang
    tube(k, [(0, -.42), (.27, -.02), (.42, .08), (.42, .20), (.3, .28)], band('brass_old'), 10)
    for d, w in RINGS:
        rr = radius(d + w * .5) + .1
        for i in range(8): a = 2 * math.pi * (i + .5) / 8; n = (math.cos(a), math.sin(a)); _rivet(k, (n[0] * rr, AXIS + n[1] * rr, REAR - d - w * .5), (*n, 0), 'brass_old', r=.055, h=.042)

def _rivet(k, c, nrm, col, r=0.055, h=0.042, n=6):   # paku keling kubah rendah (muka miring -> ramping & bebas z-fight)
    c = V(c); d = V(nrm).normalized()
    u = d.cross(V((0, 0, 1)) if abs(d.z) < .9 else V((1, 0, 0))).normalized(); w = d.cross(u); b = band(col)
    base = [c - d * .012 + (u * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n)) * r for i in range(n)]
    tip = c + d * h
    for i in range(n):
        j = (i + 1) % n; k.facet([base[i], base[j], tip], b, (base[i] + base[j] + tip) / 3 - c)

def _bridging_base(strap_m, riv_m, hi_m=None, gilded=False):
    def fn(k):
        bs = band(strap_m)
        for s in (-1, 1):
            # Ban besi melingkar pada ke-4 roda (di antara bevel roda, menonjol 0.11 radial -> bebas z-fight)
            for z, r in WHEELS:
                disc(k, [(r - .02, .10), (r + .11, .10), (r + .11, .32), (r - .02, .32)], 16, bs, s * 1.6, r, z, s)
            # 3 sabuk vertikal besi tempa di pipi luar kereta + paku keling kubah rendah
            for z, y0, y1 in ((-1.52, 1.50, 2.02), (-.35, .78, 1.84), (.42, .78, 1.42)):
                k.box((s * (PAN + .045), (y0 + y1) / 2, z), (0, 1, 0), (0, 0, 1), y1 - y0, .20, .13, bs, G, ch=.02)
                for yr in (y0 + .14, y1 - .14):
                    _rivet(k, (s * (PAN + .11), yr, z), (s, 0, 0), riv_m, r=.055, h=.04)
            if hi_m:
                # Lis kuningan/emas di puncak topi trunnion
                k.box((s * 1.2, 2.845, TZ), (0, 0, 1), (1, 0, 0), .96, .40, .13, band(hi_m), G, ch=.02)
            if gilded:
                # Bingkai garis emas di pipi kereta & cincin emas dalam pada roda
                bg = band('gold_plate')
                k.box((s * (PAN + .045), 1.08, .035), (0, 0, 1), (0, 1, 0), .50, .14, .13, bg, G, ch=.02)
                for z, r in WHEELS:
                    disc(k, [(.62 * r, .40), (.78 * r, .40), (.78 * r, .53), (.62 * r, .53)], 16, bg, s * 1.6, r, z, s)
    return fn

def _bridging_barrel(riv_m, hi_m=None, gilded=False):
    def fn(k):
        # Paku keling kubah rendah melingkar pada ke-3 gelang laras
        for d, w in RINGS:
            z = REAR - (d + w * .5); r_ring = radius(d + w * .5) + .1
            for i in range(8):
                a = 2 * math.pi * i / 8
                nx, ny = math.cos(a), math.sin(a)
                _rivet(k, (nx * r_ring, AXIS + ny * r_ring, z), (nx, ny, 0), riv_m, r=.052, h=.040)
        if hi_m:
            # Pisir bidik depan & belakang kuningan/emas yang ramping di atas laras
            bh = band(hi_m)
            k.box((0, AXIS + 1.00, REAR - 6.38), (0, 1, 0), (1, 0, 0), .18, .08, .12, bh, G, ch=.02, taper=.65)
            k.box((0, AXIS + 1.04, REAR - .84), (0, 1, 0), (1, 0, 0), .15, .14, .11, bh, G, ch=.02, taper=.75)
        if gilded:
            # 6 garis ukiran emas halus berpunggung rendah (tanpa muka sejajar laras -> ramping & bebas z-fight)
            bg = band('gold_satin')
            for i in range(6):
                a = 2 * math.pi * i / 6 + math.pi / 6
                ca, sa = math.cos(a), math.sin(a)
                nrm = V((ca, sa, 0)); side = V((-sa, ca, 0))
                for d0, d1 in ((1.52, 2.43), (2.79, 4.36), (4.67, 5.70)):
                    p0 = V((ca * radius(d0), AXIS + sa * radius(d0), REAR - d0))
                    p1 = V((ca * radius(d1), AXIS + sa * radius(d1), REAR - d1))
                    hw, hh = .034, .036
                    L0, R0, T0 = p0 - nrm * .01 - side * hw, p0 - nrm * .01 + side * hw, p0 + nrm * hh
                    L1, R1, T1 = p1 - nrm * .01 - side * hw, p1 - nrm * .01 + side * hw, p1 + nrm * hh
                    k.facet([L0, L1, T1, T0], bg, nrm - side); k.facet([T0, T1, R1, R0], bg, nrm + side)
                    k.facet([L0, T0, R0], bg, V((0, 0, 1))); k.facet([R1, T1, L1], bg, V((0, 0, -1)))
    return fn

def turtle_base(k):   # siku perunggu di kedua ujung pipi, perisai segi enam, ban besi roda
    br, ir = band('shell_bronze'), band('shell_iron')
    for s in (-1, 1):
        for z, y0, y1 in ((-1.62, .8, 1.98), (1.62, .8, 1.04)):
            k.box((s * (PAN + .05), (y0 + y1) / 2, z), (0, 1, 0), (0, 0, 1), y1 - y0, .3, .16, br, G, ch=.03)
            for y in ((y0 + .16, y1 - .16) if y1 > 1.5 else (.92,)): _rivet(k, (s * (PAN + .13), y, z), (s, 0, 0), 'shell_iron', r=.06, h=.05)
        c = V((s * (PAN - .01), 1.36, -.42)); P = [c + V((0, .4 * math.sin(math.pi * i / 3), .44 * math.cos(math.pi * i / 3))) for i in range(6)]; scute(k, P, [(s, 0, 0)] * 6, c, (s, 0, 0), 'sea_jade', .13, .05, .24, .04, 'shell_bronze')
        for z, r in WHEELS: disc(k, [(r - .02, .10), (r + .11, .10), (r + .11, .32), (r - .02, .32)], 16, ir, s * 1.6, r, z, s)
def turtle_barrel(k):   # dua baris sisik tempurung mengikuti lengkung laras + paku keling di gelang
    for d, L, R_ in ((1.975, .43, .46), (3.57, .62, .47)):
        for a0 in (-62, 0, 62):
            def at(u, v): r = radius(d + u); a = math.radians(a0) + v / r; n = V((math.sin(a), math.cos(a), 0)); return V((n.x * r, AXIS + n.y * r, REAR - d - u)), n
            Q = [at(*q) for q in ((L, 0), (L * .5, R_ * .87), (-L * .5, R_ * .87), (-L, 0), (-L * .5, -R_ * .87), (L * .5, -R_ * .87))]; c, n = at(0, 0); scute(k, [q[0] for q in Q], [q[1] for q in Q], c, n, 'sea_jade', .14, .05, .26, .05, 'sea_green')
    for d, w in RINGS:
        rr = radius(d + w * .5) + .1
        for i in range(8): a = 2 * math.pi * (i + .5) / 8; n = (math.cos(a), math.sin(a)); _rivet(k, (n[0] * rr, AXIS + n[1] * rr, REAR - d - w * .5), (*n, 0), 'shell_bronze', r=.055, h=.042)
def shark_base(k):   # sirip dada di atas roda belakang, siku & ban baja
    from ship_sets_figurehead import fin as blade
    st = band('shark_steel')
    for s in (-1, 1):
        blade(k, [(s * x, 1.56 - .34 * (x - CHK), z) for x, z in ((CHK + .02, .12), (1.95, .56), (2.55, 1.45), (2.86, 2.36), (2.25, 1.74), (CHK + .02, 1.16))], 'shark_deep', .16, .14, .05)
        for z, y0, y1 in ((-1.62, .8, 1.98), (1.62, .8, 1.04)):
            k.box((s * (PAN + .05), (y0 + y1) / 2, z), (0, 1, 0), (0, 0, 1), y1 - y0, .26, .16, st, G, ch=.03)
            for y in ((y0 + .16, y1 - .16) if y1 > 1.5 else (.92,)): _rivet(k, (s * (PAN + .13), y, z), (s, 0, 0), 'shark_steel', r=.06, h=.05)
        for z, r in WHEELS: disc(k, [(r - .02, .10), (r + .11, .10), (r + .11, .32), (r - .02, .32)], 16, st, s * 1.6, r, z, s)
def shark_barrel(k):   # sirip punggung, insang takik di moncong, gusi merah tua & gigi tertanam di bibir laras
    fin(k, [(1.62, .6), (1.18, 1.62), (.86, 2.14), (1.22, 2.10), (2.05, 1.72), (2.72, 1.26), (3.3, .6)], 'shark_deep', .22)
    tube(k, [(.62, 6.58), (.65, 6.70), (.70, 6.74), (.78, 6.73), (.82, 6.60)], band('shark_red'), 20)
    for i in range(12):
        t = 2 * math.pi * (i + .5) / 12; e = V((math.cos(t), math.sin(t), 0)); g = (1., .82, .94, .76)[i % 4]
        fang(k, V((0, AXIS, REAR - 6.72)) + e * .755, V((0, 0, -1)) - e * .06, e, .54 * g, .155 * (.8 + .2 * g), .08, 'shark_ivory', .10)
    for s in (-1, 1):
        for i in range(3):   # insang: celah gelap di antara bibir timbul
            d = 4.92 + i * .27
            for c, dd, w, h in (('black', 0, .045, .022), ('shark_gun', .10, .065, .055)):
                P = []
                for q in range(6): a = math.radians(-26 + 52 * q / 5); u = d + dd + .10 * math.sin(math.radians(180 * q / 5)); r = radius(u); P.append((V((s * math.cos(a) * r, AXIS + math.sin(a) * r, REAR - u)), V((s * math.cos(a), math.sin(a), 0)), w * math.sin(math.pi * (.12 + .76 * q / 5)), h))
                S = [[p - n * .03 - V((0, 0, w)), p + n * h, p - n * .03 + V((0, 0, w))] for p, n, w, h in P]
                for A, B, (_, n, _, _) in zip(S, S[1:], P):
                    for j, z in ((0, -1), (1, 1)): k.facet([A[j], A[j + 1], B[j + 1], B[j]], band(c), n + V((0, 0, z)))
    for d, w in RINGS:
        rr = radius(d + w * .5) + .1
        for i in range(8): a = 2 * math.pi * (i + .5) / 8; n = (math.cos(a), math.sin(a)); _rivet(k, (n[0] * rr, AXIS + n[1] * rr, REAR - d - w * .5), (*n, 0), 'shark_steel', r=.055, h=.042)
def eagle_base(k):   # sayap ukir di tiap pipi: menyapu ke belakang dari bahu kuningan, di luar topi trunnion (x >= 1.66) supaya laras bebas berputar & punggung juru meriam tetap lega
    for s in (-1, 1):
        C = V((s * 1.72, 2.02, -1.5)); fan = lambda a, L, x0, x1, b=0.: [C + V((s * (x0 + (x1 - x0) * t), math.sin(math.radians(a - b * (1 - t))) * L * t, math.cos(math.radians(a - b * (1 - t))) * L * t)) for t in (.05, .35, .7, 1)]
        for i in range(6): plume(k, fan(47 - 11.5 * i, 3.15 - .30 * i, .06 - .02 * i, .10, 5), (s, 0, 0), .32 - .012 * i, 'eagle_ivory', 'eagle_brass', .08, .05, 21, .74, root=.25)
        for i in range(5): plume(k, fan(42 - 12.5 * i, 1.62 - .12 * i, .24, .36, 5), (s, 0, 0), .24, 'eagle_char', None, .09, .05, 17, root=.3)
        disc(k, [(0, 0), (.42, 0), (.33, .48), (.44, .53), (.44, .60), (.32, .67), (.12, .74), (0, .74)], 12, band('eagle_brass'), s * 1.42, C.y, C.z, s)   # perisai bahu
        for z, r in WHEELS: disc(k, [(r - .02, .10), (r + .11, .10), (r + .11, .32), (r - .02, .32)], 16, band('eagle_iron'), s * 1.6, r, z, s)
def eagle_barrel(k):   # paruh berkait & sepasang alis di atas mulut laras (lubang tetap bebas) + paku keling
    from ship_sets_figurehead import loft
    P = lambda y, d, x=0.: V((x, AXIS + y, REAR - d)); loft(k, [P(.72, 5.55), P(.93, 5.95), P(1.04, 6.4), P(1.02, 6.8), P(.90, 7.12), P(.64, 7.26)], [(.18, .10), (.30, .20), (.33, .27), (.26, .26), (.14, .17), (.015, .02)], 'eagle_brass', 8)
    for s in (-1, 1): loft(k, [P(.90, 6.62, s * .20), P(.92, 6.42, s * .42), P(.90, 6.12, s * .56)], [(.05, .06), (.10, .09), (.03, .03)], 'eagle_brass', 6)
    for d, w in RINGS:
        rr = radius(d + w * .5) + .1
        for i in range(8): a = 2 * math.pi * (i + .5) / 8; n = (math.cos(a), math.sin(a)); _rivet(k, (n[0] * rr, AXIS + n[1] * rr, REAR - d - w * .5), (*n, 0), 'eagle_brass', r=.055, h=.042)
SETS = dict(
    eagle=dict(carriage=('eagle_char', 'eagle_ivory', 'eagle_char', 'eagle_brass'), barrel=('eagle_iron', 'eagle_brass', 'eagle_brass', 'black', None, None, True), base_extra=eagle_base, barrel_extra=eagle_barrel),
    shark=dict(carriage=('shark_deep', 'shark_gun', 'shark_deep', 'shark_steel'), barrel=('shark_gun', 'shark_steel', 'shark_steel', 'black', None, None, True), base_extra=shark_base, barrel_extra=shark_barrel),
    turtle=dict(carriage=('trim', 'sea_green', 'trim', 'shell_bronze'), barrel=('shell_bronze', 'shell_iron', 'shell_iron', 'black', None, None, True), base_extra=turtle_base, barrel_extra=turtle_barrel),
    marlin=dict(carriage=('navy', 'white', 'navy', 'steel'), barrel=('blued', 'steel', 'steel', 'black', None, None, True), base_extra=marlin_base, barrel_extra=marlin_barrel),
    ram=dict(carriage=('umber', 'umber_dark', 'umber', 'brass_old'), barrel=('iron_warm', 'brass_old', 'brass_old', 'black', None, None, True), base_extra=ram_base, barrel_extra=ram_barrel),
    ironbound=dict(carriage=('oak', 'wood_dark', 'wood_dark', 'iron_forged'), barrel=('iron_forged', 'iron_dark', 'iron_forged'),
                   base_extra=_bridging_base('iron_forged', 'iron_rivet'), barrel_extra=_bridging_barrel('iron_rivet')),
    navalbrass=dict(carriage=('oak', 'wood_dark', 'wood_dark', 'brass'), barrel=('iron_dark', 'brass', 'brass', 'black', None, 'brass'),
                    base_extra=_bridging_base('iron_dark', 'bronze', 'brass'), barrel_extra=_bridging_barrel('bronze', 'brass')),
    gilded=dict(carriage=('mahogany', 'walnut_dark', 'walnut_dark', 'gold_plate'), barrel=('steel_dark', 'gold_plate', 'gold_plate', 'black', None, 'gold_plate'),
                base_extra=_bridging_base('steel_dark', 'gold_plate', 'gold_plate', True), barrel_extra=_bridging_barrel('gold_plate', 'gold_plate', True)),
)
def lion_base(k):   # medali surai di tiap pipi, ban besi roda
    for s in (-1, 1):
        c = V((s * (PAN - .02), 1.27, .12)); disc(k, [(.33, 0), (.33, .13), (.28, .18), (.19, .18), (.15, .25), (0, .29)], 14, band('lion_gold'), c.x, c.y, c.z, s)   # wajah emas bersurai cokelat, seperti kerahnya
        for i in range(8):   # delapan ikal gemuk pendek yang berpusar searah (lurus = kelopak bunga, lima ke belakang = jari tangan)
            a = 2 * math.pi * (i + .5) / 8; P = [c + V((s * h, math.sin(a + q) * r, math.cos(a + q) * r)) for r, q, h in ((.27, 0, .05), (.42, .08, .07), (.53, .30, .06), (.60, .64, .04))]
            surai(k, P, (s, 0, 0), [.15, .14, .09], [.10, .13, .09], 'lion_mane', groove=False)
        for z, r in WHEELS: disc(k, [(r - .02, .10), (r + .11, .10), (r + .11, .32), (r - .02, .32)], 16, band('lion_iron'), s * 1.6, r, z, s)
def lion_barrel(k):   # kerah surai seperti dicor: dua baris ikal lebar menempel di laras, ujungnya melengkung menyapu ke belakang
    for row, (d0, R, L, col) in enumerate(((5.62, (.64, .72, .74, .72, .74), .95, 'lion_mane'), (6.17, (.78, .90, .91, .85, .85), .92, 'lion_gold'))):
        for i in range(11):   # helai terangkat / baris ketiga pernah terbaca jerami, kulit pisang, & artichoke
            a = 2 * math.pi * (i + .5 * row) / 11; P = []; O = []
            for t, r, tw in zip((0, .26, .54, .80, 1), R, (0, .0, .06, .20, .40)): e = V((math.sin(a + tw), math.cos(a + tw), 0)); P.append(e * r + V((0, AXIS, REAR - d0 + L * t))); O.append(e)
            surai(k, P, O, [.27, .285, .24, .14], [.10, .15, .14, .09], col, groove=False, base=.5)
    for d, w in RINGS:
        rr = radius(d + w * .5) + .1
        for i in range(8): a = 2 * math.pi * (i + .5) / 8; n = (math.cos(a), math.sin(a)); _rivet(k, (n[0] * rr, AXIS + n[1] * rr, REAR - d - w * .5), (*n, 0), 'lion_gold', r=.055, h=.042)
SETS['lion'] = dict(carriage=('lion_gold_dark', 'lion_maroon', 'lion_gold_dark', 'lion_gold'), barrel=('lion_gold', 'lion_maroon', 'lion_maroon', 'lion_iron', None, None, True), base_extra=lion_base, barrel_extra=lion_barrel)
def _tires(k, col):   # ban besi keempat roda
    for s in (-1, 1):
        for z, r in WHEELS: disc(k, [(r - .02, .10), (r + .11, .10), (r + .11, .32), (r - .02, .32)], 16, band(col), s * 1.6, r, z, s)
def _ringrivets(k, col):
    for d, w in RINGS:
        rr = radius(d + w * .5) + .1
        for i in range(8): a = 2 * math.pi * (i + .5) / 8; n = (math.cos(a), math.sin(a)); _rivet(k, (n[0] * rr, AXIS + n[1] * rr, REAR - d - w * .5), (*n, 0), col, r=.055, h=.042)
def on_barrel(d0, a0):   # (u, v) stud -> kulit laras di jarak d0 dari belakang, sudut a0 (0 = atas)
    def f(u, v): r = radius(d0 + u); a = math.radians(a0) + v / r; n = V((math.sin(a), math.cos(a), 0)); return V((n.x * r, AXIS + n.y * r, REAR - d0 - u)), n
    return f
def bull_base(k):   # retakan bara di pipi kereta, siku & ban besi, cincin perunggu di buritan pipi
    _tires(k, 'bull_iron'); b = band('bull_iron')
    for s in (-1, 1):
        for z, y0, y1 in ((-1.62, .8, 1.98), (1.62, .8, 1.04)):
            k.box((s * (PAN + .05), (y0 + y1) / 2, z), (0, 1, 0), (0, 0, 1), y1 - y0, .28, .16, b, G, ch=.03)
            for y in ((y0 + .16, y1 - .16) if y1 > 1.5 else (.92,)): _rivet(k, (s * (PAN + .13), y, z), (s, 0, 0), 'bull_bronze', r=.06, h=.05)
        at = lambda u, v, s=s: (V((s * PAN, 1.30 - .17 * u + v, -1.38 + u)), V((s, 0, 0)))
        cracks(k, at, fissure(7 if s > 0 else 12, 2.72, .27, .062, 8, 4), h=.05, lip='bull_dark')
def bull_barrel(k):   # retakan bara di ketiga ruas laras, sepasang tanduk tumbuh dari kerah besi di belakang mulut
    from ship_sets_figurehead import loft
    for i, a0 in enumerate((-95, -32, 30, 92)): cracks(k, on_barrel(2.82, a0), fissure(20 + i, 1.50, .24, .060, 6, 3), h=.05, lip='bull_dark')
    for i, a0 in enumerate((-70, 0, 70)): cracks(k, on_barrel(1.54, a0), fissure(31 + i, .87, .20, .055, 4, 2), h=.05, lip='bull_dark')
    for i, a0 in enumerate((-48, 48)): cracks(k, on_barrel(4.70, a0), fissure(41 + i, .92, .15, .045, 4, 2), h=.045, lip='bull_dark')
    for s in (-1, 1):
        q = lambda x, y, d: V((s * x, AXIS + y, REAR - d)); loft(k, [q(.46, .30, 5.28), q(.78, .48, 5.24)], [(.33, .33), (.31, .31)], 'bull_iron', 8, up=(0, 1, 0))
        loft(k, [q(.66, .41, 5.26), q(1.02, .62, 5.24), q(1.28, .98, 5.38), q(1.30, 1.40, 5.72)], [(.255,) * 2, (.235,) * 2, (.19,) * 2, (.125,) * 2], 'bull_horn', 8, up=(0, 0, 1)); loft(k, [q(1.30, 1.38, 5.70), q(1.22, 1.62, 5.98), q(1.10, 1.78, 6.28)], [(.118,) * 2, (.07,) * 2, (.012,) * 2], 'ember', 8, up=(0, 0, 1))
    _ringrivets(k, 'bull_bronze')
SETS['bull'] = dict(carriage=('bull_dark', 'bull_char', 'bull_dark', 'bull_iron'), barrel=('bull_gun', 'bull_dark', 'bull_iron', 'bull_dark', 'ember', None, True), base_extra=bull_base, barrel_extra=bull_barrel)
def lantern_base(k):   # lis kuningan di pipi, ban kuningan, dua lentera di lengan gantung belakang
    _tires(k, 'lan_brass'); b = band('lan_brass')
    for s in (-1, 1):
        for z, y0, y1 in ((-1.62, .8, 1.98), (1.62, .8, 1.04)):
            k.box((s * (PAN + .05), (y0 + y1) / 2, z), (0, 1, 0), (0, 0, 1), y1 - y0, .24, .16, b, G, ch=.03)
            for y in ((y0 + .16, y1 - .16) if y1 > 1.5 else (.92,)): _rivet(k, (s * (PAN + .13), y, z), (s, 0, 0), 'lan_ivory', r=.055, h=.045)
        x, z = s * 1.18, 1.52; k.beam((x, 1.06, z), (x, 2.60, z), .17, .17, b, G, w=(1, 0, 0), ch=.03); k.beam((x - s * .08, 2.52, z), (s * 2.14, 2.52, z), .14, .14, b, G, ch=.025); k.beam((x, 2.05, z), (s * 1.62, 2.50, z), .10, .10, b, G, ch=.02)
        lamp(k, (s * 2.02, 1.62, z), .70, 'lan_brass', 'amber')
def lantern_barrel(k):   # ruas tengah = rumah lentera: enam kaca menyala berbingkai kuningan menonjol
    b = band('lan_brass'); gl = band('amber')
    for d0, d1 in ((2.90, 4.26), (1.62, 2.34)):
        for i in range(6):
            a0 = 60 * i; h = 15.5
            def p(d, a, o): r = radius(d) + o; t = math.radians(a0 + a); return V((math.sin(t) * r, AXIS + math.cos(t) * r, REAR - d))
            O = [(d0, -h), (d0, h), (d1, h), (d1, -h)]; I = [(d0 + .12, -h + 7), (d0 + .12, h - 7), (d1 - .12, h - 7), (d1 - .12, -h + 7)]; c = p((d0 + d1) / 2, 0, 0); n = c - V((0, AXIS, c.z))
            for j in range(4):
                z = (j + 1) % 4; k.facet([p(*O[j], .17), p(*O[z], .17), p(*I[z], .20), p(*I[j], .20)], b, n); k.facet([p(*O[j], -.03), p(*O[z], -.03), p(*O[z], .17), p(*O[j], .17)], b, (p(*O[j], 0) + p(*O[z], 0)) / 2 - c); k.facet([p(*I[j], .13), p(*I[z], .13), p(*I[z], .20), p(*I[j], .20)], b, c - (p(*I[j], 0) + p(*I[z], 0)) / 2)
            k.facet([p(*q, .13) for q in I], gl, n)
    _ringrivets(k, 'lan_ivory')
SETS['lantern'] = dict(carriage=('lan_deep', 'lan_navy', 'lan_deep', 'lan_brass'), barrel=('lan_navy', 'lan_brass', 'lan_brass', 'lan_deep', 'amber', None, True), base_extra=lantern_base, barrel_extra=lantern_barrel)
def build(name):
    s = SETS[name]; k = carriage(*s['carriage']); s['base_extra'](k); k.done(); k = barrel_(*s['barrel']); s['barrel_extra'](k); k.done()
def preview(name):
    six('cannon', 'Cannon', ((9, 6.6, -10.4), (0, 2.05, -1.1), 68))
    # di samping StarterCannon & pemain 5 stud
    old = set(bpy.data.objects); build_cannon('PreviewOld'); iron = [o for o in bpy.data.objects if o not in old]
    for o in iron: o.location.x -= 5.5
    b = SK('PreviewMan', 1); man(b, 4.2, 0, 0); b.done(); f = SK('PreviewFloor', 1); f.box((-1, -.32, -1), (1, 0, 0), (0, 0, 1), 18, 12, .6, 3); f.done()
    six('cannon', 'Cannon', extra=[('beside', (7, 9, -19), (-1, 1.8, -1), 48), ('besideflat', (-1, 2.4, -40), (-1, 2.4, 0), 90), ('rear', (-9, 7, 11), (0, 1.8, -.8), 60), ('bore', (2.2, 3.4, -10), (0, 2, 0), 60)]) if 'BESIDE' in sys.argv else None
