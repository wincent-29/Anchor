# Ukuran & kelengkungan kapal pemain ke-3 s.d. ke-7 (berdek bawah; ke-6 & ke-7 baru sketsa): satu sumber untuk sketsa dan model final.
# Relatif Part "Hull" (y=0 pusatnya, laut y=SEA, beda tiap kapal = -ShipsConfig FloatOffset), haluan = -z, starboard = +x. Pilih kapal: variabel lingkungan HULL=3 .. 7
import math, os, functools
HULL = int(os.environ.get('HULL', 3)); WALL = 1.0; RAIL = 2.7
SPEC = {
 3: dict(ID='Tradewind', S=1.0, W=12.5, BOW=-33.5, STERN=26.5, DECK=4.2, KEEL=-7.2, FLOOR=-5.5, TOP=dict(z0=12.0, h=3.2, tilt=.985, cabin=False),   # geladak buritan naik
         ROOM=dict(f0=-20.4, f1=16.0, up=2.4), HATCH=dict(x=2.5, z0=-6.5, z1=4.2), STEPS=9, STAIR=dict(x0=6.3, x1=9.7, z0=7.6, n=3),
         MASTS=((-13.5, 48.0), (7.5, 41.0)), SAILS=((38.5, 20.0, 26, 30), (32.5, 15.5, 20, 23)), SPRIT=(14.0, -50.0), JIB=((38.0, -20.5), (14.4, -47.5), (14.6, -21.0)), BACK=None, HELM=17.0,
         CANNONS=(-20.0, -10.0, 0.0), TOPBARRELS=((4.6, 10.2), (-4.6, 10.2)), LOWBARRELS=((-1, -1.3), (-1, 1.5)), LADDER=-26.2,
         SHROUDS=((-17.0, -15.0, -13.0), (3.7, 5.3, 6.9)), CLEWS=(-6.5, 8.6), NEST=0),
 4: dict(ID='Sovereign', S=1.2, W=15.5, BOW=-41.0, STERN=32.0, DECK=5.0, KEEL=-8.0, FLOOR=-6.0, TOP=dict(z0=15.5, h=8.4, tilt=.965, cabin=True),    # kabin selebar lambung
         ROOM=dict(f0=-26.4, f1=20.5, up=3.0), HATCH=dict(x=2.8, z0=-10.5, z1=2.2), STEPS=10, STAIR=dict(x0=8.7, x1=12.2, z0=6.0, n=8),
         MASTS=((-19.0, 56.0), (6.0, 60.0)), SAILS=((45.5, 24.0, 32, 36), (49.0, 24.0, 32, 36)), SPRIT=(18.5, -61.0), JIB=((45.0, -27.0), (18.8, -58.0), (19.0, -27.5)), HELM=20.0,
         BACK=((47.0, 8.4), (22.6, 35.0), (21.8, 8.4)),   # back sail (permintaan user): puncak, ujung bom di buritan, sudut depan bawah
         CANNONS=(-24.0, -12.5, -1.0), TOPBARRELS=((6.0, 13.6), (-6.0, 13.6)), LOWBARRELS=((-1, -16.1), (-1, -13.3), (1, 7.4), (1, 10.2)), LADDER=-31.0,
         SHROUDS=((-20.6, -18.3, -16.0), (2.0, 3.8, 5.6)), CLEWS=(-6.8, 4.6), NEST=1),
  # kapal ke-5 (sketsa, nama menyusul): 3 tiang, geladak depan naik (FORE), satu dek bawah
 5: dict(ID='Ship5', S=1.35, W=17.5, BOW=-47.5, STERN=36.0, DECK=5.2, KEEL=-8.4, FLOOR=-6.2, TOP=dict(z0=19.0, h=8.4, tilt=.965, cabin=True),
         ROOM=dict(f0=-30.0, f1=24.5, up=3.0), HATCH=dict(x=3.0, z0=-6.6, z1=7.9), STEPS=10, STAIR=dict(x0=9.6, x1=13.2, z0=9.8, n=8), FORE=dict(z1=-29.5, h=3.2, x0=5.4, x1=9.0, n=3, d=3.6),
         MASTS=((-34.0, 60.0), (-9.6, 68.0), (13.0, 56.0)), SAILS=((49.0, 23.0, 33, 37), (55.5, 28.0, 38, 42), (45.5, 18.5, 27, 30)), SPRIT=(21.5, -71.0), JIB=((48.0, -41.5), (21.8, -67.5), (22.0, -42.0)), HELM=23.6,
         BACK=((44.0, 15.4), (23.0, 41.0), (22.2, 15.4)), CANNONS=(-23.5, -13.0, -2.5, 7.6), TOPBARRELS=((6.6, 16.8), (-6.6, 16.8)), LOWBARRELS=((-1, -19.0), (-1, -16.2), (1, -14.1), (1, -11.3), (1, 10.7), (1, 13.5)), LADDER=-19.4,
         SHROUDS=((-32.6, -30.6, -28.6), (-7.4, -5.5, -3.6), (9.4, 11.0, 12.6)), CLEWS=(-16.0, 4.0, 18.0), NEST=1),
  # kapal ke-6 (sketsa): 3 tiang, buritan bertingkat dua (POOP = geladak kemudi di atas atap kabin), geladak depan naik
 6: dict(ID='Ship6', S=1.5, W=20.0, BOW=-51.0, STERN=37.4, DECK=5.5, KEEL=-8.9, FLOOR=-6.6, TOP=dict(z0=16.0, h=8.4, tilt=.965, cabin=True),
         ROOM=dict(f0=-32.0, f1=25.0, up=3.0), HATCH=dict(x=3.2, z0=-7.4, z1=6.0), STEPS=11, STAIR=dict(x0=9.0, x1=12.8, z0=6.8, n=8), FORE=dict(z1=-32.0, h=3.6, x0=6.0, x1=9.8, n=3, d=3.6),
         POOP=dict(z0=26.5, h=3.8, cabin=False, x0=9.0, x1=12.8, n=3, d=3.4),
         MASTS=((-37.0, 64.0), (-11.0, 73.0), (10.6, 61.0)), SAILS=((52.5, 24.5, 36, 40), (60.0, 30.0, 42, 46), (49.5, 20.0, 29, 32)), SPRIT=(23.5, -76.0), JIB=((51.5, -44.5), (23.8, -72.5), (24.0, -45.0)), HELM=30.6,
         BACK=((48.0, 13.0), (26.8, 43.0), (26.0, 13.0)), CANNONS=(-26.5, -18.0, -9.5, -1.0, 7.5), TOPBARRELS=((6.2, 14.0), (-6.2, 14.0)),
         LOWBARRELS=((-1, -21.0), (-1, -18.2), (1, -21.0), (1, -18.2), (1, 11.0), (1, 13.8), (-1, 11.0), (-1, 13.8)), LADDER=-14.9,
         SHROUDS=((-35.4, -33.4, -31.4), (-6.8, -5.3, -3.8), (10.4, 12.0, 13.6)), CLEWS=(-22.3, 3.3, 15.0), NEST=1),
  # kapal ke-7 (sketsa, terakhir untuk sekarang): 4 tiang, kabin depan, buritan berkabin dua tingkat, tangga kedua ke dek bawah (HATCH2, di dalam kabin buritan)
 7: dict(ID='Ship7', S=1.65, W=23.5, BOW=-53.5, STERN=40.2, DECK=6.0, KEEL=-9.6, FLOOR=-7.2, TOP=dict(z0=17.0, h=8.6, tilt=.965, cabin=True),
         ROOM=dict(f0=-34.0, f1=26.0, up=3.0), HATCH=dict(x=3.4, z0=-12.4, z1=1.2), STEPS=12, STAIR=dict(x0=8.8, x1=12.8, z0=7.6, n=8), FORE=dict(z1=-34.0, h=7.6, x0=5.2, x1=8.8, n=7, d=7.4, cabin=True),
         POOP=dict(z0=28.0, h=7.4, cabin=True, x0=8.8, x1=12.8, n=7, d=7.6, gallery=dict(door=(31.9, 34.4), z0=31.0, w=4.6)), HATCH2=dict(x=2.6, z0=28.4, z1=39.6),
         MASTS=((-41.0, 68.0), (-17.0, 79.0), (5.6, 74.0), (22.8, 66.0)), SAILS=((55.5, 24.5, 38, 42), (64.5, 32.0, 46, 50), (60.0, 28.5, 42, 46), (54.0, 19.0, 30, 33)), SPRIT=(27.0, -81.0), JIB=((54.5, -48.5), (27.3, -77.0), (27.5, -49.0)), HELM=32.6,
         BACK=((52.0, 24.6), (32.4, 47.5), (31.4, 24.6)), CANNONS=(-26.5, -18.7, -10.9, -3.1, 4.7, 12.5), TOPBARRELS=((6.1, 15.0), (-6.1, 15.0)),
         LOWBARRELS=((-1, -25.6), (-1, -22.8), (1, -25.6), (1, -22.8), (1, 6.6), (1, 9.4), (1, 12.2), (-1, 6.6), (-1, 9.4), (-1, 12.2)), LADDER=-15.9,
         SHROUDS=((-39.4, -37.4, -35.4), (-16.2, -14.8, -13.4), (7.4, 8.7, 10.0), (21.0, 22.6, 24.2)), CLEWS=(-22.6, .8, 15.2, 27.0), NEST=1),
}[HULL]
FORE = POOP = HATCH2 = None; globals().update(SPEC)
# Kapal ke-5 s.d. 7 dipanjangkan di bagian depan saja (user 2027-01-01): semua yang di depan CUT direnggangkan rata, haluan & tiangnya digeser utuh.
LONGER, CUT = {5: (7.0, -10.0), 6: (8.0, -9.5), 7: (8.0, -16.0)}.get(HULL, (0., 0.)); _B = BOW
def fwd(z): return z if z >= CUT or not LONGER else round(z - LONGER, 2) if z <= _B else round(CUT + (z - CUT) * (1 + LONGER / (CUT - _B)), 2)
if LONGER:
    BOW = fwd(BOW); ROOM['f0'] = fwd(ROOM['f0']); FORE['z1'] = fwd(FORE['z1']); MASTS = tuple((fwd(z), h) for z, h in MASTS); SPRIT = (SPRIT[0], fwd(SPRIT[1])); CANNONS = tuple(map(fwd, CANNONS)); LADDER = fwd(LADDER)
    m_ = MASTS[0][0] - [z for z, _ in SPEC['MASTS']][0]; JIB = tuple((y, fwd(z) if z <= _B else round(z + m_, 2)) for y, z in JIB)
    # barrel dek bawah: di tengah petak yang tidak bisa bocor (HOLES di lowerdeck_hold_plan.py)
    LOWBARRELS = {5: ((-1, -21.9), (-1, -19.1), (1, -16.6), (1, -13.8), (1, 9.8), (1, 12.6)), 6: tuple((s, z) for s in (-1, 1) for z in (-25.0, -22.2, 10.8, 13.6)), 7: tuple((s, z) for s in (-1, 1) for z in (-28.9, -26.1, 3.6, 6.4, 9.2))}[HULL]
    SHROUDS = tuple(tuple(round(z + a[0] - b[0], 2) for z in q) for q, a, b in zip(SHROUDS, MASTS, SPEC['MASTS'])); CLEWS = tuple(round(c + a[0] - b[0], 2) for c, a, b in zip(CLEWS, MASTS, SPEC['MASTS']))
