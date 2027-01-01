# Helm 10 set: HelmBase (alas + tiang + bantalan poros) & HelmWheel (roda, berputar di sumbu z lewat HUB). Titik asal = HelmSlot di dek, juru mudi di +z.
# Bentuk dasar sama untuk semua set: post() + rim() + spokes() + hub(). Ciri khas set = fungsi sendiri di WHEELS / BASES. Sketsa: ship_sets_sketch.py wheel_*
from ship_sets_kit import *
CHECK = ('Helm',); P = 'Paint'; HUB = V((0, 3.1, .95)); N = 8; ROT = math.pi / 8   # jumlah & sudut gagang pertama
def at(r, t, z=0.): return HUB + V((r * math.cos(t), r * math.sin(t), z))
def around(n, fn, a0=0.):   # hiasan berulang keliling pelek: fn(sudut)
    for i in range(n): fn(a0 + 2 * math.pi * i / n)
def rim(k, r0, r1, d, c, n=24, ch=.05):   # cincin berpenampang kotak bertepi miring, jari-jari r0..r1, tebal d
    z = d / 2; S = [(r0, -z + ch), (r0 + ch, -z), (r1 - ch, -z), (r1, -z + ch), (r1, z - ch), (r1 - ch, z), (r0 + ch, z), (r0, z - ch)]; m = ((r0 + r1) / 2, 0); b = band(c)
    for i in range(n):
        t0, t1 = [2 * math.pi * q / n for q in (i, i + 1)]; tm = (t0 + t1) / 2; L = 2 * math.pi * (r0 + r1) / 2 / n
        for (a, za), (e, ze) in zip(S, S[1:] + S[:1]):
            v = (.06, .94) if math.hypot(e - a, ze - za) > ch * 1.6 else (.02, .06); o = V((ze - za, -(e - a)))   # normal penampang ke luar
            if o.x * ((a + e) / 2 - m[0]) + o.y * ((za + ze) / 2) < 0: o = -o
            k.face(P, [at(a, t0, za), at(a, t1, za), at(e, t1, ze), at(e, t0, ze)], [k.uv(P, i * L, v[0], b), k.uv(P, i * L + L, v[0], b), k.uv(P, i * L + L, v[1], b), k.uv(P, i * L, v[1], b)], V((o.x * math.cos(tm), o.x * math.sin(tm), o.y)))
def spokes(k, r1, c, w=.2, n=N, rot=ROT):   # tertanam di pusat & pelek
    around(n, lambda t: k.beam(at(.3, t), at(r1, t), w, w, band(c), P, w=(0, 0, 1), ch=.03), rot)
def grips(k, r0, L, c, w=.27, n=N, rot=ROT):   # gagang sedikit melebar ke ujung
    around(n, lambda t: k.box(at((r0 + L) / 2, t), at(1, t) - HUB, (0, 0, 1), L - r0, w * .92, w * .92, band(c), P, ch=.04, taper=1.12), rot)
def spin(k, prof, c, n=12, z=0.):   # lathe di poros roda; prof = [(jari-jari, z relatif HUB)]
    turned(k, lambda: k.lathe((0, 0, 0), prof, n, band(c), P, False), Matrix.Rotation(math.pi / 2, 3, 'X'), HUB + V((0, 0, z)))
def hub(k, c, r=.42):   # pusat bertingkat + poros yang masuk ke bantalan tiang
    spin(k, [(0, -.95), (.16, -.95), (.16, -.29), (r - .06, -.29), (r, -.23), (r, .2), (r - .06, .26), (r - .16, .26), (r - .16, .33), (r - .21, .37), (0, .37)], c)
def post(c, iron, h=3.4, w=.55):   # alas 2 x 1,8; dua tiang; palang bantalan tempat poros masuk
    k = SK('HelmBase', 3); b = band(c); k.box((0, .2, .1), (1, 0, 0), (0, 0, 1), 2., 1.8, .4, b, P, ch=.06)
    for s in (-1, 1): k.beam((s * w, .25, .1), (s * w, h, .1), .9, .35, b, P, w=(0, 0, 1), ch=.05)
    k.beam((-w, HUB.y - .06, .1), (w, HUB.y - .06, .1), .5, .56, b, P, ch=.05); k.beam((-w, .95, .1), (w, .95, .1), .36, .4, b, P, ch=.05)   # bantalan & palang bawah
    spin(k, [(0, -.12), (.24, -.12), (.24, .08), (.19, .12), (0, .12)][::-1], iron, 10, -1.17); return k   # tutup poros di belakang
