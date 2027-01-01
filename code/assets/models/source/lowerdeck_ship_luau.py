# Menulis generators/LowerDeckShips.luau & LowerDeckSets.luau (perakit di Studio) dari ukuran lowerdeck_ship_shape.py + pusat mesh di *.json,
# jadi rumus lambung tidak disalin ke Luau. Juga mencetak letak bagian lambung & meriam untuk ShipsConfig.
#   python lowerdeck_ship_luau.py            menulis ulang kedua generator dari ../<Kapal>Kit.json (hasil ekspor; salin json-nya dari folder kerja)
#   HULL=5 python lowerdeck_ship_luau.py one   satu kapal ke layar; letak Sections & Cannons ke stderr
import sys, os, json, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); GEN = f'{HERE}/../../generators'
n = lambda v: f'{v:.3f}'.rstrip('0').rstrip('.').replace('-0', '0') if abs(v) < 5e-4 else f'{v:.3f}'.rstrip('0').rstrip('.')
vec = lambda p: f'Vector3.new({", ".join(n(q) for q in p)})'
def ship():   # dijalankan sekali per lambung (HULL=3|4|5)
    from lowerdeck_ship_shape import HULL, ID, W, BOW, STERN, DECK, FLOOR, CEIL, ROOF, ROOM, HATCH, STAIR, TOP, MASTS, HELM, CANNONS, CANNON_X, BARRELS, LADDER, FIG, GUNGAP, WALL, RAIL, Z0, S, INN, HB, FORE, skin, lift, wall, main, keel, lean, hollow, ends, floor, railtop, FY as fy, FZ as ze
    import lowerdeck_hold_plan as P
    C = []; cabin = TOP['cabin']; R, H, T = ROOM, HATCH, STAIR; q = (W / 10.5) ** .7
    def slab(name, x0, x1, y0, y1, z0, z1): C.append((name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), 0, 0, ''))
    def panel(name, a, b, c, d, t):   # papan miring: muka dalamnya lewat a (awal bawah), b (akhir bawah), c (akhir atas), d (awal atas); tebal t ke luar
        sub = lambda p, q: [u - v for u, v in zip(p, q)]; add = lambda *q: [sum(v) for v in zip(*q)]; dot = lambda p, q: sum(u * v for u, v in zip(p, q)); mul = lambda p, k: [u * k for u in p]; unit = lambda p: mul(p, 1 / math.sqrt(dot(p, p)))
        cross = lambda p, q: [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]]; m = mul(add(a, b, c, d), .25); z = mul(sub(add(b, c), add(a, d)), .5); y = mul(sub(add(c, d), add(a, b)), .5); L = math.sqrt(dot(z, z)); z = unit(z); y = sub(y, mul(z, dot(y, z))); h = math.sqrt(dot(y, y)); y = unit(y); x = cross(y, z)
        o = 1 if dot(x, sub(m, [0, m[1] + 1e-4, (ROOM['z0'] + ROOM['z1']) / 2])) > 0 else -1; deg = math.degrees; C.append((name, add(m, mul(x, o * t / 2)), (t, h + .3, L + .3), deg(math.atan2(z[0], z[2])), deg(math.asin(-max(-1, min(1, z[1])))), '', deg(math.atan2(x[1], y[1]))))
    def plank(name, a, b, y0, y1, t=.7): dx, dz = b[0] - a[0], b[2] - a[2]; C.append((name, ((a[0] + b[0]) / 2, (y0 + y1) / 2, (a[2] + b[2]) / 2), (t, y1 - y0, math.hypot(dx, dz) + .3), math.degrees(math.atan2(dx, dz)), 0, ''))
    guns = [e for z in CANNONS for e in (z - GUNGAP, z + GUNGAP)]; Z = [BOW + e for e in (.3, 1.3, 2.6, 4.2, 6.2, 8.6, 11.2, 14, 17)] + guns + [-14, 5, H['z0'], H['z1'], Z0, STERN, (Z0 + STERN) / 2, (Z0 + 3 * STERN) / 4, (3 * Z0 + STERN) / 4]
    Z = sorted(Z); fixed = {-14, 5, H['z0'], H['z1'], Z0, STERN, *guns}; keep = []
    for z in Z:
        if keep and z - keep[-1] < .9:
            if z not in fixed: continue
            if keep[-1] not in fixed: keep.pop()
        keep.append(z)
    for a, b in zip(keep, keep[1:]):
        wide = (skin(a, DECK)[0] + skin(b, DECK)[0]) / 2; m = (a + b) / 2; hole = H['x'] if H['z0'] < m < H['z1'] else 0   # geladak = lempeng; di bawahnya ruangan, sampai kedua ujung lambung
        for s in (-1, 1) if hole else (0,): slab('Collider_Hull', *(sorted((s * hole, s * wide)) if s else (-wide, wide)), CEIL, DECK, lean(a, DECK), lean(b, DECK))
        for s in (-1, 1):
            f = lambda p, d=.3: (s * (p[0] - d), p[1], p[2])
            if b <= Z0: plank('Collider_Rail', f(skin(a, main(a))), f(skin(b, main(b))), DECK - .5, DECK + 5.2 if any(abs(m - z) < GUNGAP for z in CANNONS) else (railtop(a) + railtop(b)) / 2)
            else:
                if cabin: plank('Collider_Cabin', f(wall(a, DECK + 4)), f(wall(b, DECK + 4)), DECK - .5, ROOF - .7)
                plank('Collider_Rail', f(wall(a, ROOF), .15), f(wall(b, ROOF), .15), ROOF - .5, ROOF + RAIL)
        if a >= Z0: r = (wall(a, ROOF)[0] + wall(b, ROOF)[0]) / 2; slab('Collider_Roof', -r, r, ROOF - .7 if cabin else DECK, ROOF, Z0 - .5 if a == Z0 else lean(a, ROOF), lean(b, ROOF))
    if FORE:   # geladak depan naik: isinya padat, pagar di tepinya, dua tangga pendek di luar tengah
        w = lambda z: skin(z, fy)[0] - .3; nz = [BOW + .6, BOW + 2, BOW + 4, BOW + 7, BOW + 11, FORE['z1']]
        for a, b in zip(nz, nz[1:]): q_ = (w(a) + w(b)) / 2; slab('Collider_Hull', -q_, q_, DECK, fy, lean(a, fy), lean(b, fy))
        slab('Collider_Rail', -FORE['x0'] + .2, FORE['x0'] - .2, fy, fy + RAIL, ze - .5, ze - .1)
        for s in (-1, 1): slab('Collider_Rail', *sorted((s * (FORE['x1'] + .2), s * w(FORE['z1']))), fy, fy + RAIL, ze - .5, ze - .1); C.append(('Collider_Stairs', (s * (FORE['x0'] + FORE['x1']) / 2, DECK + FORE['h'] / 2, ze + (FORE['d'] + .6) / 2), (FORE['x1'] - FORE['x0'], FORE['h'], FORE['d'] + .6), 180, 0, 'WedgePart'))
    hold(P, C, slab, panel)
    zf, zr = Z0 - .5, lean(STERN, ROOF); xr = wall(STERN, ROOF)[0]
    slab('Collider_Rail', -xr, xr, ROOF - .5, ROOF + RAIL, zr - .5, zr); slab('Collider_Rail', -T['x0'], T['x0'], ROOF - .5, ROOF + RAIL, zf - .1, zf + .4)
    if cabin:
        d, h = 3., 6.4; x = wall(Z0, DECK + 4)[0]; back = lean(STERN, DECK + 4); top = ROOF - .7; xb = wall(STERN, DECK + 4)[0]; slab('Collider_Cabin', -xb, xb, DECK - .5, top, back - .7, back)
        for s in (-1, 1): slab('Collider_Cabin', *sorted((s * d, s * x)), DECK - .5, top, Z0, Z0 + .5)
        slab('Collider_Cabin', -d, d, DECK + h, top, Z0, Z0 + .5); zc = Z0 + 9.2; kc = W / 15.5; slab('Collider_Furniture', -6.2 * kc - 2.1, -6.2 * kc + 2.1, DECK, DECK + 2.73, zc - 3.1, zc + 3.1); slab('Collider_Furniture', 9.2 * kc - 1.8, 9.2 * kc + 1.8, DECK, DECK + 1.87, zc - 3.7, zc + 3.7)
    rise, run = ROOF - DECK, zf - .3 - T['z0'] + .3; pitch = -math.degrees(math.atan2(rise, run)); L = math.hypot(rise, run); mid = T['z0'] + run / 2
    for s in (-1, 1):   # tangga luar & pagar tangannya; bagian bawah tanpa pagar supaya mudah dinaiki dari samping
        C.append(('Collider_Stairs', (s * (T['x0'] + T['x1']) / 2, DECK + rise / 2, mid), (T['x1'] - T['x0'], rise, run), 0, 0, 'WedgePart'))
        for x, o in ((T['x0'], .25), (T['x1'], 0)): e = (1 + o) / 2; C.append(('Collider_Rail', (s * x, DECK + rise * e + RAIL - .5, T['z0'] + run * e), (.4, 1, L * (1 - o)), 0, pitch, ''))
    # palka: tangga turun = papan miring (kolongnya tetap kosong), pagar tiga sisi
    x, a, b = H['x'], H['z0'], H['z1']; rise, run = DECK - FLOOR, b - P.FOOT; t = math.atan2(rise, run); C.append(('Collider_Stairs', (0, (DECK + FLOOR) / 2 - .3 * math.cos(t), (P.FOOT + b) / 2 + .3 * math.sin(t)), (2 * x - .4, .6, math.hypot(rise, run)), 0, -math.degrees(t), ''))
    for s in (-1, 1): slab('Collider_Rail', *sorted((s * (x + .1), s * (x + .6))), DECK, DECK + 2.65, a - .7, b - 1)   # berhenti 1 stud sebelum ujung: kru AI bisa membelok antara pagar & tiang
    slab('Collider_Rail', -x - .1, x + .1, DECK, DECK + 2.5, a - .7, a - .2)
    for mz, mt in MASTS: C.append(('Collider_Mast', (0, DECK + 15, mz), (30, 2 * q, 2 * q), 0, 0, 'Cylinder'))
    C.append(('Collider_Helm', (0, ROOF + 1.75, HELM + .1), (1.4, 3.5, 1), 0, 0, '')); z = LADDER + 1.1; C.append(('Ladder', (-skin(z, DECK)[0] - .2, 1.2, z), (2, 10, 2), 0, 0, 'TrussPart'))
    kit = json.load(open(f'{HERE}/../{ID}Kit.json')); y = DECK - .65 - HB / 2 + lift(STERN)
    lamps = [(f'HoldLight{i + 1}', (x, y_, z), (15 if z < P.F0 or z > P.F1 else 18) + (HULL - 3), s_) for i, (x, y_, z, s_) in enumerate(P.LAMPS)] + ([('CabinLight', (0, ROOF - 2.1, Z0 + 9.4), 20)] if cabin else []) + [('SternLight', (0, ROOF + RAIL + 1.65, zr), 18)]
    spots = [(4.8, -4), (-4.8, -4), (4.8, -12), (-4.8, -12)] if HULL == 3 else [(6, -5), (-6, -5), (6, -14), (-6, -14)] if HULL == 4 else [(7, -3), (-7, -3), (7, -13), (-7, -13), (3.5, -18.5), (-3.5, -18.5)]
    o = [f'\t{ID} = {{', '\t\tCenters = {'] + [f'\t\t\t{k} = {vec(v["center"])},' for k, v in kit.items()] + ['\t\t},']
    o += [f'\t\tHullSize = {vec((2 * W, 5, STERN - BOW - 0.5))},', f'\t\tDeck = {n(DECK)},', f'\t\tBowProbe = {vec((0, 0, lean(BOW, 0) - .3))},', f'\t\tPush = {vec((W + .5, 3, 0))},', f'\t\tHelm = {vec((0, ROOF, HELM))},', f'\t\tSail = {vec((0, DECK, MASTS[0][0]))},', f'\t\tFigurehead = {vec(FIG)},', f'\t\tNameplate = {vec((0, y, lean(STERN, y) + .4))},']
    tops = (FLOOR, P.PLAT, -2, 0, 2, CEIL); span = R['z1'] - R['z0']; wd = lambda z: max(hollow(z, y_) for y_ in tops); ts = (0, .02, .06, .12, .2, .3, .42, .55, .68, .8, .9, .96, 1)   # setengah lebar palka, maks 20 titik (NumberSequence)
    ga, gb = ends(-.6); gz = [ga - .25] + [ga + (P.F0 - ga) * f for f in (.05, .16, .34, .6)] + [P.F0 + (P.F1 - P.F0) * i / 4 for i in range(5)] + [P.F1 + (gb - P.F1) * f for f in (.4, .75, .93)] + [gb + .2]; gw = lambda z: hollow(min(max(z, ga), gb), -.6) + .57
    rz = [R['z0'] + .05] + [R['z0'] + span * f for f in (.015, .04, .08, .13, .2, .28, .38, .5, .62, .74, .85, .93, .97)] + [R['z1'] - .05]; rim = [(hollow(z, CEIL) + .05, CEIL + .26, z) for z in rz]   # sisi kanan; perakit mencerminkannya
    o += [f'\t\tHold = {{ Low = {vec((-R["x"], FLOOR, R["z0"]))}, High = {vec((R["x"], CEIL, R["z1"]))}, Rise = {n(P.UP)}, FlatFrom = {n(P.F0)}, FlatTo = {n(P.F1)} }},', '\t\t-- { letak 0..1 dari haluan ke buritan, setengah lebar }', '\t\tHalfWidths = {'] + [f'\t\t\t{{ {n(f)}, {n(wd(R["z0"] + span * f))} }},' for f in ts] + ['\t\t},', '\t\t-- { setengah lebar di awal & akhir, z awal, z akhir }: pelat gelap di garis air, mengikuti lambung', '\t\tGloom = {'] + [f'\t\t\t{{ {n(gw(a))}, {n(gw(b))}, {n(a)}, {n(b)} }},' for a, b in zip(gz, gz[1:])] + ['\t\t},', '\t\t-- { awal, akhir }: garis temu dinding & langit-langit, ditutup bilah gelap supaya langit tidak tembus', '\t\tSeal = {'] + [f'\t\t\t{{ {vec(a)}, {vec(b)} }},' for a, b in zip(rim, rim[1:])] + ['\t\t},', '\t\tSpawns = {'] + [f'\t\t\t{vec((a, DECK + 3, b))},' for a, b in spots] + ['\t\t},', '\t\tBarrels = {'] + [f'\t\t\t{vec((a, b + 1.8, c))},' for a, b, c in BARRELS] + ['\t\t},']
    o += ['\t\tCannons = {'] + [f'\t\t\t{vec((s * CANNON_X[z], DECK, z))},' for z in CANNONS for s in (-1, 1)] + ['\t\t},', '\t\tLights = {'] + [f'\t\t\t{{ Name = "{a}", Position = {vec(p)}, Range = {g}{f", Glow = {n(e[0])}" if e else ""} }},' for a, p, g, *e in lamps] + ['\t\t},']
    o += ['\t\t-- { nama, pusat, ukuran, yaw, pitch (derajat), kelas / bentuk, roll }', '\t\tColliders = {'] + [f'\t\t\t{{ "{c[0]}", {vec(c[1])}, {vec(c[2])}, {n(c[3])}, {n(c[4])}, "{c[5]}"{f", {n(c[6])}" if len(c) > 6 else ""} }},' for c in C] + ['\t\t},', '\t},']
    cz = {3: (-20, -8, 4, 17), 4: (-26, -13, -1, 11, 23), 5: (-30, -18.5, -7, 4, 15.5, 27)}[HULL]; hy = P.HOLEY
    def hole(s, z):   # titik di dinding, normalnya ke dalam ruangan, & jarak mendatar (searah normal) ke tepi lantai
        g = lambda z, y: hollow(z, y); a, b = (g(z + .5, hy) - g(z - .5, hy)), (g(z, hy + .5) - g(z, hy - .5)); q = math.sqrt(1 + a * a + b * b); return f'Hole = {vec((s * g(z, hy), hy, round(z, 2)))}, Normal = {vec((-s / q, b / q, a / q))}, Run = {n(round((g(z, hy) - g(z, FLOOR)) / math.hypot(1, a), 2))}'
    sec = [f'{{ Center = {vec((s * round(skin(a, 1)[0], 2), 0, a))}, {hole(s, P.bay(i))} }},' for s in (-1, 1) for a, i in zip(cz, P.HOLES[s])]
    gun = [f'CFrame.new({n(s * CANNON_X[z])}, {n(DECK)}, {n(z)}) * CFrame.Angles(0, math.rad({-90 * s}), 0),' for z in CANNONS for s in (-1, 1)]
    print('\n'.join(o)); print('\n'.join([ID, *sec, *gun, f'LowerDeck = {n(FLOOR)}', f'kolider {len(C)}']), file=sys.stderr)
