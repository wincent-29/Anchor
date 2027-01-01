# Pemeriksa dek bawah tanpa Studio, memakai kolider yang ditulis lowerdeck_ship_luau.py:
#   HULL=3..7 python lowerdeck_hold_check.py
# 1. Pemain (kapsul 5 stud) & kru AI (aturan CrewAi/Deck) bisa berjalan dari geladak lewat tangga sampai kedua ujung ruangan; 2. tiap lubang lambung,
# barrel, meriam, & titik muncul terjangkau; 3. lantai tanpa lubang; 4. lantai bebas tiap irisan; 5. dinding kolisi rapat.
import os, re, subprocess, sys, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); r = subprocess.run([sys.executable, f'{HERE}/lowerdeck_ship_luau.py', 'one'], capture_output=True, text=True); assert r.returncode == 0, r.stderr
from lowerdeck_ship_shape import *
import lowerdeck_hold_plan as P
num = lambda s: [float(q) for q in re.findall(r'-?\d+\.?\d*(?:e-?\d+)?', s)]; C = []; bad = 0
for m in re.finditer(r'\{ "(\w+)", Vector3\.new\((.*?)\), Vector3\.new\((.*?)\), ([-\d.]+), ([-\d.]+), "(\w*)"(?:, ([-\d.]+))? \}', r.stdout):
    y, p, q = (math.radians(float(m[i] or 0)) for i in (4, 5, 7)); Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]); Rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]]); Rz = np.array([[math.cos(q), -math.sin(q), 0], [math.sin(q), math.cos(q), 0], [0, 0, 1]])
    s = np.array(num(m[3])); s = np.array([s[1], s[0], s[2]]) if m[6] == 'Cylinder' else s; C.append((m[1], np.array(num(m[2])), s / 2, Ry @ Rx @ Rz, m[6]))
CELL = 2.; NEAR = {}   # petak 2 stud -> kolider yang kotak batas mendatarnya menyentuh petak itu (+ 1,6 stud, lebih besar dari badan); mempercepat tanpa mengubah hasil
for q_ in C:
    e_ = np.abs(q_[3]) @ q_[2] + 1.6
    for i_ in range(math.floor((q_[1][0] - e_[0]) / CELL), math.floor((q_[1][0] + e_[0]) / CELL) + 1):
        for j_ in range(math.floor((q_[1][2] - e_[2]) / CELL), math.floor((q_[1][2] + e_[2]) / CELL) + 1): NEAR.setdefault((i_, j_), []).append(q_)
near = lambda x, z: NEAR.get((math.floor(x / CELL), math.floor(z / CELL)), ())
def ray(x, z, top, crew=False):   # semua permukaan yang kena sinar tegak dari `top`: (y, normal y, nama)
    out = []
    for n, c, h, M, k in near(x, z):
        if n == 'Ladder' or crew and n == 'Collider_Bilge' or math.hypot(x - c[0], z - c[2]) > np.linalg.norm(h): continue
        o = M.T @ (np.array([x, top, z]) - c); d = M.T @ np.array([0, -1., 0])
        if k == 'WedgePart':   # lereng: tinggi h_y * z / h_z
            if abs(o[0]) <= h[0] and abs(o[2]) <= h[2]: out.append((c[1] + h[1] * o[2] / h[2], h[2] / math.hypot(h[1], h[2]), n))
            continue
        h = h + .002; flat = np.abs(d) < 1e-9; e = np.where(flat, 1, d); a, b = (-h - o) / e, (h - o) / e; inn = np.abs(o) <= h; lo = np.where(flat, np.where(inn, -1e9, 1e9), np.minimum(a, b)); hi = np.where(flat, np.where(inn, 1e9, -1e9), np.maximum(a, b)); i = int(np.argmax(lo))
        if lo[i] < hi.min() and lo[i] >= 0: out.append((top - lo[i], (-np.sign(d[i]) * M[:, i])[1], n))
    return sorted(out, reverse=True)
def clear_player(x, y, z):   # kapsul jari-jari 0,9 di atas tinggi langkah 1,2, tinggi 5
    p = np.array([[x, y + t, z] for t in np.linspace(2.1, 4.1, 4)])
    return all(k == 'WedgePart' or n in ('Collider_Stairs', 'Ladder') or np.linalg.norm(c - p[1]) > np.linalg.norm(h) + 5 or np.linalg.norm(np.maximum(np.abs((p - c) @ M) - h, 0), axis=1).min() >= .9 for n, c, h, M, k in near(x, z))