def blade(k, pts, c, t0=.18, t1=.07, inset=.09):   # lempeng pahat: tebal t0 di tengah, menipis ke tepi t1
    pts = [V(p) for p in pts]; m = sum(pts, V((0, 0, 0))) / len(pts); n = len(pts); I = []
    for i in range(n):   # titik dalam: geser kedua sisi sejajar ke dalam
        a, b, e = pts[i - 1], pts[i], pts[(i + 1) % n]; u, w = (b - a).normalized(), (e - b).normalized(); f = lambda d: (lambda q: q if q.dot(m - b) > 0 else -q)(V((-d.y, d.x, 0))); p, q = f(u), f(w); I.append(b + (p + q) * inset / max(.35, 1 + p.dot(q)))
    b = band(c); Z = lambda p, z: p + V((0, 0, z))
    for s in (-1, 1):
        k.facet([Z(p, s * t0 / 2) for p in I], b, V((0, 0, s)))
        for i in range(n): j = (i + 1) % n; o = (pts[i] + pts[j]) / 2 - m; Q = [Z(pts[i], s * t1 / 2), Z(pts[j], s * t1 / 2), Z(I[j], s * t0 / 2), Z(I[i], s * t0 / 2)]; k.face(P, Q, [k.uv(P, q.x + q.y, v, b) for q, v in zip(Q, (.02, .02, .06, .06))], o.normalized() * .3 + V((0, 0, s)))
    for i in range(n): j = (i + 1) % n; k.facet([Z(pts[i], -t1 / 2), Z(pts[j], -t1 / 2), Z(pts[j], t1 / 2), Z(pts[i], t1 / 2)], b, (pts[i] + pts[j]) / 2 - m)

# ---------- MARLIN: pelek gading berlapis cincin baja berpaku keling, 8 sirip ramping menyapu di antara gagang kayu
def base_marlin(): return post('navy', 'steel')
def wheel_marlin(k):
    rim(k, 1.27, 1.63, .34, 'white'); rim(k, 1.6, 1.79, .46, 'steel', ch=.04); spokes(k, 1.4, 'navy'); hub(k, 'steel'); grips(k, 1.68, 1.94, 'steel', .31); grips(k, 1.9, 2.32, 'trim', .25)
    def fin(t):
        e = at(1, t) - HUB; u = V((-e.y, e.x, 0)); p = HUB + e * 1.74; blade(k, [p + u * .10 - e * .08, p + e * .24 + u * .02, p + e * .52 - u * .30, p + e * .20 - u * .24, p - u * .30 - e * .08], 'blue', inset=.06)
    around(8, fin, .86)
    around(16, lambda t: _helm_rivet(k, at(1.695, t, .23), 'steel', r=.045, h=.035), ROT / 2)
    around(6, lambda t: _helm_rivet(k, at(.32, t, .26), 'steel', r=.042, h=.036))

# ---------- IRONSHELL: pelek hijau berlapis cincin perunggu, 4 perisai penjepit di arah mata angin, pusat berbentuk tempurung
def base_turtle():
    k = post('sea_green', 'shell_iron'); b = band('shell_bronze')
    for s in (-1, 1): k.box((s * .55, .7, .1), (0, 1, 0), (0, 0, 1), .62, 1.14, .59, b, P, ch=.05)   # sepatu tiang
    return k
def wheel_turtle(k):
    rim(k, 1.27, 1.61, .28, 'sea_green'); rim(k, 1.58, 1.8, .36, 'shell_bronze', ch=.04); spokes(k, 1.4, 'trim'); hub(k, 'shell_bronze', .46); grips(k, 1.7, 1.92, 'shell_bronze', .3); grips(k, 1.88, 2.26, 'sea_green', .26)
    def clamp(t):   # pelat penjepit melengkung mengikuti pelek + sisik segi enam timbul
        b = band('shell_bronze'); H = .27; S = [(1.15, -.285), (1.15, .24), (1.2, .29), (1.87, .29), (1.92, .24), (1.92, -.285)]; A = [t + H * (q / 3 * 2 - 1) for q in range(4)]
        for a, e in zip(A, A[1:]):
            for i in range(6): (r0, z0), (r1, z1) = S[i], S[(i + 1) % 6]; m = (a + e) / 2; o = V((-(z0 - z1) * math.cos(m), -(z0 - z1) * math.sin(m), -(r1 - r0))) * -1; o = o if o.dot(at((r0 + r1) / 2, m, (z0 + z1) / 2) - at(1.54, m)) > 0 else -o; k.facet([at(r0, a, z0), at(r0, e, z0), at(r1, e, z1), at(r1, a, z1)], b, o)
        for a, d in ((A[0], -1), (A[-1], 1)): k.facet([at(r, a, z) for r, z in S], b, V((-math.sin(a), math.cos(a), 0)) * d)
        e = at(1, t) - HUB; u = V((-e.y, e.x, 0)); c = HUB + e * 1.53 + V((0, 0, .29)); scute(k, [c + e * .24 * math.sin(math.pi * i / 3) + u * .27 * math.cos(math.pi * i / 3) for i in range(6)], [(0, 0, 1)] * 6, c, (0, 0, 1), 'shell_bronze', .07, .05, .28, .03, 'shell_iron')
        for q in (-.21, .21): _helm_rivet(k, at(1.53, t + q, .29), 'shell_iron', r=.05, h=.04)
    around(4, clamp)
    def ring_rivets(t):
        for d in (-.2, 0, .2): _helm_rivet(k, at(1.69, t + d, .18), 'shell_iron', r=.045, h=.035)
    around(4, ring_rivets, math.pi / 4)
    c = HUB + V((0, 0, .26)); scute(k, [c + V((math.cos(math.pi * i / 3), math.sin(math.pi * i / 3), 0)) * .37 for i in range(6)], [(0, 0, 1)] * 6, c, (0, 0, 1), 'sea_jade', .16, .09, .22, .04, 'sea_green')