# Tinggi geladak di atas air = kapal musuh selebar itu (Brigantine 7,6 / Galleon 9,8 / Man o' War 12,8; user 2027-01-01: jangan lebih tinggi dari kapal musuh).
# Angka geladak terhadap Part Hull tetap; yang bergerak garis air, lunas, & dek bawah. Dek bawah pendek ala Sea of Thieves: langit-langitnya diturunkan
# (rongga di bawah geladak kapal besar tidak terlihat), lantainya selalu BELOW stud di bawah garis air.
FREEBOARD, CEIL = {3: (7.5, 3.4), 4: (8.8, 3.3), 5: (9.8, 2.5), 6: (11.2, 1.6), 7: (12.8, 1.9)}[HULL]; BELOW = {6: 2.5, 7: 2.0}.get(HULL, 2.9)
SEA = round(DECK - FREEBOARD, 2); RAISE = round(-1.8 - SEA, 2); FLOOR = round(SEA - BELOW, 2); KEEL = round(SEA - (BELOW + .22 * (FREEBOARD + 1)) / .78, 2); ROOM['up'] = 2.4
JIB = [(0, *p) for p in JIB]; BACK = BACK and [(0, *p) for p in BACK]   # side sail: puncak, ujung tiang haluan, sudut belakang bawah
ROOF = DECK + TOP['h']       # muka geladak kemudi
TY = ROOF + POOP['h'] if POOP else ROOF          # geladak tertinggi (kemudi)
MID = .2 * BOW; Z0 = TOP['z0']                 # titik terlebar; awal kabin / geladak buritan
# Bentuk lambung ala Sea of Thieves (user 2027-01-01): geladak melengkung naik di kedua ujung, perut bulat, sisi atas menyempit,
# bawah buritan meruncing, sudut buritan membulat. INN = jarak dinding dek bawah dari kulit luar; ruangnya mengikuti lambung.
PROF = [(0., 0.), (.42, .02), (.68, .07), (.83, .14), (.915, .22), (.965, .32), (.99, .44), (1., .56), (.99, .70), (.962, .84), (.92, 1.)]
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
def chord(z, y):   # dinding dek bawah ala Sea of Thieves: GARIS LURUS nyaris tegak dari lantai ke langit-langit, di dalam lengkung lambung (bukan kulit lambungnya)
    a = floor(z); p, q = skin(z, a), skin(z, CEIL); f = (y - a) / (CEIL - a); return (max(p[0] + (q[0] - p[0]) * f, 0), y, p[2] + (q[2] - p[2]) * f)
