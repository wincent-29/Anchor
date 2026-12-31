# Ukuran & kelengkungan StarterShip: satu sumber untuk sketsa dan model final.
# Relatif Part "Hull" (y=0 pusatnya, laut y=-1.8), haluan = -z, starboard = +x.
import math
BARREL = (3.5, -10)   # sama dengan ResourcesConfig.ShipBarrelOffset
DECK = 3.5; CZ = 5.0; MAST = -2.0; HELM = 11.0; RAIL = 2.6; GAP = 1.9; CANNON_X = 3.5   # meriam: ShipsConfig.Cannons
def half(z):      # setengah lebar geladak
    if z < -4: t = (z + 22) / 18; return 6.4 * math.sin(max(t, 0) * math.pi / 2) ** .62
    return 6.4 - 1.5 * ((z + 4) / 21) ** 2.2
def sheer(z): return DECK + RAIL + (1.9 * max(0, (-z - 4) / 18) ** 1.8) + .9 * max(0, (z - 6) / 11) ** 1.6
def keel(z): return -5 + (5.2 * max(0, (-z - 12) / 10) ** 2)
ZS = [-22, -21.5, -20.4, -18.5, -16, -13, -10, -7, -4, -1, 2, CZ - GAP, CZ + GAP, 10, 13.5, 17]
PROF = [(0., 0.), (.42, .07), (.76, .28), (.93, .52), (1.0, .76), (.985, 1.)]   # (lebar, tinggi 0..1)
def sect(z, s): w = half(z); k = keel(z); t = sheer(z); return [(s * w * a, k + (t - k) * b, z) for a, b in PROF]