# ---------- RAMHORN: dua roda kembar di satu poros + gulungan tali di tengah, dua tiang tunggal, ukiran tanduk di sisi tiang
RAMZ = 1.68   # jarak roda dari tengah alas (z dunia)
def moved(k, z, fn): turned(k, fn, Matrix.Identity(3), (0, 0, z - HUB.z))   # bangun di HUB lalu geser ke z dunia
def base_ram():
    k = SK('HelmBase', 3); b, d = band('umber'), band('umber_dark')
    k.beam((0, .2, -1.62), (0, .2, 1.62), .92, .4, d, P, w=(1, 0, 0), ch=.05)
    for z in (-.95, .95):
        s = 1 if z > 0 else -1
        k.beam((-.98, .27, z), (.98, .27, z), .62, .54, b, P, w=(0, 0, 1), ch=.05); k.beam((0, .4, z), (0, 3.52, z), .78, .40, b, P, w=(1, 0, 0), ch=.05)
        k.box((0, 3.1, z), (0, 1, 0), (1, 0, 0), .62, 1.0, .61, d, P, ch=.05)   # rumah poros
        k.box((0, .72, z), (0, 1, 0), (1, 0, 0), .2, .98, .60, band('iron_warm'), P, ch=.03)   # sabuk besi kaki tiang
        moved(k, z, lambda: spin(k, [(0, .28), (.36, .28), (.36, .37), (.32, .41), (0, .41)] if s > 0 else [(0, -.41), (.32, -.41), (.36, -.37), (.36, -.28), (0, -.28)], 'brass_old', 12))   # cincin poros di sisi roda
        for q in (-1, 1): ramhorn(k, [V((p.x, p.y, z + (p.z - z) * s)) for p in horncurl((z, 1.62), .50, .12, 100, 1.3, .36, .66, 32, q)], .17, .03, 'horn', 9, 6)
    return k
def wheel_ram(k):
    for z in (-RAMZ, RAMZ):
        s = 1 if z > 0 else -1
        def one():
            rim(k, 1.22, 1.6, .34, 'tan', 20); rim(k, 1.56, 1.70, .20, 'iron_warm', 20, ch=.03); spokes(k, 1.3, 'umber'); grips(k, 1.66, 2.02, 'umber_dark', .27); grips(k, 2.0, 2.12, 'horn', .27)
            spin(k, [(0, -.26), (.34, -.26), (.42, -.20), (.42, .20), (.34, .26), (.25, .26), (.25, .33), (.18, .38), (0, .38)] if s > 0 else [(0, -.38), (.18, -.38), (.25, -.33), (.25, -.26), (.34, -.26), (.42, -.20), (.42, .20), (.34, .26), (0, .26)], 'brass_old')
        moved(k, z, one)
        if s > 0: around(8, lambda t: _helm_rivet(k, at(1.41, t, z - HUB.z + .17), 'brass_old', r=.06, h=.045), ROT)
    prof = [(0, -.60), (.60, -.60), (.74, -.56), (.74, -.49), (.56, -.45)]   # tabung kayu berbibir + 7 lilitan tali menonjol
    moved(k, 0, lambda: spin(k, prof + [(r, -z) for r, z in prof[::-1]], 'tan', 12)); moved(k, 0, lambda: spin(k, [(.18, -1.45), (.18, 1.45)], 'iron_warm', 8))
    for i in range(7): z = -.36 + i * .12; moved(k, z, lambda: spin(k, [(.54, -.06), (.645, -.035), (.645, .035), (.54, .06)], 'rope_tan', 12))

