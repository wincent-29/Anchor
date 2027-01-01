# Tata letak dek bawah (tanpa Blender): gading, lubang lambung, lentera, dekor, tangga. Dipakai model (lowerdeck_hold.py), perakit Studio
# (lowerdeck_ship_luau.py), & pemeriksa jalur (lowerdeck_hold_check.py), jadi mesh, kolisi, dan lampunya selalu cocok.
# Dekor sengaja sedikit & menempel dinding: ruangan ini nanti arena musuh kabut (user 2027-01-01). Jalur tengah harus lega.
#   Di dinding (di atas perut lambung, di luar jangkauan pemain, tanpa kolisi): hammock, tools, sailroll, pegs, shelf.
#   Di lantai (ber-kolisi, FURNITURE): balls, crates, sacks, chest, table.
from lowerdeck_ship_shape import *
F0, F1, UP = ROOM['f0'], ROOM['f1'], ROOM['up']; PLAT = FLOOR + UP; TRUNK = .92 * (W / 10.5) ** .7; RISE = .6; TREAD = .95
FOOT = HATCH['z0'] + {5: 1.3}.get(HULL, 0)   # kaki tangga utama; kapal ke-5: dimajukan supaya tiang tidak menghadang
NB = {3: 8, 4: 10, 5: 11}[HULL]; RIBS = [F0 + (F1 - F0) * i / NB for i in range(NB + 1)]; BAY = (F1 - F0) / NB; bay = lambda i: F0 + BAY * (i + .5)
HOLES = {3: {-1: (1, 3, 5, 7), 1: (1, 2, 4, 6)}, 4: {-1: (1, 3, 5, 7, 8), 1: (1, 2, 4, 6, 8)}, 5: {-1: (1, 3, 4, 6, 8, 9), 1: (1, 2, 4, 6, 7, 9)}}[HULL]   # petak antar gading yang bisa bocor
HOLEY = FLOOR + 3.2
WALLDECOR = {3: [('pegs', -1, 0), ('hammock', -1, 4), ('tools', 1, 3), ('sailroll', 1, 5), ('shelf', 1, 7)],
             4: [('pegs', -1, 0), ('sailroll', -1, 4), ('hammock', -1, 9), ('hammock', 1, 3), ('tools', 1, 5), ('shelf', 1, 9)],
             5: [('pegs', -1, 0), ('hammock', -1, 7), ('shelf', -1, 10), ('hammock', 1, 0), ('sailroll', 1, 5), ('tools', 1, 10)]}[HULL]
SIZE = dict(balls=(1.5, 1.5, 4.0), crates=(2.4, 2.4, 2.4), crates2=(2.4, 4.3, 2.4), sacks=(1.9, 1.6, 3.8), chest=(3.0, 2.0, 1.7), table=(2.3, 2.5, 3.6))   # x, tinggi, z
AFT = max(z / 10 for z in range(200, 400) if hollow(z / 10 + .85, PLAT) > 1.75)   # peti harta: sejauh mungkin ke buritan
SPOTS = {3: [('balls', -1, bay(6)), ('crates', -1, -24.6), ('table', 1, 20.2), ('chest', 0, AFT)],
         4: [('balls', -1, bay(6)), ('sacks', 1, -30.0), ('table', 1, 24.6), ('crates2', -1, 24.0), ('chest', 0, AFT)],
         5: [('balls', -1, bay(5)), ('crates2', 1, -39.4), ('sacks', -1, -33.6), ('table', -1, 29.0), ('crates', 1, 28.0), ('chest', 0, AFT)]}[HULL]
def spot(kind, s, z):   # rapat ke dinding sisi s, berjarak dari gading
    w, h, d = SIZE[kind]; x = s and s * (min(hollow(z + e * d / 2, floor(z)) for e in (-1, 1)) - .55 - w / 2); return kind, (x, floor(z), z), (w, h, d)
FURNITURE = [spot(*p) for p in SPOTS]
STAIRS = [(F0, 1, min(hollow(F0, FLOOR) - .45, 4.6)), (F1, -1, min(hollow(F1, FLOOR) - .45, 4.6))]; NS = round(UP / RISE) - 1; RUN = NS * TREAD   # undakan ke panggung: (z tepi panggung, arah ke lantai utama, setengah lebar)
def wz(s, y):   # z "nominal" -> z sebenarnya: di panggung, garis tegak ikut condong haluan / buritan; di lantai utama tegak lurus
    a, b = ends(y); return F0 - (F0 - s) * (F0 - a) / (F0 - ROOM['z0']) if s < F0 else F1 + (s - F1) * (b - F1) / (ROOM['z1'] - F1) if s > F1 else s
def wp(s, y, side=1, gap=0.): z = wz(s, y); return (side * max(hollow(z, y) - gap, 0), y, z)
def at_end(e, f): return F0 + (ROOM['z0'] - F0) * f if e < 0 else F1 + (ROOM['z1'] - F1) * f   # f = 0 tepi panggung .. 1 ujung
ENDRIBS = [at_end(-1, f) for f in {3: (.3, .6), 4: (.27, .54, .8), 5: (.22, .44, .66, .86)}[HULL]] + [at_end(1, f) for f in {3: (.38, .74), 4: (.36, .7), 5: (.36, .7)}[HULL]]
# Jarak antar lentera ±9-15 stud: kolam cahaya berselang dengan gelap (user: remang).
# lentera: (x, y pusat kaca, z, besar). Berselang-seling kiri-kanan, tergantung di balok gading; satu di tiap ujung ruangan.
_L = lambda i, s: (s * round(.6 * hollow(RIBS[i], CEIL), 2), CEIL - 1.75, RIBS[i], .8 if HULL < 5 else .9)
LAMPS = [_L(i, -1 if j % 2 else 1) for j, i in enumerate({3: (1, 3, 5, 7), 4: (1, 3, 5, 7, 9), 5: (1, 4, 7, 10)}[HULL])]
if HULL == 5: LAMPS.append((round(-.6 * hollow(ENDRIBS[0], CEIL), 2), CEIL - 1.55, ENDRIBS[0], .7))   # panggung depannya panjang
LAMPS += [(0, CEIL - 1.55, z, .7) for z in (ENDRIBS[2 if HULL == 5 else 1], ENDRIBS[-1])]
if __name__ == '__main__':
    print(ID, 'petak', round(BAY, 2), 'gading', [round(z, 1) for z in RIBS], 'undakan', STAIRS, RUN, 'kaki tangga', FOOT); print('lentera', LAMPS); print('dekor', FURNITURE)
