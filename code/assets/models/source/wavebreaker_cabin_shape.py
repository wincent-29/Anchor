# Ukuran & kelengkungan Wavebreaker versi KABIN (tanpa dek bawah): satu sumber untuk sketsa dan model final.
# Relatif Part "Hull" (y=0 pusatnya, laut y=-1.8), haluan = -z, starboard = +x. Versi berbilge: wavebreaker_shape.py
import math
SEA = -1.8; DECK = 3.6; KEEL = -6.0; WALL = 1.0; RAIL = 2.7
BOW, STERN = -26.0, 20.5                        # di garis lunas; keduanya masih condong keluar
CABIN = dict(z0=7.5, h=7.0, tilt=.965)          # selebar lambung sampai ujung buritan (user rev 2); tilt = dinding condong ke dalam
ROOF = DECK + CABIN['h'] + .4                   # muka atap (geladak kemudi)
DOOR = dict(x=2.5, h=6.0)
STAIR = dict(x0=-9.0, x1=-5.6, z0=-.9, n=8)     # tangga luar di depan kabin, sisi port, naik sampai z0 kabin
MAST = (-7.4, 43.0); HELM = 10.4; CANNONS = (-12.6, -4.0)
BARRELS = ((5.6, 17.6), (-5.6, 17.6))           # di dalam kabin
JIB = ((0, 34.0, -14.4), (0, 12.8, -39.0), (0, 13.0, -14.8))   # side sail: puncak, ujung tiang haluan, sudut belakang bawah
PROF = [(0., 0.), (.52, .05), (.80, .20), (.95, .42), (1., .66), (1., .86), (.985, 1.)]
def half(z):
    if z < -5: return 10.5 * math.sin(max((z - BOW) / 21, 0) * math.pi / 2) ** .52
    return 10.5 - 1.7 * ((z + 5) / 25.5) ** 2.2
def keel(z): return KEEL + 5.6 * max(0, (-z - 10) / 16) ** 2.2 + 4.0 * max(0, (z - 7) / 13.5) ** 1.9
def main(z): return DECK + WALL + 2.1 * max(0, (-z - 7) / 19) ** 1.7 + 1.0 * max(0, (z - 9) / 11.5) ** 1.5
def lean(z, y):
    f = max(0, min(1.25, (y - KEEL) / (DECK + WALL - KEEL)))
    return z - 1.6 * max(0, (-z - 16) / 10) ** 1.4 * f ** 1.5 + 1.6 * max(0, (z - 12.5) / 8) ** 1.4 * f ** 1.3
def width(h):
    for (a, p), (b, q) in zip(PROF, PROF[1:]):
        if h <= q: return a + (b - a) * (h - p) / (q - p)
    return PROF[-1][0]
def skin(z, y, s=1, out=0.):
    k, t = keel(z), main(z); return (s * (half(z) * width(max(0, min(1, (y - k) / (t - k)))) + out), y, lean(z, y))
def sect(z, s): k, t = keel(z), main(z); return [(s * half(z) * a, k + (t - k) * b, lean(z, k + (t - k) * b)) for a, b in PROF]
ZS = [BOW, -25.7, -24.7, -22.5, -20, -17, -14, -10, -6, -2, 3, CABIN['z0'], 10.5, 13.5, 17, STERN]
def wall(z, y, s=1, out=0.):   # dinding kabin: sambungan lambung dari pagar sampai atap
    f = (y - main(z)) / (ROOF - main(z)); return (s * (skin(z, main(z))[0] * (1 - (1 - CABIN['tilt']) * f) + out), y, lean(z, y))
GUNGAP = 1.75   # setengah lebar bukaan pagar di moncong meriam
CANNON_X = {z: round(min(skin(q, DECK)[0] for q in (z - 2, z + 2)) - .5 - 2.0, 2) for z in CANNONS}   # kereta meriam persis di belakang dinding pagar
if __name__ == '__main__':
    print('panjang', lean(STERN, main(STERN)) - lean(BOW, main(BOW)), 'lebar', 2 * half(-5))
    print('jarak bebas meriam ke dinding', [round(skin(z, DECK)[0], 2) for z in CANNONS], 'dalam kabin', [round(2 * (skin(z, DECK)[0] - .4), 1) for z in (8, 13, 20)], 'tangga ke lambung', round(skin(0, DECK)[0] - .3 + STAIR['x0'], 2))