# ---------- REEFSHARK: pelek gunmetal berban baja, gusi merah tua di sisi dalam, 16 gigi tertanam menghadap pusat
def base_shark():
    k = post('shark_deep', 'shark_steel'); b = band('shark_steel')
    for s in (-1, 1):   # sabuk baja tipis di kaki & bahu tiang
        for y in (.66, 2.3): k.box((s * .55, y, .1), (0, 1, 0), (0, 0, 1), .2, 1.1, .55, b, P, ch=.03)
    return k
def wheel_shark(k):
    rim(k, 1.36, 1.66, .38, 'shark_gun'); rim(k, 1.62, 1.79, .50, 'shark_steel', ch=.04); rim(k, 1.25, 1.42, .24, 'shark_red', ch=.05); spokes(k, 1.32, 'shark_deep'); hub(k, 'shark_steel', .44); grips(k, 1.7, 1.94, 'shark_steel', .31); grips(k, 1.9, 2.32, 'shark_gun', .26)
    for i in range(16):
        t = math.pi * (i + .5) / 8 ; g = (1., .84, .92, .78)[i % 4]; e = at(1, t) - HUB; fang(k, HUB + e * 1.265, -e, (0, 0, 1), .47 * g, .115 * (.75 + .25 * g), .085, 'shark_ivory', .05)
    around(16, lambda t: _helm_rivet(k, at(1.705, t, .25), 'shark_steel', r=.045, h=.035), ROT / 2)
    around(6, lambda t: _helm_rivet(k, at(.33, t, .26), 'shark_steel', r=.042, h=.036))

# ---------- BRIDGING: Ironbound, Naval Brass, Gilded
def _helm_rivet(k, c, col, r=.048, h=.038, n=6):   # paku keling kubah rendah menghadap +Z (bebas z-fight)
    c = V(c); b = band(col)
    base = [c + V((math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r, -.01)) for i in range(n)]
    tip = c + V((0, 0, h))
    for i in range(n):
        j = (i + 1) % n; k.facet([base[i], base[j], tip], b, (base[i] + base[j] + tip) / 3 - c)

def _bridging_post(wood, cap_back, strap_m, top_m=None, gilded=False):
    def fn():
        k = post(wood, cap_back)
        bs = band(strap_m)
        # 3 sabuk penguat besi/baja pada tiap tiang (di bawah hub y <= 2.45, z <= 0.66 -> lega terhadap roda)
        for s in (-1, 1):
            for y in (.72, 1.58, 2.38):
                k.box((s * .55, y, .1), (0, 1, 0), (0, 0, 1), .22, 1.12, .57, bs, P, ch=.03)
        if top_m:
            # Pelat kepala tiang kuningan/emas di puncak tiang (z = -0.46..0.55, mundur dari hub di z=0.66!)
            k.box((0, 3.48, .045), (1, 0, 0), (0, 0, 1), 1.68, 1.01, .16, band(top_m), P, ch=.03)
        if gilded:
            # Lis emas di alas (y = 0.14..0.28, bebas koplanar dari lantai & atas alas)
            k.box((0, .21, .1), (1, 0, 0), (0, 0, 1), 2.24, 2.04, .14, band('gold_plate'), P, ch=.03)
        return k
    return fn

