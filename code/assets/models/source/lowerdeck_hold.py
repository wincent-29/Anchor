# Interior dek bawah kapal pemain (Tradewind, Sovereign, kapal ke-5, 6, 7), sepanjang lambung: lantai utama + panggung di kedua ujung, dinding, gading,
# tiang, lentera, tangga, dekor. Dipanggil lowerdeck_ship.py, yang mengisi modul ini dengan kit & fungsi gambarnya (planked, rail, quad, ...).
# Letak semuanya: lowerdeck_hold_plan.py. Kaca lentera TIDAK digambar: di Studio = Part Neon "HoldGlow" (LowerDeckShips.luau), supaya menyala.
import lowerdeck_hold_plan as P_
# pita ShipTrim: 1 = SAIL_A, 2 = SAIL_B (kain)
def tube(k, pts, rs, band, g='ShipTrim', n=11):   # gulungan kain: pusat + jari-jari tiap ruas, ujungnya ditutup
    pts = [V(p) for p in pts]; rings = []; L = 0
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); a = d.cross(V((0, 1, 0))).normalized(); b = d.cross(a); L += (p - pts[i - 1]).length if i else 0
        rings.append((p, [p + (a * math.cos(2 * math.pi * q / n) + b * math.sin(2 * math.pi * q / n)) * rs[i] for q in range(n)], L))
    for (c0, A, u0), (c1, B, u1) in zip(rings, rings[1:]):
        for q in range(n): j = (q + 1) % n; k.face(g, [A[q], A[j], B[j], B[q]], [k.uv(g, u0, q / n, band), k.uv(g, u0, (q + 1) / n, band), k.uv(g, u1, (q + 1) / n, band), k.uv(g, u1, q / n, band)], (A[q] + A[j]) / 2 - c0, True)
    for (c, A, _), d in ((rings[0], pts[0] - pts[1]), (rings[-1], pts[-1] - pts[-2])): k.face(g, A, [k.uv(g, .6 * math.cos(2 * math.pi * q / n), .5 + .4 * math.sin(2 * math.pi * q / n), band) for q in range(n)], d)