def hold(P, C, slab, panel):   # dek bawah sepanjang lambung: dinding miring, lantai utama, panggung di kedua ujung, undakan, tiang, dekor
    from lowerdeck_ship_shape import INN, FLOOR, CEIL, MASTS, ROOM, hollow, ends, floor, keel, skin
    F0, F1, PLAT = P.F0, P.F1, P.PLAT; W = lambda s, y, sd: P.wp(s, y, sd); mid = [F0 + (F1 - F0) * i / 8 for i in range(9)]; bow = [P.at_end(-1, f) for f in (1, .97, .9, .78, .58, .32, 0)]; aft = [P.at_end(1, f) for f in (0, .35, .62, .82, .94, 1)]; half = (PLAT + CEIL) / 2
    for zs, ys in ((mid, (FLOOR, (FLOOR + PLAT) / 2, PLAT, half, CEIL)), (bow, (PLAT, half, CEIL)), (aft, (PLAT, half, CEIL))):
        for a, b in zip(zs, zs[1:]):
            for s in (-1, 1):
                for u, v in zip(ys, ys[1:]): panel('Collider_Hull', W(a, u, s), W(b, u, s), W(b, v, s), W(a, v, s), INN)
    e = ROOM['z1']
    for u, v in zip((PLAT, half), (half, CEIL)): panel('Collider_Hull', W(e, u, -1), W(e, u, 1), W(e, v, 1), W(e, v, -1), INN)   # papan buritan
    def low(y, a, b, k):   # lantai + penahan kaki tak terlihat di tepinya (Collider_Bilge): dinding miring tidak bisa dipanjat
        zs = [a + (b - a) * i / k for i in range(k + 1)]; x = lambda z: hollow(min(max(z, ends(y)[0]), ends(y)[1] - .001), y)
        for p, q in zip(zs, zs[1:]):
            w = max((x(p) + x(q)) / 2 + .3, x(p) - .35, x(q) - .35); slab('Collider_Hull', -w, w, y - .8, y, p, q)
        zs = [a + (b - a) * i / math.ceil(k / 2) for i in range(math.ceil(k / 2) + 1)]
        for p, q in zip(zs, zs[1:]):
            for s in (-1, 1): X = [s * (x(z) + .7) for z in (p, q)]; panel('Collider_Bilge', (X[0], y, p), (X[1], y, q), (X[1], CEIL, q), (X[0], CEIL, p), .5)
    low(FLOOR, F0, F1, 14); low(PLAT, ends(PLAT)[0], F0, 7); low(PLAT, F1, ends(PLAT)[1], 6)
    for z, d, x in P.STAIRS:
        w = hollow(z, PLAT) + .3; lo = hollow(z, FLOOR) + .3; ys = [FLOOR + (PLAT - FLOOR) * i / 4 for i in range(5)]; [slab('Collider_Hull', -hollow(z, v) - .25, hollow(z, v) + .25, u, v - (.3 if v == ys[-1] else 0), *sorted((z, z - d * .6))) for u, v in zip(ys, ys[1:])]
        for s in (-1, 1): slab('Collider_Bilge', *sorted((s * (lo + .4), s * (w + .4))), PLAT, CEIL, *sorted((z, z + d * .5)))   # di samping undakan tidak ada lantai: jangan jatuh ke sela dinding miring
        run = (P.NS + 1) * P.TREAD; C.append(('Collider_Stairs', (0, (FLOOR + PLAT) / 2, z + d * run / 2), (2 * x, P.UP, run), 180 if d > 0 else 0, 0, 'WedgePart'))
    for mz, _ in MASTS: y = floor(mz); C.append(('Collider_Mast', (0, (y + CEIL) / 2, mz), (CEIL - y, 2 * P.TRUNK, 2 * P.TRUNK), 0, 0, 'Cylinder'))
    for _, (x, y, z), (w, h, d) in P.FURNITURE: slab('Collider_Furniture', x - w / 2, x + w / 2, y, y + h, z - d / 2, z + d / 2)