def _bridging_wheel(wood, outer_m, hub_m, clamp_m, riv_m, inner_m=None, ferr_m=None, grip_band_m=None, pommel_m=None):
    def fn(k):
        rim(k, 1.24, 1.56, .34, wood)
        rim(k, 1.56, 1.73, .40, outer_m, ch=.04)
        if inner_m:
            rim(k, 1.08, 1.24, .40, inner_m, ch=.04)
        # Pelat penjepit jari-jari berpaku keling di sisi depan pelek (tidak menonjol ke belakang agar lega dari tiang)
        bc = band(clamp_m)
        def clamp(t):
            d = at(1, t) - HUB
            k.box(at(1.40, t, .14), d, (0, 0, 1), .32, .28, .24, bc, P, ch=.02)
            _helm_rivet(k, at(1.40, t, .28), riv_m, r=.05, h=.04)
        around(N, clamp, ROT)
        # Jari-jari (dengan ferrule kuningan/emas butt-joined bila ada)
        if ferr_m:
            bw, bf = band(wood), band(ferr_m)
            def seg_spoke(t):
                k.beam(at(.32, t), at(.58, t), .19, .19, bw, P, w=(0, 0, 1), ch=.03)
                k.beam(at(.58, t), at(.72, t), .25, .25, bf, P, w=(0, 0, 1), ch=.03)
                k.beam(at(.72, t), at(.92, t), .19, .19, bw, P, w=(0, 0, 1), ch=.03)
                k.beam(at(.92, t), at(1.08, t), .25, .25, bf, P, w=(0, 0, 1), ch=.03)
            around(N, seg_spoke, ROT)
        else:
            spokes(k, 1.24, wood)
        # Gagang (dengan cincin emas & tutup ujung/pommel butt-joined bila ada)
        if pommel_m:
            bw, bp = band(wood), band(pommel_m)
            def seg_grip(t):
                d = at(1, t) - HUB
                if grip_band_m:
                    k.box(at(1.81, t), d, (0, 0, 1), .18, .23, .23, bw, P, ch=.03)
                    k.box(at(1.96, t), d, (0, 0, 1), .12, .28, .28, band(grip_band_m), P, ch=.03)
                    k.box(at(2.08, t), d, (0, 0, 1), .12, .25, .25, bw, P, ch=.03)
                    k.box(at(2.20, t), d, (0, 0, 1), .12, .27, .27, bp, P, ch=.04)
                else:
                    k.box(at(1.93, t), d, (0, 0, 1), .42, .24, .24, bw, P, ch=.03, taper=1.10)
                    k.box(at(2.20, t), d, (0, 0, 1), .12, .27, .27, bp, P, ch=.04)
            around(N, seg_grip, ROT)
        else:
            grips(k, 1.73, 2.24, wood)
        # Poros kubah tengah + 6 paku keling kubah rendah di tepi hub
        hub(k, hub_m, r=.44)
        for i in range(6):
            a = 2 * math.pi * i / 6
            _helm_rivet(k, at(.30, a, .26), riv_m, r=.042, h=.036)
    return fn

# ---------- SEA EAGLE: poros = mulut meriam, gagang = peluru, bidik kuningan tetap di atas (tidak ikut berputar), bulu ukir di sisi luar tiang
def base_eagle():
    k = SK('HelmBase', 3); b = band('eagle_char'); br = band('eagle_brass'); k.box((0, .2, .1), (1, 0, 0), (0, 0, 1), 2., 1.8, .4, b, P, ch=.06)
    for s in (-1, 1):
        k.beam((s * .55, .25, .1), (s * .55, 2.98, .1), .9, .35, b, P, w=(0, 0, 1), ch=.05); k.box((s * .55, .60, .1), (0, 1, 0), (0, 0, 1), .44, 1.14, .59, br, P, ch=.05)
        for i, (z, y, L) in enumerate(((.36, 2.62, 1.15), (.10, 2.72, 1.55), (-.16, 2.62, 1.9))): plume(k, [(s * (.76 + .03 * t), y - L * t, z - .10 * t) for t in (0, .5, 1)], (s, 0, 0), .19, 'eagle_ivory', 'eagle_brass', .09, .07, 16, .74, up=(0, 0, 1))
        k.box((s * .71, 2.70, .1), (0, 0, 1), (1, 0, 0), 1.13, .42, .24, br, P, ch=.04)   # penjepit pangkal bulu
    k.beam((-.55, .95, .1), (.55, .95, .1), .36, .4, b, P, ch=.05)
    spin(k, [(0, -1.70), (.13, -1.70), (.19, -1.62), (.17, -1.52), (.12, -1.46), (.40, -1.41), (.53, -1.32), (.55, -1.14), (.50, -1.08), (.46, -.66)], 'eagle_iron', 14); spin(k, [(.46, -.66), (.57, -.63), (.57, -.46), (.50, -.42), (0, -.42)], 'eagle_brass', 14)   # laras pendek di pangkuan tiang
    spin2 = lambda c, fn: turned(k, fn, Matrix.Identity(3), V(c) - HUB)
    k.beam((0, 3.52, -.2), (0, 4.78, -.2), .19, .19, br, P, w=(0, 0, 1), ch=.04); k.box((0, 3.68, -.2), (0, 1, 0), (1, 0, 0), .24, .36, .34, br, P, ch=.05); spin2((0, 5.2, -.2), lambda: rim(k, .36, .49, .17, 'eagle_brass', 16, .035))   # bidik cincin
    k.beam((0, 4.82, -.2), (0, 5.58, -.2), .07, .07, br, P, w=(0, 0, 1), ch=.015); k.beam((-.38, 5.2, -.2), (.38, 5.2, -.2), .045, .045, br, P, w=(0, 0, 1), ch=.01); return k
