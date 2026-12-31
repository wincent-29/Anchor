# Menulis generators/LowerDeckShips.luau & LowerDeckSets.luau (perakit di Studio) dari ukuran lowerdeck_ship_shape.py + pusat mesh di *.json,
# jadi rumus lambung tidak disalin ke Luau. Juga mencetak letak bagian lambung & meriam untuk ShipsConfig.
#   python lowerdeck_ship_luau.py <folder kerja berisi m3/ & m4/ (json kit)>
import sys, os, json, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); GEN = f'{HERE}/../../generators'
n = lambda v: f'{v:.3f}'.rstrip('0').rstrip('.').replace('-0', '0') if abs(v) < 5e-4 else f'{v:.3f}'.rstrip('0').rstrip('.')
vec = lambda p: f'Vector3.new({", ".join(n(q) for q in p)})'
def ship(work):   # dijalankan sekali per lambung (HULL=3|4)
    from lowerdeck_ship_shape import HULL, ID, W, BOW, STERN, DECK, FLOOR, CEIL, ROOF, ROOM, HATCH, STAIR, TOP, MASTS, HELM, CANNONS, CANNON_X, BARRELS, LADDER, FIG, GUNGAP, WALL, RAIL, Z0, S, INN, HB, skin, inner, lift, wall, main, keel, lean
    C = []; cabin = TOP['cabin']; R, H, T = ROOM, HATCH, STAIR; q = (W / 10.5) ** .7
    def slab(name, x0, x1, y0, y1, z0, z1): C.append((name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), 0, 0, ''))
    def plank(name, a, b, y0, y1, t=.7): dx, dz = b[0] - a[0], b[2] - a[2]; C.append((name, ((a[0] + b[0]) / 2, (y0 + y1) / 2, (a[2] + b[2]) / 2), (t, y1 - y0, math.hypot(dx, dz) + .3), math.degrees(math.atan2(dx, dz)), 0, ''))
    guns = [e for z in CANNONS for e in (z - GUNGAP, z + GUNGAP)]; Z = [BOW + e for e in (.3, 1.3, 2.6, 4.2, 6.2, 8.6)] + guns + [-14, 5, R['z0'], H['z0'], H['z1'], Z0, R['z1'], STERN, (Z0 + STERN) / 2, (Z0 + 3 * STERN) / 4, (3 * Z0 + STERN) / 4]
    Z = sorted(Z); fixed = {-14, 5, R['z0'], H['z0'], H['z1'], Z0, R['z1'], STERN, *guns}; keep = []
    for z in Z:
        if keep and z - keep[-1] < .9:
            if z not in fixed: continue
            if keep[-1] not in fixed: keep.pop()
        keep.append(z)
    for a, b in zip(keep, keep[1:]):
        wide = (skin(a, DECK)[0] + skin(b, DECK)[0]) / 2; low = min(skin(a, -3)[0], skin(b, -3)[0]); m = (a + b) / 2; hold = R['z0'] <= m <= R['z1']; za, zb = lean(a, DECK), lean(b, DECK)
        if hold:   # kulit saja: dek bawah kosong di dalamnya
            hole = H['x'] if H['z0'] < m < H['z1'] else 0; at = lambda y: (inner(a, y)[0] + inner(b, y)[0]) / 2; ys = (FLOOR, FLOOR + 1.3, FLOOR + 3, FLOOR + 5.2, CEIL)
            for s in (-1, 1):
                slab('Collider_Hull', *sorted((s * hole, s * wide)), CEIL, DECK, a, b)
                for y0, y1 in zip(ys, ys[1:]):   # dinding miring mengikuti lengkung lambung
                    u, v = at(y0), at(y1); C.append(('Collider_Hull', (s * ((u + v) / 2 + INN / 2), (y0 + y1) / 2, m), (INN, math.hypot(v - u, y1 - y0) + .3, b - a), 0, 0, '', -s * math.degrees(math.atan2(v - u, y1 - y0))))
            for s in (-1, 1): e = at(FLOOR) + .7; slab('Collider_Bilge', *sorted((s * e, s * (e + .6))), FLOOR, CEIL, a, b)   # tak terlihat: dinding miring tidak bisa dipanjat
            slab('Collider_Hull', -at(FLOOR) - .4, at(FLOOR) + .4, FLOOR - .8, FLOOR, a, b)
        else:
            slab('Collider_Hull', -wide, wide, -1, DECK, za if a != R['z1'] else a, zb if b != R['z0'] else b); y = max(keel(a), keel(b)) + .4
            if y < -1.5: slab('Collider_Hull', -low, low, y, -1, lean(a, -2) if a != R['z1'] else a, lean(b, -2) if b != R['z0'] else b)
        for s in (-1, 1):
            f = lambda p, d=.3: (s * (p[0] - d), p[1], p[2])
            if b <= Z0: plank('Collider_Rail', f(skin(a, main(a))), f(skin(b, main(b))), DECK - .5, DECK + 5.2 if any(abs(m - z) < GUNGAP for z in CANNONS) else (main(a) + main(b)) / 2 + RAIL - WALL)
            else:
                if cabin: plank('Collider_Cabin', f(wall(a, DECK + 4)), f(wall(b, DECK + 4)), DECK - .5, ROOF - .7)
                plank('Collider_Rail', f(wall(a, ROOF), .15), f(wall(b, ROOF), .15), ROOF - .5, ROOF + RAIL)
        if a >= Z0: r = (wall(a, ROOF)[0] + wall(b, ROOF)[0]) / 2; slab('Collider_Roof', -r, r, ROOF - .7 if cabin else DECK, ROOF, Z0 - .5 if a == Z0 else lean(a, ROOF), lean(b, ROOF))
    zf, zr = Z0 - .5, lean(STERN, ROOF); xr = wall(STERN, ROOF)[0]
    slab('Collider_Rail', -xr, xr, ROOF - .5, ROOF + RAIL, zr - .5, zr); slab('Collider_Rail', -T['x0'], T['x0'], ROOF - .5, ROOF + RAIL, zf - .1, zf + .4)
    if cabin:
        d, h = 3., 6.4; x = wall(Z0, DECK + 4)[0]; back = lean(STERN, DECK + 4); top = ROOF - .7; xb = wall(STERN, DECK + 4)[0]; slab('Collider_Cabin', -xb, xb, DECK - .5, top, back - .7, back)
        for s in (-1, 1): slab('Collider_Cabin', *sorted((s * d, s * x)), DECK - .5, top, Z0, Z0 + .5)
        slab('Collider_Cabin', -d, d, DECK + h, top, Z0, Z0 + .5); zc = Z0 + 9.2; slab('Collider_Furniture', -8.3, -4.1, DECK, DECK + 2.73, zc - 3.1, zc + 3.1); slab('Collider_Furniture', 7.4, 11.0, DECK, DECK + 1.87, zc - 3.7, zc + 3.7)
    rise, run = ROOF - DECK, zf - .3 - T['z0'] + .3; pitch = -math.degrees(math.atan2(rise, run)); L = math.hypot(rise, run); mid = T['z0'] + run / 2
    for s in (-1, 1):   # tangga luar & pagar tangannya; bagian bawah tanpa pagar supaya mudah dinaiki dari samping
        C.append(('Collider_Stairs', (s * (T['x0'] + T['x1']) / 2, DECK + rise / 2, mid), (T['x1'] - T['x0'], rise, run), 0, 0, 'WedgePart'))
        for x, o in ((T['x0'], .25), (T['x1'], 0)): e = (1 + o) / 2; C.append(('Collider_Rail', (s * x, DECK + rise * e + RAIL - .5, T['z0'] + run * e), (.4, 1, L * (1 - o)), 0, pitch, ''))
    # palka: tangga turun = papan miring (kolongnya tetap kosong), pagar tiga sisi
    x, a, b = H['x'], H['z0'], H['z1']; rise, run = DECK - FLOOR, b - a; t = math.atan2(rise, run); C.append(('Collider_Stairs', (0, (DECK + FLOOR) / 2 - .3 * math.cos(t), (a + b) / 2 + .3 * math.sin(t)), (2 * x - .4, .6, math.hypot(rise, run)), 0, -math.degrees(t), ''))
    for s in (-1, 1): slab('Collider_Rail', *sorted((s * (x + .1), s * (x + .6))), DECK, DECK + 2.65, a - .7, b)
    slab('Collider_Rail', -x - .1, x + .1, DECK, DECK + 2.5, a - .7, a - .2)
    for mz, mt in MASTS: C.append(('Collider_Mast', (0, DECK + 15, mz), (30, 2 * q, 2 * q), 0, 0, 'Cylinder'))
    C.append(('Collider_Helm', (0, ROOF + 1.75, HELM + .1), (1.4, 3.5, 1), 0, 0, '')); z = LADDER + 1.1; C.append(('Ladder', (-skin(z, DECK)[0] - .2, 1.2, z), (2, 10, 2), 0, 0, 'TrussPart'))
    kit = json.load(open(f'{work}/m{HULL}/{ID}Kit.json')); y = DECK - .65 - HB / 2 + lift(STERN); ribs = 5 if HULL == 3 else 6; rib = lambda i: R['z0'] + .55 + (R['z1'] - R['z0'] - 1.1) * i / ribs
    side = lambda z: inner(z, CEIL)[0] - 1.9; lamps = [(f'HoldLight{i + 1}', (s * side(z), CEIL - 2, z), 16 if cabin else 13) for i, (s, z) in enumerate((s, rib(j)) for j in (1, ribs - 1) for s in (-1, 1))] + ([('CabinLight', (0, ROOF - 2.1, Z0 + 9.4), 20)] if cabin else []) + [('SternLight', (0, ROOF + RAIL + 1.65, zr), 18)]
    spots = [(4.8, -4), (-4.8, -4), (4.8, -12), (-4.8, -12)] if HULL == 3 else [(6, -5), (-6, -5), (6, -14), (-6, -14)]
    o = [f'\t{ID} = {{', '\t\tCenters = {'] + [f'\t\t\t{k} = {vec(v["center"])},' for k, v in kit.items()] + ['\t\t},']
    o += [f'\t\tHullSize = {vec((2 * W, 5, STERN - BOW - 0.5))},', f'\t\tDeck = {n(DECK)},', f'\t\tBowProbe = {vec((0, 0, lean(BOW, 0) - .3))},', f'\t\tPush = {vec((W + .5, 3, 0))},', f'\t\tHelm = {vec((0, ROOF, HELM))},', f'\t\tSail = {vec((0, DECK, MASTS[0][0]))},', f'\t\tFigurehead = {vec(FIG)},', f'\t\tNameplate = {vec((0, y, lean(STERN, y) + .4))},']
    span = R['z1'] - R['z0']; wd = lambda z: max(inner(z, y)[0] for y in (FLOOR, -2, 0, 2, CEIL)); gz = [R['z0'] + span * f for f in (0, .06, .13, .21, .3, .42, .56, .7, .82, .92, 1)]
    o += [f'\t\tHold = {{ Low = {vec((-R["x"], FLOOR, R["z0"]))}, High = {vec((R["x"], CEIL, R["z1"]))}, Front = {n(wd(R["z0"]))}, Middle = {n(wd(R["z0"] + span / 2))}, Back = {n(wd(R["z1"]))} }},', '\t\t-- { setengah lebar, z awal, z akhir }: pelat gelap di garis air, mengikuti lambung', '\t\tGloom = {'] + [f'\t\t\t{{ {n((inner(a, -.6)[0] + inner(b, -.6)[0]) / 2 + .3)}, {n(a)}, {n(b)} }},' for a, b in zip(gz, gz[1:])] + ['\t\t},', '\t\tSpawns = {'] + [f'\t\t\t{vec((a, DECK + 3, b))},' for a, b in spots] + ['\t\t},', '\t\tBarrels = {'] + [f'\t\t\t{vec((a, b + 1.8, c))},' for a, b, c in BARRELS] + ['\t\t},']
    o += ['\t\tCannons = {'] + [f'\t\t\t{vec((s * CANNON_X[z], DECK, z))},' for z in CANNONS for s in (-1, 1)] + ['\t\t},', '\t\tLights = {'] + [f'\t\t\t{{ Name = "{a}", Position = {vec(p)}, Range = {g} }},' for a, p, g in lamps] + ['\t\t},']
    o += ['\t\t-- { nama, pusat, ukuran, yaw, pitch (derajat), kelas / bentuk, roll }', '\t\tColliders = {'] + [f'\t\t\t{{ "{c[0]}", {vec(c[1])}, {vec(c[2])}, {n(c[3])}, {n(c[4])}, "{c[5]}"{f", {n(c[6])}" if len(c) > 6 else ""} }},' for c in C] + ['\t\t},', '\t},']
    cz, hz = ((-20, -8, 4, 17), [rib(i + .5) for i in (1, 2, 3, 4)]) if HULL == 3 else ((-26, -13, -1, 11, 23), [rib(i + .5) for i in (1, 2, 3, 4, 5)])
    hy = FLOOR + 3.2
    def tilt(s, z): d = inner(z, hy + .5)[0] - inner(z, hy - .5)[0]; q = math.hypot(d, 1); return vec((-s / q, d / q, 0))   # normal dinding ke dalam ruangan
    sec = [f'{{ Center = {vec((s * round(skin(a, 1)[0], 2), 0, a))}, Hole = {vec((s * inner(b, hy)[0], hy, round(b, 2)))}, Normal = {tilt(s, b)}, Run = {n(round(inner(b, hy)[0] - inner(b, FLOOR)[0], 2))} }},' for s in (-1, 1) for a, b in zip(cz, hz)]
    gun = [f'CFrame.new({n(s * CANNON_X[z])}, {n(DECK)}, {n(z)}) * CFrame.Angles(0, math.rad({-90 * s}), 0),' for z in CANNONS for s in (-1, 1)]
    print('\n'.join(o)); print('\n'.join([ID, *sec, *gun, f'LowerDeck = {n(FLOOR)}', f'kolider {len(C)}']), file=sys.stderr)
