# Interior dek bawah kapal pemain (Tradewind, Sovereign, kapal ke-5): lantai, dinding, rusuk, lentera, tangga, dekor. Dipanggil lowerdeck_ship.py,
# yang mengisi modul ini dengan kit & fungsi gambarnya (planked, rail, lantern, quad, ...). Ukuran: lowerdeck_ship_shape.py.
HOLDLAMPS = lambda ribs: (ribs[1], ribs[-2])
def lower_deck(k):   # ruang dek bawah: sengaja lapang (user), isinya hanya barrel & lentera
    z0, z1 = R['z0'], R['z1']; hole = (H['x'], H['z0'], H['z1']); fl, ce = (table(lambda z, y=y: (inner(z, y)[0], z)) for y in (FLOOR, CEIL)); nc = 5 if HULL == 3 else 6
    planked(k, fl, z0, z1, MID, FLOOR, columns(fl(MID) * .999, H['x'], 3, nc)); planked(k, ce, z0, z1, MID, CEIL, columns(ce(MID) * .999, H['x'], 3, nc), under=CEIL, hole=hole, top=False)
    n = round((CEIL - FLOOR) / 1.1); ys = [FLOOR + (CEIL - FLOOR) * i / n for i in range(n + 1)]; nz = round((z1 - z0) / 2.6); zs = [z0 + (z1 - z0) * i / nz for i in range(nz + 1)]; I_ = lambda z, y, s: V(inner(z, y, s))
    for j, (a, b) in enumerate(zip(ys, ys[1:])):   # dinding papan mengikuti lengkung lambung
        for p, q in zip(zs, zs[1:]):
            for s in (-1, 1): quad(k, [I_(p, a, s), I_(q, a, s), I_(q, b, s), I_(p, b, s)], [e + j * 4.7 for e in (p, q, q, p)], (0, 0, 1, 1), (1, 0, 2)[j % 3], (-s, 0, 0), True)
        for z, d in ((z0, 1), (z1, -1)): P = [I_(z, a, -1), I_(z, a, 1), I_(z, b, 1), I_(z, b, -1)]; quad(k, P, [e.x + j * 3.1 for e in P], (0, 0, 1, 1), (2, 1, 0)[j % 3], (0, 0, d))
    m = 5 if HULL == 3 else 6; ribs = [z0 + .55 + (z1 - z0 - 1.1) * i / m for i in range(m + 1)]; yr = [FLOOR - .1 + (CEIL + .4 - FLOOR) * i / 7 for i in range(8)]
    for z in ribs:   # gading melengkung & balok langit-langit: menempel di dinding, tidak memakan lantai
        for s in (-1, 1):
            sweep(k, [inner(z, y, s, .17) for y in yr], .5, .8, 6, side=(0, 0, 1))
            xi = H['x'] + .45 if H['z0'] - .9 < z < H['z1'] + .9 else 0
            k.beam((s * xi, CEIL - .15, z), (s * (ce(z) - .2), CEIL - .15, z), .74, .5, 5, w=(0, 0, 1))
    for z in HOLDLAMPS(ribs):
        for s in (-1, 1): lantern(k, s * (ce(z) - 1.9), CEIL - 1.75, z, .8, CEIL - .3)
    # lubang tangga: papan tepi, pagar tiga sisi, tangga
    x, a, b = H['x'], H['z0'], H['z1']; ym, hh = (CEIL + DECK) / 2 - .1, DECK - CEIL + .9
    for s in (-1, 1): k.box((s * (x + .35), ym + .05, (a + b) / 2 - .4), (0, 0, 1), (1, 0, 0), b - a + .8, .9, hh, 5, ch=.06)
    k.box((0, ym - .05, a - .47), (1, 0, 0), (0, 0, 1), 2 * x - .1, .92, hh - .2, 6, ch=.06); k.box((0, (CEIL + DECK) / 2 - .1, b + .22), (1, 0, 0), (0, 0, 1), 2 * x - .06, .5, DECK - CEIL + .46, 5, ch=.06)
    yb = DECK + .3; [rail(k, [(s * (x + .35), yb, b - .1), (s * (x + .35), yb, a - .35)], 2.35) for s in (-1, 1)]; rail(k, [(-x + .1, yb, a - .35), (x - .1, yb, a - .35)], 2.2, False, False)
    n = STEPS; dy, dz = (DECK - FLOOR) / (n + 1), (b - a) / n
    for i in range(n): k.box((0, FLOOR + dy * (i + 1) - .16, a + dz * (i + .5)), (1, 0, 0), (0, 0, 1), 2 * x - .72, dz + .2, .32, 3 + i % 2, ch=.06)
    for s in (-1, 1): slab(k, [(a - .3, FLOOR), (a + .9, FLOOR), (b - .06, CEIL - .55), (b - .06, DECK - .4), (b - .9, DECK - .4), (a - .3, FLOOR + 1.0)], *sorted((s * (x - .5), s * (x - .12))), 6)