def ring_rope(k, c, a, b, r, t=.17, n=12): c, a, b = V(c), V(a), V(b); k.rope([c + (a * math.cos(2 * math.pi * i / n) + b * math.sin(2 * math.pi * i / n)) * r for i in range(n + 1)], t, 5)
def coil(k, x, y, z, r=1.0, n=3): [ring_rope(k, (x, y + .16 + i * .3, z), (1, 0, 0), (0, 0, 1), r - .07 * (i % 2)) for i in range(n)]
def sack(k, x, y, z, s=1., band=2): k.lathe((x, y, z), [(0, 0), (.62 * s, 0), (.84 * s, .3 * s), (.8 * s, .8 * s), (.5 * s, 1.2 * s), (.2 * s, 1.34 * s), (.34 * s, 1.58 * s), (0, 1.5 * s)], 9, band, 'ShipTrim')
def gear(k, kind, s, i):   # dekor yang menempel di dinding petak i
    z = P_.bay(i); h = P_.BAY / 2 - .25; CEIL = min(globals()['CEIL'], FLOOR + 10.2); X = lambda y, d=0., e=0.: s * (min(hollow(z + e - h * .6, y), hollow(z + e + h * .6, y)) - d); y = FLOOR
    if kind == 'hammock':   # tempat tidur gantung, dilipat & digantung di antara dua gading
        q = CEIL - 2.6; f = lambda t: V((X(q, 1.1 + .25 * (1 - t * t)), q - .75 * (1 - t * t), z + t * h * .8)); tube(k, [f(t) for t in (-1, -.82, -.5, 0, .5, .82, 1)], [.14, .3, .46, .52, .46, .3, .14], SAIL_A)
        for t in (-1, 1): k.rope([f(t), (s * (hollow(z + t * P_.BAY / 2, q + .9) - .3), q + .9, z + t * P_.BAY / 2)], .1, 5)
        for t in (-.55, 0, .55): c = f(t); ring_rope(k, c, (1, 0, 0), (0, 1, 0), .55 if t == 0 else .5, .09, 9)
    elif kind in ('tools', 'pegs'):   # papan gantungan
        q = CEIL - 2.1; x = X(q, .28); k.box((x, q, z), (0, 0, 1), (0, 1, 0), 2 * h * .84, .7, .4, 4, ch=.05); o = lambda y_, z_: V((x - s * .42, y_, z + z_))
        if kind == 'pegs':
            for d, r in ((-.9, .78), (.95, .66)):
                k.beam((x - s * .1, q, z + d), (x - s * .85, q + .1, z + d), .2, .2, 5)
                for e in (0, .3): ring_rope(k, (x - s * (.4 + e), q - r + .1 - e * .3, z + d), (0, 0, 1), (0, 1, 0), r, .15)
        else:
            k.beam(o(q + .15, -1.3), o(q - 1.75, -1.3), .2, .2, 3, w=(0, 0, 1)); k.box(o(q - 1.75, -1.3), (0, 0, 1), (1, 0, 0), 1.15, .55, .6, 5, ch=.06)   # palu kayu
            a, b = o(q - 1.95, -.35), o(q - .1, .05); k.box((a + b) / 2, b - a, (0, 0, 1), 1.7, .7, .08, ST_IRON, I, ch=.02, taper=.7); k.box(o(q - .05, .1), (0, 1, 0), (0, 0, 1), .6, .8, .26, 5, ch=.06)   # gergaji
            ring_rope(k, (x - s * .45, q - .5, z + 1.25), (0, 0, 1), (0, 1, 0), .6, .15); k.beam((x - s * .1, q + .05, z + 1.25), (x - s * .75, q + .12, z + 1.25), .2, .2, 5)
    elif kind == 'sailroll':   # gulungan layar cadangan di dua penyangga
        q = FLOOR + 4.4
        for t in (-.6, .6): w = z + t * h; xw = hollow(w, q - .7); k.beam((s * (xw + .2), q - .7, w), (s * (xw - 1.75), q - .7, w), .42, .42, 5, w=(0, 1, 0)); k.beam((s * (xw - 1.42), q - .6, w), (s * (xw - 1.42), q + .25, w), .34, .3, 5, w=(0, 0, 1)); k.beam((s * (hollow(w, q - 2.2) + .1), q - 2.2, w), (s * (xw - 1.1), q - .8, w), .34, .34, 5)
        c = X(q, .78); tube(k, [(c, q + .12, z + t * h * .97) for t in (-1, -.97, 0, .97, 1)], [.5, .6, .64, .6, .5], SAIL_B); [ring_rope(k, (c, q + .12, z + t * h), (1, 0, 0), (0, 1, 0), .68, .1, 9) for t in (-.3, .3)]
    elif kind == 'shelf':   # rak papan: karung & peti kecil
        q = FLOOR + 3.3; xw = X(q); k.box((xw - s * .8, q, z), (0, 0, 1), (1, 0, 0), 2 * h * .9, 1.9, .3, 4, ch=.05); k.box((xw - s * 1.72, q + .35, z), (0, 0, 1), (0, 1, 0), 2 * h * .9 + .26, .4, .22, 5, ch=.04)
        for t in (-.7, .7): w = z + t * h; k.beam((s * (hollow(w, q - 1.7) + .1), q - 1.7, w), (s * (hollow(w, q) - 1.35), q - .1, w), .34, .34, 5)
        x = xw - s * .72; sack(k, x, q + .15, z - h * .5, .78); sack(k, x, q + .15, z + .05, .7, SAIL_A); crate(k, x - s * .05, q + .31, z + h * .44, 1.0)
