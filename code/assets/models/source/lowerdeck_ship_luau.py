# Menulis generators/LowerDeckShips.luau & LowerDeckSets.luau (perakit di Studio) dari ukuran lowerdeck_ship_shape.py + pusat mesh di *.json,
# jadi rumus lambung tidak disalin ke Luau. Juga mencetak letak bagian lambung & meriam untuk ShipsConfig.
#   python lowerdeck_ship_luau.py            menulis ulang kedua generator dari ../<Kapal>Kit.json (hasil ekspor; salin json-nya dari folder kerja)
#   HULL=5 python lowerdeck_ship_luau.py one   satu kapal ke layar; letak Sections & Cannons ke stderr
import sys, os, json, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); GEN = f'{HERE}/../../generators'
n = lambda v: f'{v:.3f}'.rstrip('0').rstrip('.').replace('-0', '0') if abs(v) < 5e-4 else f'{v:.3f}'.rstrip('0').rstrip('.')
vec = lambda p: f'Vector3.new({", ".join(n(q) for q in p)})'
def BUNKS(L):   # ranjang susun kabin depan kapal ke-7: (x pusat, z pusat)
    return [(s * x, z) for s in (-1, 1) for x, z in ((12.54, -40.41), (9.4, -46.11))]   # sama dengan lowerdeck_ship.py
def CAPTAIN(L):   # perabot kamar kapten: x0, x1, y0, y1, z0, z1 (ranjang, meja)
    a, c = L.POOP['z0'] + .8, L.lean(L.STERN, L.ROOF) - 5.6; return [(-11.7, -4.3, L.ROOF, L.ROOF + 2.1, a, a + 3.6), (-3.4, 3.4, L.ROOF, L.ROOF + 2.9, c - 1.6, c + 1.6), (-.95, .95, L.ROOF, L.ROOF + 1.8, c + 2, c + 3.8)]