def inner(z, y, s=1, gap=0.): return (s * max(chord(z, y)[0] - INN - gap, 0), y, z)   # dinding dek bawah (hanya tepat di tengah kapal; ujungnya: hollow)
@functools.lru_cache(None)
def ring(y, n=160):   # dinding dalam dek bawah setinggi y dari haluan ke buritan [(x, z)]: kulit luar digeser INN tegak lurus ke dalam, ikut condongnya kedua ujung
    P = [chord(BOW + (STERN - BOW) * (.4 * u + .6 * u * u * (3 - 2 * u)), y) for u in (i / n for i in range(n + 1))]; O = []
    for i, p in enumerate(P):
        a, b = P[max(i - 1, 0)], P[min(i + 1, n)]; L = math.hypot(b[0] - a[0], b[2] - a[2]) or 1; O.append((p[0] - INN * (b[2] - a[2]) / L, p[2] + INN * (b[0] - a[0]) / L))
    O = [o for o in O if o[1] <= chord(STERN, y)[2] - INN]; i = next(i for i, o in enumerate(O) if o[0] > 0); (a, p), (b, q) = O[max(i - 1, 0)], O[i]; f = -a / (b - a) if a < 0 else 0
    j = next((j for j in range(i + 1, len(O)) if O[j][0] <= 0), None); tail = []
    if j: (c, u), (d, v) = O[j - 1], O[j]; tail = [(0., u + (v - u) * c / (c - d))]
    return [(0., p + (q - p) * f)] + O[i:j] + tail
