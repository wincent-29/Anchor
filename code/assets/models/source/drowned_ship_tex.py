# Tekstur kapal Drowned (dipakai d1-d4) -> ../textures_drowned_ship/.   python drowned_ship_tex.py
# DrShipWood 1024 = kayu kapal diwarnai ulang jadi kayu terendam hijau keabu-abuan (urutan baris sama dengan SkShipWood).
# DrShipTrim 1024 = 8 baris: besi, layar, peralihan layar -> lumut (batasnya di gambar supaya tidak kotak-kotak), teritip / tanduk / gigi, karat, tali, gelap (rongga), layar berlumut.
# DrShipSea 1024 = 8 baris: rumput laut, rumput laut muda, lumut, karang, karang muda, cangkang, kulit ikan laut dalam, kulit ikan terang.
from enemy_ship_tex_kit import *
OUT = M + '/textures_drowned_ship'; os.makedirs(OUT, exist_ok=True)
iron = row((92, 98, 98), (58, 66, 66), .45 + .35 * noise(26, 16) + .15 * noise(3, 3), noise(3, 3) * .5 + noise(14, 10), .25, .66 + noise(10, 8) * .06)
tw = np.sin(2 * np.pi * (np.arange(N)[None] / 32 + v * 4)); rope = row((142, 132, 98), (88, 82, 58), .45 + .3 * tw + .15 * noise(8, 8), tw * 1.5, .8, .93 + 0 * v)
void = row((22, 28, 30), (13, 17, 19), .5 + .4 * noise(30, 20), noise(30, 20), .2, .96 + 0 * v)
dry, wet = sail((148, 163, 138), (112, 130, 108)), sail((88, 116, 82), (58, 84, 58))
mix = blend(dry, wet)
TRIM = [iron, dry, mix, soft((204, 197, 174), (160, 152, 130), 20, 12), soft((142, 90, 58), (100, 60, 40), 22, 14), rope, void, wet]
def shell():   # garis tumbuh melintang + bintik pucat
    x = np.arange(N)[None] * np.ones((R, 1)); g = np.sin(2 * np.pi * (x / 64 + .22 * noise(40, 20))); sp = np.clip(noise(7, 7) * 1.6 - .75, 0, 1); c, n, r = row((150, 76, 60), (92, 44, 40), .45 + .34 * noise(40, 24) - .22 * g, g * .9 + noise(9, 7) * .3, .9, .60 + .05 * noise(20, 14)); return c * (1 - sp[..., None] * .55) + np.array((206, 150, 118)) / 255 * sp[..., None] * .55, n, r
SEA = [leaf((82, 112, 48), (52, 78, 32)), leaf((122, 142, 66), (86, 106, 46)), soft((86, 112, 56), (56, 80, 38), 14, 10, 1., .92, .2), soft((182, 84, 72), (138, 58, 52), 24, 14), soft((214, 132, 100), (174, 98, 74), 24, 14),
       shell(), soft((58, 86, 100), (38, 60, 74), 30, 16, .6, .6), soft((98, 130, 144), (68, 98, 112), 30, 14, .6, .62)]
save(TRIM, OUT + '/DrShipTrim'); save(SEA, OUT + '/DrShipSea')
TONE = [(92, 104, 97), (84, 97, 91), (100, 111, 102), (134, 134, 112), (126, 127, 107), (58, 67, 63), (51, 60, 57), (66, 78, 68)]
wood(TONE, (80, 102, 62), OUT + '/DrShipWood')