if 'one' in sys.argv: ship(sys.argv[1]); sys.exit()
def fill(path, data):
    t = open(path, encoding='utf8').read(); i, j = t.index('-- <DATA>'), t.index('-- </DATA>'); t = t[:i] + '-- <DATA> (ditulis source/lowerdeck_ship_luau.py, jangan diubah tangan)\n' + data + t[j:]; open(path, 'w', encoding='utf8', newline='\n').write(t)
S = [subprocess.run([sys.executable, __file__, sys.argv[1], 'one'], env={**os.environ, 'HULL': h}, capture_output=True, text=True) for h in '34']
for r in S: print(r.stderr); r.check_returncode()
fill(f'{GEN}/LowerDeckShips.luau', 'local SHIPS = {\n' + ''.join(r.stdout for r in S) + '}\n')
sets = 'local CENTERS = {\n'
for s in ('ironbound', 'navalbrass', 'gilded', 'marlin', 'turtle', 'ram', 'shark', 'eagle', 'lion'):
    d = json.load(open(f'{HERE}/../LowerDeckSet_{s}.json')); sets += f'\t{s} = {{\n' + ''.join(f'\t\t{k} = {vec(v["center"])},\n' for k, v in d.items()) + '\t},\n'
fill(f'{GEN}/LowerDeckSets.luau', sets + '}\n')