def clear_crew(x, y, z):   # kotak 1,4 x 4 x 1,4 (AICrewConfig.Deck.BodyClearance)
    hb = np.array([.7, 2, .7]); b = np.array([x, y + 2.6, z])
    for n, c, h, M, k in near(x, z):
        d = c - b
        if k == 'WedgePart' or n in ('Collider_Stairs', 'Collider_Bilge') or np.linalg.norm(d) > np.linalg.norm(h) + 2.3: continue
        ax = [np.eye(3)[i] for i in range(3)] + [M[:, i] for i in range(3)]; ax += [v / np.linalg.norm(v) for i in range(3) for j in range(3) if np.linalg.norm(v := np.cross(np.eye(3)[i], M[:, j])) > 1e-6]
        if all(abs(d @ a) < np.abs(a) @ hb + np.abs(a @ M) @ h - 1e-6 for a in ax): return False
    return True
def grid(step, crew, stepmax):   # petak yang tersambung dengan geladak
    G = {}; X = int(W / step)
    for i in range(-X, X + 1):
        for j in range(int((BOW - 4) / step), int((STERN + 14) / step) + 1):
            x, z = i * step, j * step
            for y, n, name in ray(x, z, max(14., TY + 1), crew):
                if n > (.7 if name == 'Collider_Stairs' else .95 if crew else .7) and (clear_crew if crew else clear_player)(x, y, z): G.setdefault((i, j), []).append(y)
                if name == 'Collider_Stairs' and crew: break
    a = min((k for k in G if any(abs(v - DECK) < .05 for v in G[k])), key=lambda k: math.hypot(k[0] * step - W * .4, k[1] * step + 4)); s = (a, min(G[a], key=lambda y: abs(y - DECK))); seen = {s}; Q = [s]
    while Q:
        (i, j), y = Q.pop()
        for e in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for v in G.get((i + e[0], j + e[1]), ()):
                q = ((i + e[0], j + e[1]), v)
                if abs(v - y) <= stepmax and q not in seen: seen.add(q); Q.append(q)
    return [(i * step, y, j * step) for (i, j), y in seen]
def say(ok, *a):
    global bad
    bad += not ok; print('  ok  ' if ok else ' GAGAL', *a)
vecs = lambda t, key: [num(q) for q in re.findall(r'Vector3\.new\((.*?)\)', t.split(f'{key} = {{\n')[1].split('\t\t},')[0])]
print(ID, len(C), 'kolider'); sec = [num(q[1]) for q in re.finditer(r'Hole = Vector3\.new\((.*?)\)', r.stderr)]; za, zb = ends(P.PLAT)
for who, step, crew, sm in (('pemain', .5, False, .75), ('kru AI', 1.5, True, 1.6)):
    S_ = grid(step, crew, sm); low = [p for p in S_ if p[1] < CEIL - 3.5]; far = lambda L, F=S_: max(min(math.dist(p, q) for q in F) for p in L); a, b = min(p[2] for p in low), max(p[2] for p in low)
    say(a < za + 5.5 and b > zb - 6.5, who, f'berjalan z {a:.1f}..{b:.1f}; ujung lantai {za:.1f}..{zb:.1f}'); say(far(sec, low) < 6, who, f'{len(sec)} lubang terjangkau, terjauh {far(sec, low):.1f}')
    say(far(BARRELS) < 5, who, f'barrel, terjauh {far(BARRELS):.1f}'); q = far(vecs(r.stdout, 'Cannons')); say(q < 5, who, f'meriam, terjauh {q:.1f}'); say(any(p[1] > TY - .2 for p in S_), who, 'geladak kemudi')
    for x_, ft, zt, yl in P.FLIGHTS:   # tiap tangga benar-benar tersambung: pijakan di setiap tinggi antara lantainya & geladak, di kedua cabang
        l = next((l for l in P.LANDINGS if l[2] == ft), None); y0 = l[3] if l else yl
        for s in (-1, 1) if l else (0,):
            q = sorted(p[1] for p in S_ if abs(p[0]) < x_ - .2 and ft - .1 < p[2] < zt + .1 or l and l[1] < p[2] < l[2] and s * p[0] > -.1 and abs(p[0]) < x_ + l[5] + .1); q = [y0] + [v for v in q if y0 - .1 < v < DECK + .1] + [DECK]; g = max(b - a for a, b in zip(q, q[1:])); say(g <= sm + .3, who, f'tangga z {ft:.1f} cabang {s}, sela pijakan terbesar {g:.2f}')
    if FORE: say(any(abs(p[1] - FY) < .1 and p[2] < FZ - 2 for p in S_), who, 'geladak depan')
    q = max(abs(p[0]) - hollow(p[2], P.PLAT if p[1] > P.PLAT - 1 else FLOOR) for p in low); say(q < .8, who, f'tidak memanjat dinding lambung ({q:.2f})')
    if crew: continue
    say(far([(x, y - 3, z) for x, y, z in vecs(r.stdout, 'Spawns')]) < 1, who, 'titik muncul'); rows = {}
    for x, y, z in low: rows.setdefault(z, set()).add(x)
    free = {z: (len(v) * step + 1.3) / (2 * hollow(z, floor(z)) + 1.4) for z, v in rows.items() if hollow(z, floor(z)) > 3 and z < P.AFT - 1.9 and min(abs(z - P.F0), abs(z - P.F1)) > 1.3}; z = min(free, key=free.get); z2 = min((q for q in free if P.F0 < q < P.F1 and not min(HATCH['z0'], P.FOOT - (P.LAND_D + 1.2) * P.LAND) - 3 < q < HATCH['z1'] + 2 and all(abs(q - m[0]) > 2.3 for m in MASTS)), key=free.get)
    print('       lantai bebas paling sempit', f'{min(free[z], 1):.0%} (z {z}, termasuk tangga & tiang); karena dekor saja, lantai utama', f'{min(free[z2], 1):.0%} (z {z2})'); say(free[z2] >= .6, 'dekor menyisakan >= 60% lebar lantai utama')
    lane = min(max(len(g) for g in ''.join('1' if x / 2 in rows[q] else '0' for x in range(-40, 41)).split('0')) * step + 1.3 for q in free); lz = [q for q in free if max(len(g) for g in ''.join('1' if x / 2 in rows[q] else '0' for x in range(-40, 41)).split('0')) * step + 1.3 <= lane + .01]; say(lane > 3.5, f'lorong tersambung paling sempit {lane:.1f} stud di z {lz[:6]}')
    holes = [(round(x, 1), round(z, 1)) for x in np.arange(-W, W, .5) for z in np.arange(za, zb, .5) if abs(x) < hollow(z, floor(z)) - .35 and not any(abs(y - floor(z)) < .05 or n in ('Collider_Stairs', 'Collider_Furniture', 'Collider_Mast', 'Collider_Landing') for y, _, n in ray(x, z, CEIL - .5))]; say(not holes, 'lantai tanpa lubang', holes[:5])