def wheel_eagle(k):
    rim(k, 1.26, 1.60, .30, 'eagle_ivory'); spokes(k, 1.4, 'eagle_char', .20, 6, 0)
    spin(k, [(0, -.95), (.16, -.95), (.16, -.28), (.46, -.28), (.50, -.23), (.50, .10)], 'eagle_iron', 14); spin(k, [(.50, .10), (.60, .18), (.62, .24), (.62, .44), (.57, .50), (.40, .50)], 'eagle_brass', 14); spin(k, [(.40, .50), (.38, .46), (.38, .30), (0, .30)], 'black', 14)
    br = band('eagle_brass')
    def arm(t):
        d = at(1, t) - HUB; k.box(at(1.43, t), d, (0, 0, 1), .56, .52, .42, br, P, ch=.05); [_helm_rivet(k, at(q, t, .26), 'eagle_iron', r=.05, h=.04) for q in (1.27, 1.59)]; k.beam(at(1.66, t), at(2.0, t), .16, .16, band('eagle_char'), P, w=(0, 0, 1), ch=.03)
        c = at(2.12, t); R = .24; M = V((0, 1, 0)).rotation_difference(d).to_matrix(); turned(k, lambda: k.lathe((0, 0, 0), [(R * math.sin(a), -R * math.cos(a)) for a in (.35, .75, 1.15, 1.57, 2.0, 2.45)] + [(0, R)], 10, band('eagle_iron'), P, False), M, c)   # gagang = peluru besi di soket kuningan
        turned(k, lambda: k.lathe((0, 0, 0), [(.10, -.34), (.17, -.32), (.19, -.22), (.15, -.15)], 8, br, P, False), M, c)
    around(6, arm)
    for i in range(6):
        for q in (-.24, 0, .24): _helm_rivet(k, at(1.43, math.pi * (2 * i + 1) / 6 + q, .15), 'eagle_brass', r=.05, h=.04)
BASES = dict(
    eagle=base_eagle,
    turtle=base_turtle,
    marlin=base_marlin,
    shark=base_shark,
    ram=base_ram,
    ironbound=_bridging_post('wood_dark', 'iron_forged', 'iron_forged'),
    navalbrass=_bridging_post('wood_dark', 'brass', 'iron_dark', 'brass'),
    gilded=_bridging_post('walnut_dark', 'gold_plate', 'steel_dark', 'gold_plate', True),
)
WHEELS = dict(
    eagle=wheel_eagle,
    turtle=wheel_turtle,
    marlin=wheel_marlin,
    shark=wheel_shark,
    ram=wheel_ram,
    ironbound=_bridging_wheel('oak', 'iron_forged', 'iron_forged', 'iron_dark', 'iron_rivet'),
    navalbrass=_bridging_wheel('oak', 'iron_dark', 'brass', 'iron_dark', 'bronze', 'brass', 'brass', None, 'brass'),
    gilded=_bridging_wheel('mahogany', 'gold_plate', 'gold_plate', 'steel_dark', 'gold_plate', 'gold_satin', 'gold_plate', 'gold_satin', 'gold_plate'),
)
# ---------- LIONHEART: pelek marun berlapis cincin emas, 16 lidah surai di antara gagang, topeng singa ukiran di pusat
def base_lion():
    k = post('lion_maroon', 'lion_gold'); b = band('lion_gold_dark')
    for s in (-1, 1):
        for y, h in ((.60, .32), (2.42, .16)): k.box((s * .55, y, .1), (0, 1, 0), (0, 0, 1), h, 1.12, .57, b, P, ch=.05)   # sepatu & gelang tiang
    return k
def lion_mask(k, c, S):   # topeng singa heraldik menghadap +z; S = skala (1 = lebar ±1 stud), dipahat dengan alat ukir figurehead
    from ship_sets_figurehead import sculpt, tap, el, loft
    c = V(c); f0 = {g: len(f) for g, f in k.f.items()}
    sculpt(k, [el((0, .10, 0), (.40, .44, .22)), tap([(0, .30, .10), (0, .02, .26), (0, -.12, .30)], [.15, .12, .11]), el((0, -.17, .20), (.20, .12, .16)), el((0, -.36, .10), (.17, .12, .14)), el((.21, -.06, .08), (.16, .20, .14)), el((.19, .22, .17), (.17, .07, .09)), el((.34, .42, 0), (.12, .15, .08))], 'lion_gold', vox=.045, tri=520, smooth=2)
    loft(k, [(0, -.03, .36), (0, -.09, .43), (0, -.17, .40)], [(.10, .03), (.085, .04), (.02, .03)], 'lion_maroon_dark', 6)
    for s in (-1, 1): loft(k, [(s * .07, .10, .245), (s * .17, .135, .235), (s * .26, .17, .17)], [(.015, .02), (.05, .035), (.015, .02)], 'lion_iron', 5, up=(0, 1, 0)); loft(k, [(s * .05, .155, .30), (s * .17, .215, .275), (s * .30, .29, .17)], [(.04, .03), (.055, .04), (.02, .02)], 'lion_gold', 5, up=(0, 1, 0))
    for g, f in k.f.items(): f[f0.get(g, 0):] = [([V(p) * S + c for p in pts], uv, s) for pts, uv, s in f[f0.get(g, 0):]]