def ship():   # dijalankan sekali per lambung (HULL=3..7)
    from lowerdeck_ship_shape import HULL, ID, W, BOW, STERN, DECK, FLOOR, CEIL, ROOF, ROOM, HATCH, STAIR, TOP, MASTS, HELM, CANNONS, CANNON_X, BARRELS, LADDER, FIG, GUNGAP, WALL, RAIL, Z0, S, INN, HB, FORE, skin, lift, wall, main, keel, lean, hollow, ends, floor, railtop, FY as fy, FZ as ze, TY, POOP, HATCH2, FCAB, GAL, foretop
    import lowerdeck_ship_shape as shape_
    import lowerdeck_hold_plan as P
    C = []; cabin = TOP['cabin']; R, H, T = ROOM, HATCH, STAIR; q = (W / 10.5) ** .7
    def slab(name, x0, x1, y0, y1, z0, z1): C.append((name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), 0, 0, ''))
    def panel(name, a, b, c, d, t):   # papan miring: muka dalamnya lewat a (awal bawah), b (akhir bawah), c (akhir atas), d (awal atas); tebal t ke luar
        sub = lambda p, q: [u - v for u, v in zip(p, q)]; add = lambda *q: [sum(v) for v in zip(*q)]; dot = lambda p, q: sum(u * v for u, v in zip(p, q)); mul = lambda p, k: [u * k for u in p]; unit = lambda p: mul(p, 1 / math.sqrt(dot(p, p)))
        cross = lambda p, q: [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]]; m = mul(add(a, b, c, d), .25); z = mul(sub(add(b, c), add(a, d)), .5); y = mul(sub(add(c, d), add(a, b)), .5); L = math.sqrt(dot(z, z)); z = unit(z); y = sub(y, mul(z, dot(y, z))); h = math.sqrt(dot(y, y)); y = unit(y); x = cross(y, z)
        o = 1 if dot(x, sub(m, [0, m[1] + 1e-4, (ROOM['z0'] + ROOM['z1']) / 2])) > 0 else -1; deg = math.degrees; C.append((name, add(m, mul(x, o * t / 2)), (t, h + .3, L + .3), deg(math.atan2(z[0], z[2])), deg(math.asin(-max(-1, min(1, z[1])))), '', deg(math.atan2(x[1], y[1]))))
    def plank(name, a, b, y0, y1, t=.7): dx, dz = b[0] - a[0], b[2] - a[2]; C.append((name, ((a[0] + b[0]) / 2, (y0 + y1) / 2, (a[2] + b[2]) / 2), (t, y1 - y0, math.hypot(dx, dz) + .3), math.degrees(math.atan2(dx, dz)), 0, ''))
    def nominal(z, y):   # z parameter yang condongnya jatuh di z dunia
        a, b = BOW, STERN
        for _ in range(50): m = (a + b) / 2; a, b = (m, b) if lean(m, y) < z else (a, m)
        return round(a, 4)   # dibulatkan: nilai yang sama tidak menghasilkan irisan setebal 0
    hatches = [(h['x'], nominal(h['z0'], DECK), nominal(h['z1'], DECK)) for h in (HATCH, HATCH2) if h]; PZ = POOP and POOP['z0']; hz = [q for h in hatches for q in h[1:]] + ([PZ] if POOP else []) + ([FORE['z1']] if FCAB else []) + ([*GAL['door']] if GAL else [])
    guns = [e for z in CANNONS for e in (z - GUNGAP, z + GUNGAP)]; Z = [BOW + e for e in (.3, 1.3, 2.6, 4.2, 6.2, 8.6, 11.2, 14, 17)] + guns + [-14, 5, H['z0'], H['z1'], Z0, STERN, (Z0 + STERN) / 2, (Z0 + 3 * STERN) / 4, (3 * Z0 + STERN) / 4] + hz
    Z = sorted(set(Z)); fixed = {-14, 5, H['z0'], H['z1'], Z0, STERN, *guns, *hz}; keep = []
    for z in Z:
        if keep and z - keep[-1] < .9:
            if z not in fixed: continue
            if keep[-1] not in fixed: keep.pop()
        keep.append(z)
    def handrail(x, y0, y1, z0, z1, o):   # pagar tangan tangga dari (y0, z0) ke (y1, z1); o = bagian bawah tanpa pagar
        e = (1 + o) / 2; C.append(('Collider_Rail', (x, y0 + (y1 - y0) * e + RAIL - .5, z0 + (z1 - z0) * e), (.4, 1, math.hypot(y1 - y0, z1 - z0) * (1 - o)), 0, math.degrees(math.atan2(y0 - y1, z1 - z0) if z1 > z0 else math.atan2(y1 - y0, z0 - z1)), ''))
    for a, b in zip(keep, keep[1:]):
        wide = (skin(a, DECK)[0] + skin(b, DECK)[0]) / 2; m = (a + b) / 2; hole = next((x for x, p, q_ in hatches if p < m < q_), 0)   # geladak = lempeng; di bawahnya ruangan, sampai kedua ujung lambung
        for s in (-1, 1) if hole else (0,): slab('Collider_Hull', *(sorted((s * hole, s * wide)) if s else (-wide, wide)), CEIL, DECK, lean(a, DECK), lean(b, DECK))
        for s in (-1, 1):
            f = lambda p, d=.3: (s * (p[0] - d), p[1], p[2])
            if FCAB and b <= FORE['z1']: p_ = [(lambda c: f((c[0], c[1], lean(z_, fy))))(skin(z_, main(z_))) for z_ in (a, b)]; plank('Collider_Cabin', *p_, DECK - .5, fy - .7); plank('Collider_Rail', *p_, fy - .5, (railtop(a) + railtop(b)) / 2)
            elif b <= Z0: plank('Collider_Rail', f(skin(a, main(a))), f(skin(b, main(b))), DECK - .5, DECK + 5.2 if any(abs(m - z) < GUNGAP for z in CANNONS) else (railtop(a + .01) + railtop(b)) / 2)
            else:
                if cabin: plank('Collider_Cabin', f(wall(a, DECK + 4)), f(wall(b, DECK + 4)), DECK - .5, ROOF - .7)
                up = POOP and a >= PZ; top_ = TY if up else ROOF; plank('Collider_Rail', f(wall(a, top_), .15), f(wall(b, top_), .15), top_ - .5, top_ + RAIL)
                if up and POOP['cabin']: plank('Collider_Cabin', f(wall(a, ROOF + 4)), f(wall(b, ROOF + 4)), ROOF + 6.2 if GAL and GAL['door'][0] - .01 <= a < GAL['door'][1] - .01 else ROOF - .5, TY - .7)
        if a >= Z0: r = (wall(a, ROOF)[0] + wall(b, ROOF)[0]) / 2; slab('Collider_Roof', -r, r, ROOF - .7 if cabin else DECK, ROOF, Z0 - .5 if a == Z0 else lean(a, ROOF), lean(b, ROOF))
        if POOP and a >= PZ: r = (wall(a, TY)[0] + wall(b, TY)[0]) / 2; slab('Collider_Roof', -r, r, TY - .7 if POOP['cabin'] else ROOF, TY, PZ - .5 if a == PZ else lean(a, TY), lean(b, TY))
    if FORE:   # geladak depan naik: isinya padat, pagar di tepinya, dua tangga pendek di luar tengah
        w = lambda z: skin(z, fy)[0] - .3; nz = [BOW + .6, BOW + 2, BOW + 4, BOW + 7, BOW + 11, FORE['z1']]
        for a, b in zip(nz, nz[1:]): q_ = (w(a) + w(b)) / 2; slab('Collider_Roof' if FCAB else 'Collider_Hull', -q_, q_, fy - .7 if FCAB else DECK, fy, lean(a, fy), lean(b, fy))
        slab('Collider_Rail', -FORE['x0'] + .2, FORE['x0'] - .2, fy, fy + RAIL, ze - .5, ze - .1)
        for s in (-1, 1): slab('Collider_Rail', *sorted((s * (FORE['x1'] + .2), s * w(FORE['z1']))), fy, fy + RAIL, ze - .5, ze - .1); C.append(('Collider_Stairs', (s * (FORE['x0'] + FORE['x1']) / 2, DECK + FORE['h'] / 2, ze + (FORE['d'] + .6) / 2), (FORE['x1'] - FORE['x0'], FORE['h'], FORE['d'] + .6), 180, 0, 'WedgePart'))
        if FCAB:   # kabin depan: dinding belakang berpintu, pagar tangan tangganya, ranjang susun
            x = skin(FORE['z1'], DECK + 3)[0] - .2; d, h = 2.6, 6.2; slab('Collider_Cabin', -d, d, DECK + h, fy - .7, ze - .4, ze)
            for s in (-1, 1):
                slab('Collider_Cabin', *sorted((s * d, s * x)), DECK - .5, fy - .7, ze - .4, ze)
                for e in (FORE['x0'], FORE['x1']): handrail(s * e, DECK, fy, ze + FORE['d'] + .3, ze, 0)
            for c_, z_ in BUNKS(shape_): slab('Collider_Furniture', c_ - 1.4, c_ + 1.4, DECK, DECK + 4.6, z_ - 2.5, z_ + 2.5)
    hold(P, C, slab, panel)
    zf, zr = Z0 - .5, lean(STERN, TY); xr = wall(STERN, TY)[0]
    slab('Collider_Rail', -xr, xr, TY - .5, TY + RAIL, zr - .5, zr); slab('Collider_Rail', -T['x0'], T['x0'], ROOF - .5, ROOF + RAIL, zf - .1, zf + .4)
    if cabin:
        d, h = 3., 6.4; x = wall(Z0, DECK + 4)[0]; back = lean(STERN, DECK + 4); top = ROOF - .7; xb = wall(STERN, DECK + 4)[0]; slab('Collider_Cabin', -xb, xb, DECK - .5, top, back - .7, back)
        for s in (-1, 1): slab('Collider_Cabin', *sorted((s * d, s * x)), DECK - .5, top, Z0, Z0 + .5)
        slab('Collider_Cabin', -d, d, DECK + h, top, Z0, Z0 + .5); zc = Z0 + 9.2; kc = W / 15.5; [slab('Collider_Furniture', *b_) for b_ in (((-11.5, -7.3, DECK, DECK + 2.73, 23.1, 29.3), (12.95, 15.55, DECK, DECK + 2.6, 22.7, 25.3), (13.45, 15.65, DECK, DECK + 2.2, 26.3, 28.5)) if GAL else ((-6.2 * kc - 2.1, -6.2 * kc + 2.1, DECK, DECK + 2.73, zc - 3.1, zc + 3.1), (9.2 * kc - 1.8, 9.2 * kc + 1.8, DECK, DECK + 1.87, zc - 3.7, zc + 3.7)))]
    def steps(t, y0, y1, z0, z1):   # tangga luar & pagar tangannya; bagian bawah tanpa pagar supaya mudah dinaiki dari samping
        for s in (-1, 1):
            C.append(('Collider_Stairs', (s * (t['x0'] + t['x1']) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (t['x1'] - t['x0'], y1 - y0, z1 - z0), 0, 0, 'WedgePart'))
            for x, o in ((t['x0'], .25), (t['x1'], 0)): handrail(s * x, y0, y1, z0, z1, o)
    steps(T, DECK, ROOF, T['z0'], zf)
    if POOP:
        p = POOP; pf = PZ - .5; steps(p, ROOF, TY, pf - max(p['d'], 1.12 * p['h']), pf); slab('Collider_Rail', -p['x0'], p['x0'], TY - .5, TY + RAIL, pf - .1, pf + .4); x = wall(PZ, TY)[0]
        for s in (-1, 1): slab('Collider_Rail', *sorted((s * p['x1'], s * x)), TY - .5, TY + RAIL, pf - .1, pf + .4)
        xo = wall(Z0, ROOF)[0]
        for s in (-1, 1): slab('Collider_Rail', *sorted((s * T['x1'], s * xo)), ROOF - .5, ROOF + RAIL, zf - .1, zf + .4)
        if p['cabin']:   # kamar kapten: dinding depan berpintu, dinding buritan, ranjang & meja
            d, h = 2.6, 6.; slab('Collider_Cabin', -d, d, ROOF + h, TY - .7, PZ, PZ + .5); xb = wall(STERN, ROOF + 4)[0]; zb = lean(STERN, ROOF + 4); slab('Collider_Cabin', -xb, xb, ROOF - .5, TY - .7, zb - .7, zb)
            for s in (-1, 1): slab('Collider_Cabin', *sorted((s * d, s * x)), ROOF - .5, TY - .7, PZ, PZ + .5)
            for b_ in CAPTAIN(shape_): slab('Collider_Furniture', *b_)
    if GAL:   # balkon: lantai per ruas, pagar di tepi luar & di ujung depannya
        G = shape_.gallery()
        for s in (-1, 1):
            m_ = lambda p: (s * p[0], p[1], p[2])
            for (a, b), (c, d) in zip(G, G[1:]):
                dx, dz = d[0] - b[0], d[2] - b[2]; L = math.hypot(dx, dz)
                if L < .05: continue
                plank('Collider_Rail', m_(b), m_(d), ROOF - .5, ROOF + RAIL, .5); nx, nz = dz / L, -dx / L; o = ((b[0] + d[0]) / 2 - nx * (GAL['w'] + .6) / 2, (b[2] + d[2]) / 2 - nz * (GAL['w'] + .6) / 2)
                C.append(('Collider_Hull', (s * o[0], ROOF - .3, o[1]), (GAL['w'] + .6, .6, L + .3 + (2.2 if GAL['w'] * .9 > L else 0)), s * math.degrees(math.atan2(dx, dz)), 0, ''))
            plank('Collider_Rail', m_(G[0][0]), m_(G[0][1]), ROOF - .5, ROOF + RAIL, .5)
    # palka: tangga turun = papan miring (kolongnya tetap kosong), pagar tiga sisi
    for x, ft, b, yl in P.FLIGHTS:
        a = (HATCH if b == HATCH['z1'] else HATCH2)['z0']; rise, run = DECK - yl, b - ft; t = math.atan2(rise, run); C.append(('Collider_Stairs', (0, (DECK + yl) / 2 - .3 * math.cos(t), (ft + b) / 2 + .3 * math.sin(t)), (2 * x - .4, .6, math.hypot(rise, run)), 0, -math.degrees(t), ''))
        for s in (-1, 1): slab('Collider_Rail', *sorted((s * (x + .1), s * (x + .6))), DECK, DECK + 2.65, a - .7, b - 1)   # berhenti 1 stud sebelum ujung: kru AI bisa membelok antara pagar & tiang
        slab('Collider_Rail', -x - .1, x + .1, DECK, DECK + 2.5, a - .7, a - .2)
    for x, z0, z1, y0, y1, run in P.LANDINGS:   # bordes padat & dua tangga samping; pagar hanya di sisi tiang
        slab('Collider_Landing', -x, x, y0, y1, z0, z1); slab('Collider_Rail', -x, x, y1, y1 + RAIL - .3, z0, z0 + .35); m = (z0 + z1) / 2
        for s in (-1, 1): C.append(('Collider_Stairs', (s * (x + run / 2), (y0 + y1) / 2, m), (z1 - z0, y1 - y0, run), -90 * s, 0, 'WedgePart')); C.append(('Collider_Rail', (s * (x + run * .4), y1 - (y1 - y0) * .4 + RAIL - .8, z0 + .18), (.35, 1, .8 * math.hypot(run, y1 - y0)), 90 * s, math.degrees(math.atan2(y1 - y0, run)), ''))
    for mz, mt in MASTS: C.append(('Collider_Mast', (0, DECK + 15, mz), (30, 2 * q, 2 * q), 0, 0, 'Cylinder'))
    C.append(('Collider_Helm', (0, TY + 1.75, HELM + .1), (1.4, 3.5, 1), 0, 0, '')); z = LADDER + 1.1; C.append(('Ladder', (-skin(z, DECK)[0] - .2, 6.2 - (12 + 2 * math.ceil((shape_.RAISE - 2) / 2)) / 2, z), (2, 12 + 2 * math.ceil((shape_.RAISE - 2) / 2), 2), 0, 0, 'TrussPart'))
    p_ = f'{HERE}/../{ID}Kit.json'; kit = json.load(open(p_)) if os.path.exists(p_) else {}; y = DECK - .65 - HB / 2 + lift(STERN)
    lamps = [(f'HoldLight{i + 1}', (x, y_, z), (15 if z < P.F0 or z > P.F1 else 18) + (HULL - 3), s_) for i, (x, y_, z, s_) in enumerate(P.LAMPS)] + ([('CabinLight', (0, ROOF - 2.1, Z0 + 9.4), 20)] if cabin else []) + ([('ForeCabinLight', (0, fy - 2.1, ze - 8), 18)] if FCAB else []) + ([('CaptainLight', (0, TY - 2.1, PZ + 9), 20)] if POOP and POOP['cabin'] else []) + [('SternLight', (0, TY + RAIL + 1.65, zr), 18)]
    spots = [(4.8, -4), (-4.8, -4), (4.8, -12), (-4.8, -12)] if HULL == 3 else [(6, -5), (-6, -5), (6, -14), (-6, -14)] if HULL == 4 else [(7, -3), (-7, -3), (7, -13), (-7, -13), (3.5, -18.5), (-3.5, -18.5)] if HULL == 5 else [(8, -4), (-8, -4), (8, -14), (-8, -14), (4.5, -20), (-4.5, -20)]
    o = [f'\t{ID} = {{', '\t\tCenters = {'] + [f'\t\t\t{k} = {vec(v["center"])},' for k, v in kit.items()] + ['\t\t},']
    o += [f'\t\tHullSize = {vec((2 * W, 5, STERN - BOW - 0.5))},', f'\t\tDeck = {n(DECK)},', *(['\t\tCabinGlow = 0.45, -- terang lentera kabin; kapal 3-5 memakai bawaan perakit'] if HULL > 5 else []), f'\t\tBowProbe = {vec((0, 0, lean(BOW, 0) - .3))},', f'\t\tPush = {vec((W + .5, 3, 0))},', f'\t\tHelm = {vec((0, TY, HELM))},', f'\t\tSail = {vec((0, DECK, MASTS[0][0]))},', f'\t\tFigurehead = {vec(FIG)},', f'\t\tNameplate = {vec((0, y, lean(STERN, y) + .4))},']
    tops = (FLOOR, P.PLAT, -6, -4, -2, 0, 2, CEIL); span = R['z1'] - R['z0']; wd = lambda z: max(hollow(z, y_) for y_ in tops); ts = (0, .02, .06, .12, .2, .3, .42, .55, .68, .8, .9, .96, 1)   # setengah lebar palka, maks 20 titik (NumberSequence)
    rz = [R['z0'] + .05] + [R['z0'] + span * f for f in (.015, .04, .08, .13, .2, .28, .38, .5, .62, .74, .85, .93, .97)] + [R['z1'] - .05]; rim = [(hollow(z, CEIL) + .05, CEIL + .26, z) for z in rz]   # sisi kanan; perakit mencerminkannya
    o += [f'\t\tHold = {{ Low = {vec((-R["x"], FLOOR, R["z0"]))}, High = {vec((R["x"], CEIL, R["z1"]))}, Rise = {n(P.UP)}, FlatFrom = {n(P.F0)}, FlatTo = {n(P.F1)} }},', '\t\t-- { letak 0..1 dari haluan ke buritan, setengah lebar }', '\t\tHalfWidths = {'] + [f'\t\t\t{{ {n(f)}, {n(wd(R["z0"] + span * f))} }},' for f in ts] + ['\t\t},', '\t\t-- mulut tangga: { setengah lebar, z awal, z akhir }', '\t\tHatches = { ' + ', '.join(f'{{ {n(h["x"])}, {n(h["z0"])}, {n(h["z1"])} }}' for h in (HATCH, HATCH2) if h) + ' },', '\t\t-- { awal, akhir }: garis temu dinding & langit-langit, ditutup bilah gelap supaya langit tidak tembus', '\t\tSeal = {'] + [f'\t\t\t{{ {vec(a)}, {vec(b)} }},' for a, b in zip(rim, rim[1:])] + ['\t\t},', '\t\tSpawns = {'] + [f'\t\t\t{vec((a, DECK + 3, b))},' for a, b in spots] + ['\t\t},', '\t\tBarrels = {'] + [f'\t\t\t{vec((a, b + 1.8, c))},' for a, b, c in BARRELS] + ['\t\t},']
    o += ['\t\tCannons = {'] + [f'\t\t\t{vec((s * CANNON_X[z], DECK, z))},' for z in CANNONS for s in (-1, 1)] + ['\t\t},', '\t\tLights = {'] + [f'\t\t\t{{ Name = "{a}", Position = {vec(p)}, Range = {g}{f", Glow = {n(e[0])}" if e else ""} }},' for a, p, g, *e in lamps] + ['\t\t},']
    o += ['\t\t-- { nama, pusat, ukuran, yaw, pitch (derajat), kelas / bentuk, roll }', '\t\tColliders = {'] + [f'\t\t\t{{ "{c[0]}", {vec(c[1])}, {vec(c[2])}, {n(c[3])}, {n(c[4])}, "{c[5]}"{f", {n(c[6])}" if len(c) > 6 else ""} }},' for c in C] + ['\t\t},', '\t},']
    cz = {3: (-20, -8, 4, 17), 4: (-26, -13, -1, 11, 23), 5: (-36, -23.5, -11, 2, 14.5, 27)}.get(HULL) or P.SECTION_Z; hy = P.HOLEY
    def hole(s, z):   # titik di dinding, normalnya ke dalam ruangan, & jarak mendatar (searah normal) ke tepi lantai
        g = lambda z, y: hollow(z, y); a, b = (g(z + .5, hy) - g(z - .5, hy)), (g(z, hy + .5) - g(z, hy - .5)); q = math.sqrt(1 + a * a + b * b); return f'Hole = {vec((s * g(z, hy), hy, round(z, 2)))}, Normal = {vec((-s / q, b / q, a / q))}, Run = {n(round((g(z, hy) - g(z, FLOOR)) / math.hypot(1, a), 2))}'
    sec = [f'{{ Center = {vec((s * round(skin(a, 1)[0], 2), 0, a))}, {hole(s, P.bay(i))} }},' for s in (-1, 1) for a, i in zip(cz, P.HOLES[s])]
    gun = [f'CFrame.new({n(s * CANNON_X[z])}, {n(DECK)}, {n(z)}) * CFrame.Angles(0, math.rad({-90 * s}), 0),' for z in CANNONS for s in (-1, 1)]
    print('\n'.join(o)); print('\n'.join([ID, *sec, *gun, f'LowerDeck = {n(FLOOR)}', f'kolider {len(C)}']), file=sys.stderr)
def hold(P, C, slab, panel):   # dek bawah sepanjang lambung: dinding miring, lantai utama, panggung di kedua ujung, undakan, tiang, dekor
    from lowerdeck_ship_shape import INN, FLOOR, CEIL, MASTS, ROOM, hollow, ends, floor, keel, skin
    F0, F1, PLAT = P.F0, P.F1, P.PLAT; W = lambda s, y, sd: P.wp(s, y, sd); mid = [F0 + (F1 - F0) * i / 8 for i in range(9)]; bow = [P.at_end(-1, f) for f in (1, .97, .9, .78, .58, .32, 0)]; aft = [P.at_end(1, f) for f in (0, .35, .62, .82, .94, 1)]; nh = math.ceil((CEIL - PLAT) / 3.6); up = [PLAT + (CEIL - PLAT) * i / nh for i in range(nh + 1)]
    for zs, ys in ((mid, [FLOOR, (FLOOR + PLAT) / 2] + up), (bow, up), (aft, up)):
        for a, b in zip(zs, zs[1:]):
            for s in (-1, 1):
                for u, v in zip(ys, ys[1:]): panel('Collider_Hull', W(a, u, s), W(b, u, s), W(b, v, s), W(a, v, s), INN)
    e = ROOM['z1']
    for u, v in zip(up, up[1:]): panel('Collider_Hull', W(e, u, -1), W(e, u, 1), W(e, v, 1), W(e, v, -1), INN)   # papan buritan
    zs = [ROOM['z0'] + (ROOM['z1'] - ROOM['z0']) * i / 16 for i in range(17)]   # bibir langit-langit: lambung di setinggi langit-langit lebih lebar daripada geladak, selanya ditutup
    for p, q in zip(zs, zs[1:]):
        w = max(hollow(p, CEIL), hollow(q, CEIL)) + INN * .6
        for s in (-1, 1) if w > 6 else (): slab('Collider_Hull', *sorted((s * (w - 2.4), s * w)), CEIL, CEIL + .6, p, q)
    def low(y, a, b, k):   # lantai + penahan kaki tak terlihat di tepinya (Collider_Bilge): dinding miring tidak bisa dipanjat
        zs = [a + (b - a) * i / k for i in range(k + 1)]; x = lambda z: hollow(min(max(z, ends(y)[0]), ends(y)[1] - .001), y)
        for p, q in zip(zs, zs[1:]):
            w = max((x(p) + x(q)) / 2 + .3, x(p) - .35, x(q) - .35); slab('Collider_Hull', -w, w, y - .8, y, p, q)
        zs = [a + (b - a) * i / math.ceil(k / 2) for i in range(math.ceil(k / 2) + 1)]
        for p, q in zip(zs, zs[1:]):
            for s in (-1, 1): X = [s * (x(z) + .7) for z in (p, q)]; panel('Collider_Bilge', (X[0], y, p), (X[1], y, q), (X[1], CEIL, q), (X[0], CEIL, p), .5)
    low(FLOOR, F0, F1, 14); low(PLAT, ends(PLAT)[0], F0, 12); low(PLAT, F1, ends(PLAT)[1], 6)
    for z, d in dict.fromkeys((z, d) for z, d, *_ in P.STAIRS_X):
        w = hollow(z, PLAT) + .3; lo = hollow(z, FLOOR) + .3; ys = [FLOOR + (PLAT - FLOOR) * i / 4 for i in range(5)]; [slab('Collider_Hull', -hollow(z, v) - .25, hollow(z, v) + .25, u, v - (.3 if v == ys[-1] else 0), *sorted((z, z - d * .6))) for u, v in zip(ys, ys[1:])]
        for s in (-1, 1): slab('Collider_Bilge', *sorted((s * (lo + .4), s * (w + .4))), PLAT, CEIL, *sorted((z, z + d * .5)))   # di samping undakan tidak ada lantai: jangan jatuh ke sela dinding miring
    for z, d, x0, x1 in P.STAIRS_X: run = (P.NS + 1) * P.TREAD; C.append(('Collider_Stairs', ((x0 + x1) / 2, (FLOOR + PLAT) / 2, z + d * run / 2), (x1 - x0, P.UP, run), 180 if d > 0 else 0, 0, 'WedgePart'))
    for mz, _ in MASTS: y = floor(mz); C.append(('Collider_Mast', (0, (y + CEIL) / 2, mz), (CEIL - y, 2 * P.TRUNK, 2 * P.TRUNK), 0, 0, 'Cylinder'))
    for _, (x, y, z), (w, h, d) in P.FURNITURE: slab('Collider_Furniture', x - w / 2, x + w / 2, y, y + h, z - d / 2, z + d / 2)
if 'one' in sys.argv: ship(); sys.exit()
def fill(path, data):
    t = open(path, encoding='utf8').read(); i, j = t.index('-- <DATA>'), t.index('-- </DATA>'); t = t[:i] + '-- <DATA> (ditulis source/lowerdeck_ship_luau.py, jangan diubah tangan)\n' + data + t[j:]; open(path, 'w', encoding='utf8', newline='\n').write(t)
HULLS = [h for h, k in zip('34567', ('TradewindKit', 'SovereignKit', 'Ship5Kit', 'Ship6Kit', 'Ship7Kit')) if os.path.exists(f'{HERE}/../{k}.json')]
S = [subprocess.run([sys.executable, __file__, 'one'], env={**os.environ, 'HULL': h}, capture_output=True, text=True) for h in HULLS]
for r in S: print(r.stderr); r.check_returncode()
fill(f'{GEN}/LowerDeckShips.luau', 'local SHIPS = {\n' + ''.join(r.stdout for r in S) + '}\n')
sets = 'local CENTERS = {\n'
for s in ('ironbound', 'navalbrass', 'gilded', 'marlin', 'turtle', 'ram', 'shark', 'eagle', 'lion', 'bull', 'lantern'):
    d = json.load(open(f'{HERE}/../LowerDeckSet_{s}.json')); sets += f'\t{s} = {{\n' + ''.join(f'\t\t{k} = {vec(v["center"])},\n' for k, v in d.items()) + '\t},\n'
fill(f'{GEN}/LowerDeckSets.luau', sets + '}\n')