@functools.lru_cache(None)
def ends(y): return ring(y)[0][1], ring(y)[-1][1]   # z paling haluan & paling buritan dari ruangan setinggi y
def hollow(z, y):   # setengah lebar ruang dek bawah di z sebenarnya (0 = di luar ruangan)
    R = ring(round(y, 4)); z += 1e-9 if z <= R[0][1] else 0
    return max([a + (b - a) * (z - p) / max(q - p, 1e-9) for (a, p), (b, q) in zip(R, R[1:]) if p <= z <= q] or [R[-1][0] if 0 <= z - R[-1][1] < .01 else 0.])
def floor(z): return FLOOR + (ROOM['up'] if z < ROOM['f0'] or z > ROOM['f1'] else 0)   # dek bawah sepanjang lambung (user 2027-01-01): di kedua ujung lunas naik, jadi lantainya panggung setinggi `up`; f0..f1 = lantai datar utama
def rows(z):   # tinggi baris papan kulit: jatuh persis di tepi pita & lis, supaya cat Livery terpotong rapi
    k, t = keel(z), main(z); a, b = DECK - .65 - HB + lift(z), DECK - .65 + lift(z)
    return [k + (a - k) * f for f in ((0, .03, .08, .16, .27, .41, .57, .77, 1) if HULL < 6 else (0, .03, .07, .13, .21, .31, .42, .54, .68, .83, 1))] + [a + (b - a) * f for f in (.34, .67, 1)] + [b + (t - b) * f for f in (.5, 1)]
def wall(z, y, s=1, out=0.):   # dinding di atas lambung (kabin / geladak buritan)
    f = max(0, (y - main(z)) / (ROOF - main(z))); return (s * (skin(z, main(z))[0] * (1 - (1 - TOP['tilt']) * f) + out), y, lean(z, y))