def wheel_lion(k):
    rim(k, 1.24, 1.66, .32, 'lion_maroon'); rim(k, 1.36, 1.54, .54, 'lion_gold', ch=.05); spokes(k, 1.4, 'lion_gold_dark'); hub(k, 'lion_gold_dark', .46); grips(k, 1.6, 1.86, 'lion_gold', .31); grips(k, 1.8, 2.26, 'lion_maroon', .26)
    def lick(t, g):   # lidah surai melengkung searah putaran, berukir di kedua sisi
        surai(k, [at(1.60, t), at(1.74, t + .005), at(1.88, t + .035 * g), at(2.02, t + .10 * g), at(2.2, t + .13 * g)], (0, 0, 1), [.15, .145, .115, .065], [.10, .12, .10, .06], 'lion_gold', both=True, groove=False)
    around(8, lambda t: [lick(t + e, 1) for e in (-.17, .06)])
    for r0, r1, n, z in ((.42, .86, 12, .13), (.34, .68, 11, .24)):   # dua lapis surai mengelilingi topeng
        for i in range(n): t = 2 * math.pi * (i + .25) / n; L = (r1 - r0) * (1 if i % 2 else .86); surai(k, [at(r0, t, z), at(r0 + L * .45, t + .05, z + .05), at(r0 + L * .8, t + .10, z + .03), at(r0 + L, t + .04, z)], (0, 0, 1), [.12, .14, .085], [.10, .11, .07], 'lion_mane', groove=False, base=1.)
    lion_mask(k, HUB + V((0, .0, .32)), .92)
BASES['lion'] = base_lion; WHEELS['lion'] = wheel_lion
# ---------- EMBER BULL: pelek arang retak membara berban besi, inti bara di balik cakar besi, sepasang tanduk
def base_bull():
    k = post('bull_dark', 'bull_iron'); b = band('bull_iron')
    for s in (-1, 1):
        for y, h in ((.62, .36), (2.40, .18)): k.box((s * .55, y, .1), (0, 1, 0), (0, 0, 1), h, 1.12, .57, b, P, ch=.05)
        cracks(k, lambda u, v, s=s: (V((s * (.55 + .175), 1.0 + u, .1 + v)), V((s, 0, 0))), fissure(51 if s > 0 else 52, 1.2, .24, .05, 5, 2), h=.05)
    return k
def wheel_bull(k):
    from ship_sets_figurehead import loft
    rim(k, 1.22, 1.61, .34, 'bull_char'); rim(k, 1.58, 1.79, .48, 'bull_iron', ch=.04); spokes(k, 1.4, 'bull_dark', .22); grips(k, 1.7, 1.94, 'bull_iron', .32); grips(k, 1.9, 2.30, 'bull_char', .27)
    for i in range(4):
        for z in (1, -1): cracks(k, lambda u, v, t=math.pi * i / 2 + .12, z=z: (at(1.415 + max(-.155, min(.135, v)), t + u / 1.415, z * .17), V((0, 0, z))), fissure(60 + i, 1.85, .145, .048, 8, 3), h=.05, lip='bull_dark', seg=.18)
    around(16, lambda t: _helm_rivet(k, at(1.685, t, .24), 'bull_bronze', r=.045, h=.035), ROT / 2)
    spin(k, [(0, -.95), (.16, -.95), (.16, -.29), (.46, -.29), (.52, -.22), (.52, .16), (.44, .22)], 'bull_iron', 12); spin(k, [(.44, .22), (.42, .15), (.36, .27), (.22, .38), (0, .43)], 'ember', 12)
    around(4, lambda t: loft(k, [at(.50, t, .12), at(.46, t, .32), at(.30, t, .46), at(.07, t, .52)], [(.085, .07), (.08, .07), (.07, .06), (.03, .04)], 'bull_iron', 6, up=(0, 0, 1)), math.pi / 4)   # cakar besi menahan inti bara
    for s in (-1, 1):
        q = lambda x, y, z=0.: HUB + V((s * x, y, z)); loft(k, [q(1.06, 1.08), q(1.50, 1.36)], [(.33, .30), (.34, .31)], 'bull_iron', 8, up=(0, 0, 1))
        loft(k, [q(1.38, 1.28), q(1.86, 1.50), q(2.24, 1.86, .03), q(2.38, 2.32, .08)], [(.29, .29), (.275, .275), (.225, .225), (.155, .155)], 'bull_horn', 9, up=(0, 0, 1)); loft(k, [q(2.378, 2.29, .08), q(2.33, 2.60, .12), q(2.18, 2.90, .18)], [(.148, .148), (.09, .09), (.012, .012)], 'ember', 8, up=(0, 0, 1))
