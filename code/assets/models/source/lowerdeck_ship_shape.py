# Ukuran & kelengkungan kapal pemain ke-3, ke-4, & ke-5 (berdek bawah): satu sumber untuk sketsa dan model final.
# Relatif Part "Hull" (y=0 pusatnya, laut y=-1.8), haluan = -z, starboard = +x. Pilih kapal: variabel lingkungan HULL=3 / 4 / 5
import math, os
HULL = int(os.environ.get('HULL', 3)); SEA = -1.8; WALL = 1.0; RAIL = 2.7
SPEC = {
 3: dict(ID='Tradewind', S=1.0, W=12.5, BOW=-33.5, STERN=26.5, DECK=4.2, KEEL=-7.2, FLOOR=-5.5, TOP=dict(z0=12.0, h=3.2, tilt=.985, cabin=False),   # geladak buritan naik
         ROOM=dict(z0=-27.0, z1=23.6, f0=-20.4, f1=17.0, up=2.8), HATCH=dict(x=2.5, z0=-6.5, z1=4.2), STEPS=9, STAIR=dict(x0=6.3, x1=9.7, z0=7.6, n=3),
         MASTS=((-13.5, 48.0), (7.5, 41.0)), SAILS=((38.5, 20.0, 26, 30), (32.5, 15.5, 20, 23)), SPRIT=(14.0, -50.0), JIB=((38.0, -20.5), (14.4, -47.5), (14.6, -21.0)), BACK=None, HELM=17.0,
         CANNONS=(-20.0, -10.0, 0.0), TOPBARRELS=((4.6, 10.2), (-4.6, 10.2)), LOWBARRELS=(-17.2,), LADDER=-26.2,
         SHROUDS=((-17.0, -15.0, -13.0), (3.7, 5.3, 6.9)), CLEWS=(-6.5, 8.6), NEST=0),
 4: dict(ID='Sovereign', S=1.2, W=15.5, BOW=-41.0, STERN=32.0, DECK=5.0, KEEL=-8.0, FLOOR=-6.0, TOP=dict(z0=15.5, h=8.4, tilt=.965, cabin=True),    # kabin selebar lambung
         ROOM=dict(z0=-34.2, z1=29.4, f0=-27.4, f1=22.0, up=3.0), HATCH=dict(x=2.8, z0=-10.5, z1=2.2), STEPS=10, STAIR=dict(x0=8.7, x1=12.2, z0=6.0, n=8),
         MASTS=((-19.0, 56.0), (6.0, 60.0)), SAILS=((45.5, 24.0, 32, 36), (49.0, 24.0, 32, 36)), SPRIT=(18.5, -61.0), JIB=((45.0, -27.0), (18.8, -58.0), (19.0, -27.5)), HELM=20.0,
         BACK=((47.0, 8.4), (22.6, 35.0), (21.8, 8.4)),   # back sail (permintaan user): puncak, ujung bom di buritan, sudut depan bawah
         CANNONS=(-24.0, -12.5, -1.0), TOPBARRELS=((6.0, 13.6), (-6.0, 13.6)), LOWBARRELS=(-21.6, -18.2), LADDER=-31.0,
         SHROUDS=((-20.6, -18.3, -16.0), (2.0, 3.8, 5.6)), CLEWS=(-6.8, 4.6), NEST=1),
  # kapal ke-5 (sketsa, nama menyusul): 3 tiang, geladak depan naik (FORE), satu dek bawah
 5: dict(ID='Ship5', S=1.35, W=17.5, BOW=-47.5, STERN=36.0, DECK=5.2, KEEL=-8.4, FLOOR=-6.2, TOP=dict(z0=19.0, h=8.4, tilt=.965, cabin=True),
         ROOM=dict(z0=-40.8, z1=33.6, f0=-31.6, f1=26.0, up=3.0), HATCH=dict(x=3.0, z0=-6.6, z1=6.4), STEPS=10, STAIR=dict(x0=9.6, x1=13.2, z0=9.8, n=8), FORE=dict(z1=-29.5, h=3.2, x0=5.4, x1=9.0, n=3, d=3.6),
         MASTS=((-34.0, 60.0), (-9.6, 68.0), (13.0, 56.0)), SAILS=((49.0, 23.0, 33, 37), (55.5, 28.0, 38, 42), (45.5, 18.5, 27, 30)), SPRIT=(21.5, -71.0), JIB=((48.0, -41.5), (21.8, -67.5), (22.0, -42.0)), HELM=23.6,
         BACK=((44.0, 15.4), (23.0, 41.0), (22.2, 15.4)), CANNONS=(-23.5, -13.0, -2.5, 7.6), TOPBARRELS=((6.6, 16.8), (-6.6, 16.8)), LOWBARRELS=(-25.0, -21.4, -17.8), LADDER=-19.4,
         SHROUDS=((-32.6, -30.6, -28.6), (-7.4, -5.5, -3.6), (9.4, 11.0, 12.6)), CLEWS=(-16.0, 4.0, 18.0), NEST=1),
}[HULL]
FORE = None; globals().update(SPEC); JIB = [(0, *p) for p in JIB]; BACK = BACK and [(0, *p) for p in BACK]   # side sail: puncak, ujung tiang haluan, sudut belakang bawah
CEIL = DECK - .8; ROOF = DECK + TOP['h']       # langit-langit dek bawah; muka geladak kemudi
MID = .2 * BOW; Z0 = TOP['z0']                 # titik terlebar; awal kabin / geladak buritan
# Bentuk lambung ala Sea of Thieves (user 2027-01-01): geladak melengkung naik di kedua ujung, perut bulat, sisi atas menyempit,
# bawah buritan meruncing, sudut buritan membulat. INN = jarak dinding dek bawah dari kulit luar; ruangnya mengikuti lambung.
PROF = [(0., 0.), (.30, .02), (.53, .08), (.71, .18), (.845, .30), (.945, .44), (.99, .56), (1., .64), (.99, .74), (.962, .86), (.92, 1.)]
INN = .75; CORNER = 3.4 * S; HB = 2.5 * S
def _smooth(P, n=80):   # Hermite monoton melalui titik PROF, disimpan sebagai tabel
    H = [b - a for (_, a), (_, b) in zip(P, P[1:])]; D = [(b[0] - a[0]) / h for a, b, h in zip(P, P[1:], H)]
    M = [D[0]] + [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(D, D[1:])] + [D[-1]]; out = []
    for q in range(n + 1):
        h = q / n; i = max(k for k in range(len(H)) if P[k][1] <= h + 1e-9); t = (h - P[i][1]) / H[i]
        out.append((1 + 2 * t) * (1 - t) ** 2 * P[i][0] + t * (1 - t) ** 2 * H[i] * M[i] + t * t * (3 - 2 * t) * P[i + 1][0] + t * t * (t - 1) * H[i] * M[i + 1])
    return out