if 'one' in sys.argv: ship(); sys.exit()
def fill(path, data):
    t = open(path, encoding='utf8').read(); i, j = t.index('-- <DATA>'), t.index('-- </DATA>'); t = t[:i] + '-- <DATA> (ditulis source/lowerdeck_ship_luau.py, jangan diubah tangan)\n' + data + t[j:]; open(path, 'w', encoding='utf8', newline='\n').write(t)
S = [subprocess.run([sys.executable, __file__, 'one'], env={**os.environ, 'HULL': h}, capture_output=True, text=True) for h in '345']
for r in S: print(r.stderr); r.check_returncode()
fill(f'{GEN}/LowerDeckShips.luau', 'local SHIPS = {\n' + ''.join(r.stdout for r in S) + '}\n')
sets = 'local CENTERS = {\n'
for s in ('ironbound', 'navalbrass', 'gilded', 'marlin', 'turtle', 'ram', 'shark', 'eagle', 'lion'):
    d = json.load(open(f'{HERE}/../LowerDeckSet_{s}.json')); sets += f'\t{s} = {{\n' + ''.join(f'\t\t{k} = {vec(v["center"])},\n' for k, v in d.items()) + '\t},\n'
fill(f'{GEN}/LowerDeckSets.luau', sets + '}\n')