def furniture(k, kind, c, size):
    (x, y, z), (w, h, d) = c, size; s = 1 if x > 0 else -1
    if kind == 'balls':   # rak peluru meriam
        k.box((x, y + .32, z), (0, 0, 1), (1, 0, 0), d, w, .6, 4, ch=.06)
        for e in (-1, 1): k.box((x + e * (w / 2 + .02), y + .66, z), (0, 0, 1), (0, 1, 0), d + .16, .46, .26, 5, ch=.05)
        for i in range(4): k.lathe((x, y + .62, z + (i - 1.5) * .96), [(0, -.02), (.3, .05), (.46, .3), (.46, .52), (.3, .78), (0, .86)], 9, ST_IRON, 'ShipTrim')
    elif kind.startswith('crates'):
        crate(k, x, y + .22, z, 2.2)
        if kind == 'crates2': n = {g: len(f) for g, f in k.f.items()}; crate(k, 0, 0, 0, 1.6); M = Matrix.Rotation(.3, 3, 'Y'); [f.__setitem__(slice(n[g], None), [([M @ p + V((x + s * .1, y + 2.9, z)) for p in pts], uv, sm) for pts, uv, sm in f[n[g]:]]) for g, f in k.f.items()]
    elif kind == 'sacks': [sack(k, x + s * a, y, z + b, q, t) for a, b, q, t in ((.05, -1.1, 1.0, SAIL_B), (.1, 1.12, .92, SAIL_A), (-.05, .08, .78, SAIL_B))]
    elif kind == 'chest':
        k.box((x, y + .72, z), (1, 0, 0), (0, 0, 1), w - .2, d - .1, 1.3, 1, ch=.07); q = [(z + (d / 2) * math.cos(t), y + 1.36 + .62 * math.sin(t)) for t in [math.pi * i / 6 for i in range(7)]]; slab(k, q, x - w / 2, x + w / 2, 2)
        for e in (-1, 0, 1): a = x + e * 1.05; m = .17 if e else .24; slab(k, [(z + (p - z) * (1 + .24 / d), y + 1.22 + (r - y - 1.36) * 1.42) for p, r in q], a - m, a + m, ST_IRON, 'ShipTrim', .3); k.box((a, y + .72, z), (0, 1, 0), (1, 0, 0), 1.1, 2 * m - .24, d + .14, ST_IRON, 'ShipTrim', ch=.03)
        k.box((x, y + 1.32, z + (-1 if z > 0 else 1) * (d / 2 + .12)), (0, 1, 0), (1, 0, 0), .6, .5, .3, ST_IRON, 'ShipTrim', ch=.05)
    elif kind == 'table':   # meja kecil, peta, & bangku
        k.box((x, y + h - .16, z), (0, 0, 1), (1, 0, 0), d, w, .32, 4, ch=.06); [k.box((x + a * (w / 2 - .35), y + (h - .3) / 2, z + b * (d / 2 - .4)), (0, 1, 0), (1, 0, 0), h - .3, .38, .38, 5, ch=.05) for a in (-1, 1) for b in (-1, 1)]
        k.box((x, y + .7, z), (0, 0, 1), (0, 1, 0), d - 1.0, .34, .26, 6, ch=.04); k.box((x - s * .05, y + h + .1, z - .35), (0, 0, 1), (1, 0, 0), 1.9, 1.4, .2, SAIL_A, 'ShipTrim', ch=.03); k.lathe((x + s * .5, y + h - .04, z + 1.25), [(0, 0), (.34, 0), (.34, .1), (.16, .14), (.16, .62), (0, .66)], 8, SAIL_A, 'ShipTrim')