BASES['bull'] = base_bull; WHEELS['bull'] = wheel_bull

# ---------- LANTERN MAIDEN: kemudi kaca patri; delapan kaca menyala di antara jari-jari kuningan, pusat segi enam
def base_lantern():
    k = post('lan_deep', 'lan_brass'); b = band('lan_brass')
    for s in (-1, 1):
        for y, h in ((.60, .30), (2.42, .16)): k.box((s * .55, y, .1), (0, 1, 0), (0, 0, 1), h, 1.12, .57, b, P, ch=.05)
    return k
def wheel_lantern(k):
    rim(k, 1.30, 1.62, .32, 'lan_navy'); rim(k, 1.58, 1.77, .44, 'lan_brass', ch=.04); rim(k, 1.15, 1.34, .42, 'lan_brass', ch=.04)
    spokes(k, 1.2, 'lan_brass', .15); spokes(k, 1.4, 'lan_brass', .10)
    def pane(t):   # kaca patri: bilah utama berlis silang
        a0, a1 = .22, .27; blade(k, [at(.66, t - a0), at(.66, t + a0), at(1.17, t + a1), at(1.17, t), at(1.17, t - a1)], 'amber', .12, .06, .05); k.beam(at(.60, t), at(1.2, t), .34, .05, band('lan_brass'), P, w=(0, 0, 1), ch=.01)
    around(8, pane, 0)
    hexa = lambda prof, c: spin(k, prof, c, 6)
    spin(k, [(0, -.95), (.16, -.95), (.16, -.29)], 'lan_brass'); hexa([(.16, -.29), (.58, -.29), (.66, -.22), (.66, .20), (.60, .27), (.50, .27)], 'lan_brass'); hexa([(.50, .27), (.48, .20), (.36, .32), (0, .36)], 'amber')
    around(6, lambda t: k.beam(at(.10, t, .36), at(.53, t, .25), .055, .07, band('lan_brass'), P, w=(0, 0, 1), ch=.01)); spin(k, [(.13, .30), (.13, .40), (.08, .46), (0, .46)], 'lan_brass', 8)
    grips(k, 1.7, 1.90, 'lan_brass', .30); grips(k, 1.86, 2.20, 'lan_navy', .25); grips(k, 2.18, 2.32, 'lan_brass', .27)
    around(16, lambda t: _helm_rivet(k, at(1.46, t, .16), 'lan_brass', r=.045, h=.035), ROT / 2)
BASES['lantern'] = base_lantern; WHEELS['lantern'] = wheel_lantern
def build(name):
    BASES[name]().done(); k = SK('HelmWheel', 4); WHEELS[name](k); k.done()
def clearance():   # roda diputar tiap 15 derajat: jarak ke lantai & potongan dengan alas (poros di dalam bantalan tidak dihitung)
    from mathutils.bvhtree import BVHTree
    b, w = [bpy.data.objects[n + '_Paint'].data for n in ('HelmBase', 'HelmWheel')]; T = BVHTree.FromPolygons([v.co for v in b.vertices], [p.vertices for p in b.polygons]); c = V((0, -HUB.z, HUB.y)); low = 9; hit = 0; near = 9
    F = [p.vertices for p in w.polygons if max(math.hypot(w.vertices[i].co.x, w.vertices[i].co.z - HUB.y) for i in p.vertices) > .2]
    for a in range(0, 360, 15):
        R = Matrix.Rotation(math.radians(a), 3, 'Y'); q = [R @ (v.co - c) + c for v in w.vertices]; low = min(low, min(p.z for p in q)); hit += len(BVHTree.FromPolygons(q, F).overlap(T)); near = min(near, min(T.find_nearest(q[i])[3] for f in F for i in f))
    print(f'PUTARAN terendah y={low:.2f} | menembus alas {hit} | jarak terdekat ke alas {near:.2f}')
def preview(name): clearance(); six('helm', 'Helm', ((3.6, 4.9, 12), (0, 2.95, .4), 66), extra=[('dekat', (2.6, 4.6, 4.6), (.4, 3.4, .8), 45), ('blk', (-3.5, 5, -5), (0, 2.6, .3), 45)])
