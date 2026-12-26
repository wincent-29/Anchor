# Tekstur kapal Pirate (dipakai d1-d4) -> ../textures_pirate_ship/.   python pirate_ship_tex.py
# PiShipWood 1024 = kayu kapal berlapis ter (urutan baris sama dengan SkShipWood).
# PiShipTrim 1024 = 8 baris: besi tempa, layar merah kusam, peralihan merah -> jelaga, kain layar / tanduk / gigi, karat, tali, hitam (rongga & bendera), layar berjelaga.
# PiShipGear 1024 = 8 baris: baja, kulit, kain hitam, bulu gelap, bulu terang, kulit banteng, cat merah terkelupas, kain biru.
from enemy_ship_tex_kit import *
OUT = M + '/textures_pirate_ship'; os.makedirs(OUT, exist_ok=True)
def metal(hi, lo, rough): return row(hi, lo, .45 + .35 * noise(26, 16) + .15 * noise(3, 3), noise(3, 3) * .5 + noise(14, 10), .25, rough + noise(10, 8) * .06)
tw = np.sin(2 * np.pi * (np.arange(N)[None] / 32 + v * 4)); rope = row((158, 134, 98), (100, 82, 58), .45 + .3 * tw + .15 * noise(8, 8), tw * 1.5, .8, .93 + 0 * v)
void = row((34, 31, 34), (22, 20, 23), .5 + .4 * noise(30, 20), noise(30, 20), .2, .96 + 0 * v)
dry, wet = sail((138, 45, 42), (106, 33, 34)), sail((70, 29, 30), (46, 21, 23))
TRIM = [metal((104, 106, 112), (68, 70, 76), .62), dry, blend(dry, wet), soft((192, 178, 150), (152, 138, 112), 20, 12), soft((132, 90, 64), (92, 60, 44), 22, 14), rope, void, wet]
def paint():   # cat merah terkelupas: kayu di bawahnya terlihat, batasnya bergerigi
    a, b = soft((132, 40, 36), (100, 30, 30), 26, 12), soft((74, 62, 54), (56, 47, 42), 40, 5); m = np.clip((noise(34, 16) + .45 * noise(7, 6) - .52) / .05, 0, 1)[..., None]; return a[0] * (1 - m) + b[0] * m, a[1], a[2]
GEAR = [metal((150, 155, 163), (108, 113, 122), .50), soft((122, 84, 58), (86, 57, 40), 24, 14, .8, .80, .18), sail((48, 45, 49), (31, 29, 33)), leaf((66, 63, 70), (40, 38, 44)), leaf((104, 99, 104), (70, 67, 73)), soft((108, 72, 55), (74, 48, 38), 30, 10, .8, .84), paint(), sail((80, 100, 122), (56, 72, 90))]
save(TRIM, OUT + '/PiShipTrim'); save(GEAR, OUT + '/PiShipGear')
TONE = [(72, 60, 52), (64, 53, 47), (79, 66, 57), (138, 108, 82), (128, 100, 75), (42, 35, 33), (36, 30, 29), (52, 44, 40)]
wood(TONE, (56, 46, 40), OUT + '/PiShipWood')