def lower_deck(k):   # sengaja lapang (user): lantai tengah kosong, isinya menempel di dinding
    F0, F1, PLAT = P_.F0, P_.F1, P_.PLAT; Za, Zb = R['z0'], R['z1']; hole = (H['x'], H['z0'], H['z1']); nc = {3: 5, 4: 6, 5: 7, 6: 8, 7: 9}[HULL]; W_ = lambda s, y, sd, gap=0.: V(P_.wp(s, y, sd, gap)); ce = lambda z: hollow(z, CEIL)
    edge = lambda y: lambda z: hollow(z, y) + (.16 if hollow(z, y) > .01 else 0); fl, pl = edge(FLOOR), edge(PLAT); pa, pb = ends(PLAT)   # lantai menyelip sedikit ke balik dinding supaya tidak ada celah
    planked(k, fl, F0, F1, MID, FLOOR, columns(fl(MID) * .999, H['x'], 3, nc - 1))
    if HATCH2:   # dua lubang: langit-langit disambung di antara keduanya
        h2 = HATCH2; zm = P_.RIBS[10]; planked(k, ce, Za, zm, MID, CEIL, columns(ce(MID) * .999, H['x'], 3, nc), under=CEIL, hole=hole, top=False); planked(k, ce, zm, Zb - .001, zm, CEIL, columns(ce(zm) * .999, h2['x'], 2, nc), under=CEIL, hole=(h2['x'], h2['z0'], h2['z1']), top=False)
    else: planked(k, ce, Za, Zb - .001, MID, CEIL, columns(ce(MID) * .999, H['x'], 3, nc), under=CEIL, hole=hole, top=False)
    planked(k, pl, pa, F0, F0, PLAT, columns(pl(F0) * .999, 1.6, 2, 4 if HULL == 3 else 5)); planked(k, pl, F1, pb - .001, F1, PLAT, columns(pl(F1) * .999, 1.6, 2, 4 if HULL == 3 else 5))
    # dinding papan mengikuti lengkung lambung; di panggung ikut condong sampai menutup di linggi haluan & papan buritan
    m = lambda a, b, n: [a + (b - a) * i / n for i in range(n + 1)]; low = m(FLOOR, PLAT, 2); up = m(PLAT, CEIL, round((CEIL - PLAT) / 1.75)); main = m(F0, F1, round((F1 - F0) / 2.4)); tip = (1, .992, .97, .93, .87, .78, .67, .54, .4, .26, .13, 0)
    bow = [P_.at_end(-1, f) for f in tip]; aft = [P_.at_end(1, f) for f in tip[::-1]]; zs = bow[:-1] + main + aft[1:]
    for j, (a, b) in enumerate(zip(low + up[1:], (low + up[1:])[1:])):
        for p, q in zip(zs, zs[1:]):
            if b <= PLAT + .01 and not F0 - .01 <= p < q <= F1 + .01: continue
            for s in (-1, 1): quad(k, [W_(p, a, s), W_(q, a, s), W_(q, b, s), W_(p, b, s)], [e + j * 4.7 for e in (p, q, q, p)], (0, 0, 1, 1), (1, 0, 2)[j % 3], (-s, 0, 1 if q < MID else -1 if p > F1 else 0), True)
        if a >= PLAT - .01: P = [W_(Zb, a, -1), W_(Zb, a, 1), W_(Zb, b, 1), W_(Zb, b, -1)]; quad(k, P, [e.x + j * 3.1 for e in P], (0, 0, 1, 1), (2, 1, 0)[j % 3], (0, 0, -1))   # bagian dalam papan buritan
    for z, d, _ in P_.STAIRS:   # papan tegak di tepi panggung, lis tepi, & undakan lebar
        for j, (a, b) in enumerate(zip(low, low[1:])): P = [V((-hollow(z, a), a, z)), V((hollow(z, a), a, z)), V((hollow(z, b), b, z)), V((-hollow(z, b), b, z))]; quad(k, P, [e.x + j * 5.3 for e in P], (0, 0, 1, 1), 1 + j, (0, 0, d))
        e = pl(z) - .1; k.beam((-e, PLAT - .1, z + d * .25), (e, PLAT - .1, z + d * .25), .6, .44, 6, w=(0, 0, 1)); n = P_.NS
        
        for x0, x1 in [q[2:] for q in P_.STAIRS_X if q[0] == z]:
          for i in range(n): h = UP_ * (i + 1) / (n + 1); k.box(((x0 + x1) / 2, FLOOR + h / 2, z + d * P_.TREAD * (n - i - .5)), (1, 0, 0), (0, 0, 1), x1 - x0 - .16 * i, P_.TREAD + (0 if i else .0), h, 3 + i % 2, ch=.07)
    # gading melengkung & balok langit-langit: menempel di dinding, tidak memakan lantai
    gp = {6: .25, 7: .36}.get(HULL, .17)   # lambung lebar lebih landai di dasar: gading digeser ke dalam supaya sudutnya tidak menembus kulit luar
    def frame_(z, yr):
        [sweep(k, [W_(z, y, s, gp + .22 * (z > F1 + 1)) for y in yr[::max(1, len(yr) // 3)] + yr[-1:]], .98, 1.1, 6, side=(0, 0, 1)) for s in (-1, 1)]; w = P_.wz(z, CEIL); xi = next((h['x'] + .86 for h in (H, HATCH2) if h and h['z0'] - .9 < w < h['z1'] + .9), 0)
        for s in (-1, 1) if xi else (0,): k.beam((s * xi if xi else -(ce(w) - .2), CEIL - .15, w), (s * (ce(w) - .2) if xi else ce(w) - .2, CEIL - .15, w), .74, .5, 5, w=(0, 0, 1))
    for z in P_.RIBS: frame_(z, [(PLAT if z in (F0, F1) else FLOOR) + .08 + (CEIL + .4 - (PLAT if z in (F0, F1) else FLOOR)) * i / 8 for i in range(9)])
    for z in P_.ENDRIBS:
        y0 = next(PLAT + .1 * i for i in range(200) if W_(z, PLAT + .1 * i, 1).x > .75); frame_(z, [y0 - .1 + (CEIL + .4 - y0) * i / 6 for i in range(7)])
    for s in (-1, 1): sweep(k, [W_(z, CEIL - .95, s, .1) for z in bow[3:-1] + main[::2] + ([] if len(main) % 2 else [main[-1]]) + aft[1:-1]], .34, .55, 5)   # lis penahan balok, sepanjang ruangan
    if CEIL - FLOOR > 13: q = PLAT + .56 * (CEIL - PLAT); [sweep(k, [W_(z, q, s, .1) for z in bow[3:-1] + main[::2] + ([] if len(main) % 2 else [main[-1]]) + aft[1:-1]], .3, .6, 5) for s in (-1, 1)]   # palang kedua: memecah dinding yang tinggi
    ys = m(PLAT + .4, CEIL + .3, 6); sweep(k, [(0, y, ends(y)[0] + (.84 if HULL == 7 else .72)) for y in ys], 1.0 * S, 1.1, 5, side=(1, 0, 0))   # linggi dalam di ujung haluan
    for y, f in ((PLAT + .45 * (CEIL - PLAT), .8), (CEIL - 1.9, .84)): r = [V(P_.wp(P_.at_end(-1, q), y, 1, .12)) for q in (f, .9, .96, .99)]; sweep(k, r + [V((0, y, ends(y)[0] + .5))] + [V((-p.x, p.y, p.z)) for p in r[::-1]], .6, .55, 6)   # siku haluan
    for y, h in ((CEIL - 1.9, .7), (PLAT + .42 * (CEIL - PLAT), .6)): x = hollow(ends(y)[1], y) - .1; k.beam((-x, y, ends(y)[1] - .12), (x, y, ends(y)[1] - .12), h, .5, 6, w=(0, 1, 0))   # balok melintang papan buritan
    for s in (-1, 1): sweep(k, [W_(Zb, y, s, .2) - V((0, 0, .2)) for y in m(PLAT + .1, CEIL + .3, 6)], .6, .6, 6, side=(0, 0, 1))
    for mz, _ in MASTS:   # tiang menembus ruangan
        y = floor(mz); r = P_.TRUNK; k.lathe((0, 0, mz), [(r, y - .1), (r, CEIL + .1)], 12, 1, WO, True, True); k.lathe((0, 0, mz), [(r + .28, y - .1), (r + .28, y + .45), (r + .1, y + .62), (r - .1, y + .62)], 12, 5, WO, False, True); [k.lathe((0, q, mz), [(r - .1, 0), (r + .13, .03), (r + .13, .4), (r - .1, .43)], 12, ST_IRON, I) for q in (y + (CEIL - y) * .66,)]
    for x, y, z, s in P_.LAMPS:
        k.beam((x, CEIL - .3, z), (x, y + .8 * s, z), .14, .14, ST_IRON, I, w=(1, 0, 0)); cage(k, x, y, z, s)
    for kind, s, i in P_.WALLDECOR: gear(k, kind, s, i)
    for kind, c, size in P_.FURNITURE: furniture(k, kind, c, size)
    z = fwd({3: -28.0, 4: -36.6, 5: -42.6, 6: -46.0, 7: -49.0}[HULL]); coil(k, 0, PLAT, z, min(1.15, hollow(z, PLAT) - .25), 3)
    # lubang tangga: papan tepi, pagar tiga sisi, tangga
    for h, fl in zip((H, HATCH2), P_.FLIGHTS): flight(k, h, fl)
    for l in P_.LANDINGS: landing(k, *l)
RF, RY = {6: (.78, .33)}.get(P_.HULL, (.78, .20))   # kaki pagar tangga samping: dipilih supaya tiangnya tidak sebidang dengan papan undakan di tiap kapal
def landing(k, x, z0, z1, y0, y1, run):   # bordes kayu padat, bercabang ke tangga kiri & kanan
    zm, d, h = (z0 + z1) / 2, z1 - z0, y1 - y0; nw = max(2, round(h / 1.15)); g = h - .3
    for i in range(nw): k.box((0, y0 + g * (i + .5) / nw, zm + .02), (1, 0, 0), (0, 0, 1), 2 * x - .3, d - .5, g / nw, i % 3, ch=.05)
    for i in range(3): k.box((0, y1 - .16, z0 + d * (i + .5) / 3), (1, 0, 0), (0, 0, 1), 2 * x, d / 3, .32, 3 + i % 2, ch=.05)
    n = max(3, round(h / 1.0)); dx, dy = run / n, h / (n + 1)
    for s in (-1, 1):
        for i in range(n): t = y1 - dy * (i + 1); c = s * (x + dx * (i + .5)); k.box((c, (y0 + t - .3) / 2, zm), (0, 0, 1), (0, 1, 0), d - .8, t - .3 - y0, dx - .02, 1 + i % 2, ch=.03) if t - .3 - y0 > .15 else None; k.box((c + s * .06, t - .15, zm), (0, 0, 1), (1, 0, 0), d - .1, dx + .12, .3, 3 + i % 2, ch=.05)
        f = V((s * (x + run * RF), y0 + h * (1 - RF) + RY, z0 + .5)); rail(k, [f, (s * (x - .1), y1 + .03, z0 + .5)], 2.45, True, False)
    rail(k, [(-x + .1, y1, z0 + .5), (x - .1, y1, z0 + .5)], 2.35)
def flight(k, H, fl):
    x, a, b, f, FLOOR = H['x'], H['z0'], H['z1'], fl[1], fl[3]; ym, hh = (CEIL + DECK) / 2 - .1, DECK - CEIL + .9
    for s in (-1, 1): k.box((s * (x + .35), ym + .05, (a + b) / 2 - .4), (0, 0, 1), (1, 0, 0), b - a + .8, .9, hh, 5, ch=.06)
    k.box((0, ym - .05, a - .47), (1, 0, 0), (0, 0, 1), 2 * x - .1, .92, hh - .2, 6, ch=.06); k.box((0, (CEIL + DECK) / 2 - .1, b + .22), (1, 0, 0), (0, 0, 1), 2 * x - .06, .5, DECK - CEIL + .46, 5, ch=.06)
    yb = DECK + .3; [rail(k, [(s * (x + .35), yb, b - .1), (s * (x + .35), yb, a - .35)], 2.35) for s in (-1, 1)]; rail(k, [(-x + .1, yb, a - .35), (x - .1, yb, a - .35)], 2.2, False, False)
    n = round(DECK - FLOOR); dy, dz = (DECK - FLOOR) / (n + 1), (b - f) / n
    for i in range(n): k.box((0, FLOOR + dy * (i + 1) - .19, f + dz * (i + .5)), (1, 0, 0), (0, 0, 1), 2 * x - .72, dz + .2, .32, 3 + i % 2, ch=.06)
    for s in (-1, 1): slab(k, [(f - .3, FLOOR), (f + .9, FLOOR), (b - .06, DECK - 1.35), (b - .06, DECK - .4), (b - .9, DECK - .4), (f - .3, FLOOR + 1.0)], *sorted((s * (x - .5), s * (x - .12))), 6)
UP_ = P_.UP
