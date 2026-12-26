# Tekstur kapal Pirate (dipakai d1-d4) -> ../textures_pirate_ship/.   python pirate_ship_tex.py
# PiShipWood 1024 = kayu merah gelap (urutan baris sama dengan SkShipWood).
# PiShipTrim 1024 = 8 baris: besi tempa, layar merah kusam (juga baris 2 & 7), tanduk / gigi / lambang, karat, tali, hitam (rongga & bendera).
# PiShipGear 1024 = 8 baris: baja, kulit banteng, kayu merah; sisanya mengulang kayu merah.
from enemy_ship_tex_kit import *
OUT = M + '/textures_pirate_ship'; os.makedirs(OUT, exist_ok=True)
def metal(hi, lo, rough): return row(hi, lo, .45 + .35 * noise(26, 16) + .15 * noise(3, 3), noise(3, 3) * .5 + noise(14, 10), .25, rough + noise(10, 8) * .06)
tw = np.sin(2 * np.pi * (np.arange(N)[None] / 32 + v * 4)); rope = row((158, 134, 98), (100, 82, 58), .45 + .3 * tw + .15 * noise(8, 8), tw * 1.5, .8, .93 + 0 * v)
void = row((34, 31, 34), (22, 20, 23), .5 + .4 * noise(30, 20), noise(30, 20), .2, .96 + 0 * v)
dry = sail((138, 45, 42), (106, 33, 34))
TRIM = [metal((104, 106, 112), (68, 70, 76), .62), dry, dry, soft((192, 178, 150), (152, 138, 112), 20, 12), soft((132, 90, 64), (92, 60, 44), 22, 14), rope, void, dry]
red = soft((132, 42, 36), (106, 33, 31), 46, 5)
GEAR = [metal((150, 155, 163), (108, 113, 122), .50), soft((108, 72, 55), (74, 48, 38), 30, 10, .8, .84)] + [red] * 6
save(TRIM, OUT + '/PiShipTrim'); save(GEAR, OUT + '/PiShipGear')
TONE = [(100, 52, 42), (90, 46, 38), (108, 58, 46), (144, 104, 78), (134, 95, 71), (48, 31, 29), (41, 27, 26), (70, 38, 33)]
wood(TONE, (66, 35, 30), OUT + '/PiShipWood')
