# Ukuran & kelengkungan kapal pemain ke-3 & ke-4 (berdek bawah): satu sumber untuk sketsa dan model final.
# Relatif Part "Hull" (y=0 pusatnya, laut y=-1.8), haluan = -z, starboard = +x. Pilih kapal: variabel lingkungan HULL=3 / 4
import math, os
HULL = int(os.environ.get('HULL', 3)); SEA = -1.8; WALL = 1.0; RAIL = 2.7
SPEC = {
 3: dict(W=12.5, BOW=-33.5, STERN=26.5, DECK=4.2, KEEL=-7.2, FLOOR=-5.5, TOP=dict(z0=12.0, h=3.2, tilt=.985, cabin=False),   # geladak buritan naik
         ROOM=dict(x=8.0, z0=-18.0, z1=13.0), HATCH=dict(x=2.8, z0=-6.5, z1=3.5), STEPS=9, STAIR=dict(x0=7.4, x1=11.0, z0=7.6, n=3),
         MASTS=((-13.5, 48.0), (7.5, 41.0)), SAILS=((38.5, 20.0, 26, 30), (32.5, 15.5, 20, 23)), SPRIT=(14.0, -50.0), JIB=((38.0, -20.5), (14.4, -47.5), (14.6, -21.0)), HELM=17.0,
         CANNONS=(-20.0, -10.0, 0.0), TOPBARRELS=((4.6, 10.2), (-4.6, 10.2)), LOWBARRELS=((6.3, -16.0), (-6.3, -16.0)), HAMMOCKS=(5.9,), LADDER=-26.0),
 4: dict(W=15.5, BOW=-41.0, STERN=32.0, DECK=5.0, KEEL=-8.0, FLOOR=-6.0, TOP=dict(z0=15.5, h=8.4, tilt=.965, cabin=True),    # kabin selebar lambung
         ROOM=dict(x=10.2, z0=-23.0, z1=18.0), HATCH=dict(x=3.2, z0=-10.5, z1=.5), STEPS=10, STAIR=dict(x0=10.2, x1=14.0, z0=6.0, n=8),
         MASTS=((-19.0, 56.0), (6.0, 60.0)), SAILS=((45.5, 22.5, 32, 36), (49.0, 24.0, 32, 36)), SPRIT=(18.5, -61.0), JIB=((45.0, -27.0), (18.8, -58.0), (19.0, -27.5)), HELM=20.0,
         CANNONS=(-26.0, -16.5, -7.0, 2.5), TOPBARRELS=((6.0, 13.6), (-6.0, 13.6)), LOWBARRELS=((8.6, -21.0), (-8.6, -21.0), (8.6, -17.6), (-8.6, -17.6)), HAMMOCKS=(-8.0, 8.0), LADDER=-32.0),
}[HULL]
globals().update(SPEC); JIB = [(0, *p) for p in JIB]   # side sail: puncak, ujung tiang haluan, sudut belakang bawah
CEIL = DECK - .8; ROOF = DECK + TOP['h']       # langit-langit dek bawah; muka geladak kemudi
MID = .2 * BOW; Z0 = TOP['z0']                 # titik terlebar; awal kabin / geladak buritan
PROF = [(0., 0.), (.62, .015), (.80, .09), (.92, .26), (1., .55), (1., .8), (.985, 1.)]
def half(z):
    if z < MID: return W * math.sin(max((z - BOW) / (MID - BOW), 0) * math.pi / 2) ** .5
    return W * (1 - .16 * ((z - MID) / (STERN - MID)) ** 2.2)
def ramp(z, a, end): return max(0, (abs(z) - a * abs(end)) / ((1 - a) * abs(end))) if z * end > 0 else 0
def keel(z): return KEEL + 6.4 * ramp(z, .57, BOW) ** 2.3 + 4.4 * ramp(z, .64, STERN) ** 1.8
def main(z): return DECK + WALL + .19 * W * ramp(z, .25, BOW) ** 1.7 + 1.0 * ramp(z, Z0 / STERN, STERN) ** 1.5
def lean(z, y):
    f = max(0, min(1.3, (y - KEEL) / (DECK + WALL - KEEL))); return z - .16 * W * ramp(z, .62, BOW) ** 1.4 * f ** 1.5 + .15 * W * ramp(z, .6, STERN) ** 1.4 * f ** 1.3
def width(h):
    for (a, p), (b, q) in zip(PROF, PROF[1:]):
        if h <= q: return a + (b - a) * (h - p) / (q - p)
    return PROF[-1][0]
def skin(z, y, s=1, out=0.):
    k, t = keel(z), main(z); return (s * (half(z) * width(max(0, min(1, (y - k) / (t - k)))) + out), y, lean(z, y))
def sect(z, s): k, t = keel(z), main(z); return [(s * half(z) * a, k + (t - k) * b, lean(z, k + (t - k) * b)) for a, b in PROF]
def wall(z, y, s=1, out=0.):   # dinding di atas lambung (kabin / geladak buritan)
    f = max(0, (y - main(z)) / (ROOF - main(z))); return (s * (skin(z, main(z))[0] * (1 - (1 - TOP['tilt']) * f) + out), y, lean(z, y))
ZS = [BOW, BOW + .3, BOW + 1.3, BOW + 3.5, BOW + 6.5]
while ZS[-1] + 4.4 < Z0: ZS.append(round(ZS[-1] + 3.8, 2))
ZS += [Z0] + [round(Z0 + (STERN - Z0) * f, 2) for f in (.25, .5, .75, 1)]
if __name__ == '__main__':
    r = ROOM; print('panjang', round(lean(STERN, main(STERN)) - lean(BOW, main(BOW)), 1), 'lebar', 2 * W, 'dek bawah', 2 * r['x'], 'x', r['z1'] - r['z0'], 'tinggi', CEIL - FLOOR, 'geladak buritan', ROOF)
    for z in (r['z0'], (r['z0'] + r['z1']) / 2, r['z1']): print(z, 'sisa lebar di lantai', round(skin(z, FLOOR)[0] - .5 - r['x'], 2), 'lunas', round(keel(z), 2))
    print('meriam: setengah lebar', [round(skin(z, DECK)[0], 1) for z in CANNONS], 'tangga ke lambung', round(skin(Z0, DECK)[0] - .3 - STAIR['x1'], 2), 'stern', round(skin(STERN, main(STERN))[0], 1))
