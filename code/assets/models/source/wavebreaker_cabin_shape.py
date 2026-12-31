# Ukuran & kelengkungan Wavebreaker versi KABIN (tanpa dek bawah): satu sumber untuk sketsa dan model final.
# Relatif Part "Hull" (y=0 pusatnya, laut y=-1.8), haluan = -z, starboard = +x. Versi berbilge: wavebreaker_shape.py
import math
SEA = -1.8; DECK = 3.6; KEEL = -6.0; WALL = 1.0; RAIL = 2.7
BOW, STERN = -24.5, 19.0                        # di garis lunas; keduanya masih condong keluar
CABIN = dict(x=4.4, z0=6.0, z1=16.0, h=7.0)     # dinding luar & tinggi dalam
ROOF = DECK + CABIN['h'] + .4                   # muka atap (geladak kemudi)
DOOR = dict(x=2.3, h=6.0)
STAIR = dict(x0=-7.5, x1=-4.6, z0=1.0, z1=8.4, land=11.2, n=8)   # tangga luar di sisi port + bordes
MAST = (-5.0, 43.0); HELM = 7.6; CANNONS = (-10.2, -1.6)
BARRELS = ((3.0, 14.4), (-3.0, 14.4))           # di dalam kabin
PROF = [(0., 0.), (.52, .05), (.80, .20), (.95, .42), (1., .66), (1., .86), (.985, 1.)]
def half(z):
    if z < -5: return 8.5 * math.sin(max((z - BOW) / 19.5, 0) * math.pi / 2) ** .52
    return 8.5 - 1.7 * ((z + 5) / 24) ** 2.2
def keel(z): return KEEL + 5.6 * max(0, (-z - 9) / 15.5) ** 2.2 + 4.0 * max(0, (z - 6) / 13) ** 1.9
def main(z): return DECK + WALL + 2.1 * max(0, (-z - 6) / 18.5) ** 1.7 + 1.0 * max(0, (z - 8) / 11) ** 1.5
def lean(z, y):
    f = max(0, min(1.25, (y - KEEL) / (DECK + WALL - KEEL)))
    return z - 1.6 * max(0, (-z - 15) / 9.5) ** 1.4 * f ** 1.5 + 1.6 * max(0, (z - 11) / 8) ** 1.4 * f ** 1.3
def width(h):
    for (a, p), (b, q) in zip(PROF, PROF[1:]):
        if h <= q: return a + (b - a) * (h - p) / (q - p)
    return PROF[-1][0]
def skin(z, y, s=1, out=0.):
    k, t = keel(z), main(z); return (s * (half(z) * width(max(0, min(1, (y - k) / (t - k)))) + out), y, lean(z, y))
def sect(z, s): k, t = keel(z), main(z); return [(s * half(z) * a, k + (t - k) * b, lean(z, k + (t - k) * b)) for a, b in PROF]
ZS = [BOW, -24.2, -23.2, -21, -18.5, -15.5, -12.5, -9, -5, -1, 3, 7, 10, 13, 16, STERN]
if __name__ == '__main__':
    print('panjang', lean(STERN, main(STERN)) - lean(BOW, main(BOW)), 'lebar', 2 * half(-5))
    print('jarak bebas meriam ke dinding', [round(skin(z, DECK)[0], 2) for z in CANNONS], 'lorong samping kabin', [round(skin(z, DECK)[0] - .3 - CABIN['x'], 2) for z in (6, 11, 16)])