rnd = np.random.default_rng(4); leak = []   # dinding kolisi rapat: sinar dari dalam ruangan tidak pernah lolos (kamera tidak melihat laut), kecuali lewat lubang tangga
for _ in range(4000):
    z = rnd.uniform(za + 3, zb - 4); x = rnd.uniform(-1, 1) * max(hollow(z, floor(z)) - .5, 0); o = np.array([x, floor(z) + 4.2, z]); d = rnd.normal(size=3); d /= np.linalg.norm(d)
    def hits(c, h, M): a = M.T @ d; b = M.T @ (o - c); a = np.where(np.abs(a) < 1e-9, 1e-9, a); p, q = (-h - b) / a, (h - b) / a; lo, hi = np.minimum(p, q).max(), np.maximum(p, q).min(); return hi > max(lo, 0)
    t = (CEIL - o[1]) / d[1] if d[1] > 0 else 0; e = o + d * t
    if d[1] > 0 and any(abs(e[0]) < h['x'] + .1 and h['z0'] - .1 < e[2] < h['z1'] + .1 for h in (HATCH, HATCH2) if h): continue
    if not any(hits(c, h, M) for n, c, h, M, k in C if n in ('Collider_Hull', 'Collider_Roof')): leak.append([round(float(v), 1) for v in (*o, *d)])
say(len(leak) < 5, 'dinding kolisi rapat, sinar lolos', len(leak), leak[:4])
for x, y, z, s in P.LAMPS: say(abs(x) + .65 * s < min(hollow(z, y + .5 * s), hollow(z, y - .6 * s)) and y - .78 * s - floor(z) > 4.2, f'lentera ({x:.1f}, {y:.1f}, {z:.1f}), {y - .78 * s - floor(z):.1f} stud di atas lantai')
for k_, (x, y, z), (w, h, d) in P.FURNITURE: say(abs(x) + w / 2 < min(hollow(z - d / 2, y + .1), hollow(z + d / 2, y + .1)), 'dekor', k_, round(z, 1))
for s in (-1, 1):   # lubang tidak terhalang barrel, dekor lantai, atau dekor dinding
    q = min(abs(P.bay(i) - b[2]) for i in P.HOLES[s] for b in [*(b for b in BARRELS if b[1] == FLOOR), *(c for k, c, _ in P.FURNITURE)] if b[0] * s > 0); w = [(k, i) for k, t, i in P.WALLDECOR if t == s and i in P.HOLES[s]]; say(q > 2.2 and not w, 'sisi', s, f'lubang bebas, barang terdekat {q:.1f} stud', w)
print(ID, 'LOLOS' if not bad else f'{bad} GAGAL'); sys.exit(bool(bad))