TAB = _smooth(PROF)
def half(z):
    if z < MID: return W * math.sin(max((z - BOW) / (MID - BOW), 0) * math.pi / 2) ** .6
    u = max(0, (z - STERN) / CORNER + 1); return W * (1 - .24 * ((z - MID) / (STERN - MID)) ** 2 - .17 * (1 - math.sqrt(max(0, 1 - u * u))))
def ramp(z, a, end): return max(0, (abs(z) - a * abs(end)) / ((1 - a) * abs(end))) if z * end > 0 else 0
def keel(z): return KEEL + 5.2 * ramp(z, .35, BOW) ** 2.2 + 4.6 * ramp(z, .45, STERN) ** 2
def main(z): return DECK + WALL + .34 * W * ramp(z, .08, BOW) ** 1.8 + (1.42 if not TOP['cabin'] else 3.0) * ramp(z, .05, STERN) ** 1.5
def lift(z): return .95 * (main(z) - DECK - WALL)   # lis & pita ikut lengkung geladak
def lean(z, y):
    f = max(0, min(1.3, (y - KEEL) / (DECK + WALL - KEEL))); return z - .29 * W * ramp(z, .62, BOW) ** 1.4 * f ** 1.5 + .27 * W * ramp(z, .6, STERN) ** 1.4 * f ** 1.3
def width(h, z=0.):
    q = max(0, min(1, h)) * 80; i = min(int(q), 79); w = TAB[i] + (TAB[i + 1] - TAB[i]) * (q - i)
    if h < .64: return max(w, 0) ** (1 + 1.3 * ramp(z, .45, STERN) + .8 * ramp(z, .4, BOW))
    return w + (1.05 - w) * ramp(z, .4, BOW)   # haluan melebar ke atas, bukan menyempit