GUNGAP = 1.75
FY = DECK + FORE['h'] if FORE else DECK; FZ = lean(FORE['z1'], FY) if FORE else None   # lantai geladak depan & tepi belakangnya
FCAB = bool(FORE and FORE.get('cabin')); GAL = POOP and POOP.get('gallery')
def foretop(z): return max(main(z), FY) if FCAB and z <= FORE['z1'] else main(z)   # tepi atas dinding haluan: kabin depan menaikkannya sampai lantai atapnya
def railtop(z):   # tinggi tutup pagar lambung. Di geladak depan paling rendah RAIL dari lantainya, lalu turun ke tinggi biasa sebelum celah meriam pertama
    y = main(z) + RAIL - WALL
    if not FORE: return y
    if FCAB: return max(y, FY + RAIL) if z <= FORE['z1'] else y   # kabin depan: pagar turun tegak di dinding belakangnya
    a, b = FORE['z1'] + .2, CANNONS[0] - GUNGAP; return max(y, FY + RAIL if z <= a else y + (max(FY + RAIL, main(a) + RAIL - WALL) - main(a) - RAIL + WALL) * max(0, (b - z) / (b - a)))
ZS = [BOW, BOW + .3, BOW + 1.3, BOW + 3.5, BOW + 6.5]
while ZS[-1] + 4.4 < Z0: ZS.append(round(ZS[-1] + 3.8, 2))
ZS += [Z0] + [round(Z0 + (STERN - Z0) * f, 2) for f in (.25, .5, .75, 1)]
CANNON_X = {z: round(min(skin(q, DECK)[0] for q in (z - 2, z + 2)) - .5 - 2.0, 2) for z in CANNONS}   # kereta meriam persis di belakang dinding pagar
BARRELS = [(x, DECK, z) for x, z in TOPBARRELS] + [(s * round(min(hollow(z + d, FLOOR) for d in (-1.3, 1.3)) - 1.85, 2), FLOOR, z) for s, z in LOWBARRELS]
ROOM['z0'], ROOM['z1'] = ends(CEIL); ROOM['x'] = max(p[0] for y in (-6, -4, -2, 0, 2, CEIL) for p in ring(y))   # ujung ruangan (di langit-langit, titik terpanjang) & setengah lebar terbesar
FIG = (0, DECK + 1.6, round(lean(BOW, DECK + 1.6) - .95, 2))   # FigureheadSlot
def gallery(n=3, m=14):   # balkon buritan kapal ke-7, sisi kanan, setinggi ROOF: [(titik di dinding, titik di tepi luar)] dari ujung depan sampai tengah buritan
    z0 = GAL['z0']; zs = [z0 + (STERN - z0) * (.5 * u + .5 * u * (2 - u)) for u in (i / m for i in range(m + 1))]; I = [wall(z, ROOF) for z in zs]; c = I[-1]; t = [b - a for a, b in zip(I[-2], c)]; a0 = math.atan2(-t[0], t[2]); out = []
    for i, p in enumerate(I):
        a, b = I[max(i - 1, 0)], I[min(i + 1, m)]; u, v = b[0] - a[0], b[2] - a[2]; L = math.hypot(u, v); e = (1, 0) if i == 0 else (v / L, -u / L)
        if i < m: out.append((p, (p[0] + e[0] * GAL['w'], ROOF, p[2] + e[1] * GAL['w'])))
    for i in range(n + 1): a = a0 + (math.pi / 2 - a0) * i / n; out.append((c, (c[0] + math.cos(a) * GAL['w'], ROOF, c[2] + math.sin(a) * GAL['w'])))
    return out + [((0., ROOF, c[2]), (0., ROOF, c[2] + GAL['w']))]
if __name__ == '__main__':
    r = ROOM; print(ID, 'panjang', round(lean(STERN, main(STERN)) - lean(BOW, main(BOW)), 1), 'lebar', 2 * W, 'geladak buritan', ROOF, 'fig', FIG, 'meriam', CANNON_X, 'barrel', BARRELS)
    print('dek bawah', r, 'ujung lantai panggung', ends(FLOOR + r['up'])); [print('dek bawah z', z, 'lantai', round(hollow(z, floor(z)), 1), 'tengah', round(hollow(z, -1), 1), 'langit', round(hollow(z, CEIL), 1), 'lunas', round(keel(z), 2)) for z in (r['z0'] + 2, r['f0'] - 4, r['f0'] + .1, -14, -7, 0, 7, r['f1'] - .1, r['f1'] + 4, r['z1'] - 2)]
    print('tangga ke dinding', round(skin(Z0, DECK)[0] - .5 - STAIR['x1'], 2), round(skin(STAIR['z0'], DECK)[0] - .5 - STAIR['x1'], 2), 'buritan', round(skin(STERN, main(STERN))[0], 1), round(skin(STERN, DECK)[0], 1), 'main', round(main(BOW), 1), round(main(Z0), 1), round(main(STERN), 1))