def skin(z, y, s=1, out=0.):
    k, t = keel(z), main(z); return (s * (half(z) * width((y - k) / (t - k), z) + out), y, lean(z, y))
def proud(z, f, s, d):   # titik di lis setinggi f(z), menonjol d stud tegak lurus kulit (skin(out) hanya menggeser x, tenggelam di haluan yang tumpul)
    a, b, p = skin(max(z - .05, BOW), f(z)), skin(min(z + .05, STERN), f(z)), skin(z, f(z)); u, v = b[0] - a[0], b[2] - a[2]; L = math.hypot(u, v) or 1; return (s * (p[0] + d * v / L), p[1], p[2] - d * u / L)
def inner(z, y, s=1, gap=0.): return (s * max(skin(z, y)[0] - INN - gap, 0), y, z)   # dinding dek bawah
def floor(z): return FLOOR + (ROOM['up'] if z < ROOM['f0'] or z > ROOM['f1'] else 0)   # dek bawah sepanjang lambung (user 2027-01-01): di kedua ujung lunas naik, jadi lantainya panggung setinggi `up`; f0..f1 = lantai datar utama
def rows(z):   # tinggi baris papan kulit: jatuh persis di tepi pita & lis, supaya cat Livery terpotong rapi
    k, t = keel(z), main(z); a, b = DECK - .65 - HB + lift(z), DECK - .65 + lift(z)
    return [k + (a - k) * f for f in (0, .03, .08, .16, .27, .41, .57, .77, 1)] + [a + (b - a) * f for f in (.34, .67, 1)] + [b + (t - b) * f for f in (.5, 1)]
def wall(z, y, s=1, out=0.):   # dinding di atas lambung (kabin / geladak buritan)
    f = max(0, (y - main(z)) / (ROOF - main(z))); return (s * (skin(z, main(z))[0] * (1 - (1 - TOP['tilt']) * f) + out), y, lean(z, y))
ZS = [BOW, BOW + .3, BOW + 1.3, BOW + 3.5, BOW + 6.5]
while ZS[-1] + 4.4 < Z0: ZS.append(round(ZS[-1] + 3.8, 2))
ZS += [Z0] + [round(Z0 + (STERN - Z0) * f, 2) for f in (.25, .5, .75, 1)]
GUNGAP = 1.75
CANNON_X = {z: round(min(skin(q, DECK)[0] for q in (z - 2, z + 2)) - .5 - 2.0, 2) for z in CANNONS}   # kereta meriam persis di belakang dinding pagar
BARRELS = [(x, DECK, z) for x, z in TOPBARRELS] + [(s * round(inner(z - 1.3, FLOOR + .5)[0] - 1.5, 2), FLOOR, z) for z in LOWBARRELS for s in (1, -1)]
ROOM['x'] = max(inner(ROOM['z0'] + (ROOM['z1'] - ROOM['z0']) * i / 40, y)[0] for i in range(41) for y in (-2, 0, 2, CEIL))   # setengah lebar terbesar
FIG = (0, DECK + 1.6, round(lean(BOW, DECK + 1.6) - .95, 2))   # FigureheadSlot
if __name__ == '__main__':
    r = ROOM; print(ID, 'panjang', round(lean(STERN, main(STERN)) - lean(BOW, main(BOW)), 1), 'lebar', 2 * W, 'geladak buritan', ROOF, 'fig', FIG, 'meriam', CANNON_X, 'barrel', BARRELS)
    for z in (r['z0'], -14, -7, 0, 7, r['z1']): print('dek bawah z', z, 'lantai', round(inner(z, FLOOR)[0], 1), 'tengah', round(inner(z, -1)[0], 1), 'langit', round(inner(z, CEIL)[0], 1), 'lunas', round(keel(z), 2))
    print('tangga ke dinding', round(skin(Z0, DECK)[0] - .5 - STAIR['x1'], 2), round(skin(STAIR['z0'], DECK)[0] - .5 - STAIR['x1'], 2), 'buritan', round(skin(STERN, main(STERN))[0], 1), round(skin(STERN, DECK)[0], 1), 'main', round(main(BOW), 1), round(main(Z0), 1), round(main(STERN), 1))
