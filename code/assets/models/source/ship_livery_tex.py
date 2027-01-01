# Tekstur cat Livery: Hull_<set>_{Color,Normal,Roughness} = ShipWood yang diwarnai ulang (vault Ref_Ship_Livery).
# 8 baris: 0 kayu polos, 1 lambung bawah, 2 lambung atas & kabin, 3 geladak, 4 pita, 5-6 lis, 7 bawah air. Pembagian muka ke baris: ship_livery.py repaint().
#   python ship_livery_tex.py <folder hasil> <folder textures_ship>
import sys
import numpy as np
from PIL import Image
OUT, SRC = sys.argv[1:3]
WOOD, DECK, T1, T2 = '966A45', 'B58D61', '5E402D', '563A29'
# (warna, serat 0..1, cat?). Biru & krem sudah dikoreksi: cahaya langit game mendorong semua warna ke biru, jadi navy ditulis hampir abu-abu.
SETS = dict(
    ironbound=[(WOOD, .75, 0), ('80593A', .8, 0), ('80593A', .8, 0), (DECK, .75, 0), ('80593A', .8, 0), ('4A3426', .75, 0), ('423024', .75, 0), ('4A3A2E', .65, 0)],
    navalbrass=[(WOOD, .75, 0), ('7A5436', .8, 0), ('7A5436', .8, 0), (DECK, .75, 0), ('C6A473', .55, 1), ('4B3325', .75, 0), ('432D21', .75, 0), ('46362B', .65, 0)],
    gilded=[('86593C', .75, 0), ('68462F', .8, 0), ('41474F', .55, 1), (DECK, .75, 0), ('68462F', .8, 0), ('43291D', .75, 0), ('3B241A', .75, 0), ('3A2C24', .65, 0)],
    # Set tematik: cat penuh. Marlin = punggung biru laut, perut gading, lambung bawah navy
    # Ironshell = punggung hijau laut kusam, pita gading, lambung bawah gelap kehijauan
    turtle=[('86593C', .75, 0), ('35382F', .55, 1), ('535F45', .55, 1), (DECK, .75, 0), ('C2AE84', .5, 1), ('4A3223', .75, 0), ('422C1F', .75, 0), ('33302A', .65, 0)],
    marlin=[('86593C', .75, 0), ('33393F', .55, 1), ('40565D', .55, 1), (DECK, .75, 0), ('C4B08A', .5, 1), ('4A3223', .75, 0), ('422C1F', .75, 0), ('33302C', .65, 0)],
    # Reefshark = punggung abu gunmetal hangat, pita gading tua, lambung bawah teal nyaris hitam
    shark=[('86593C', .75, 0), ('2B3331', .45, 1), ('59554D', .32, 1), (DECK, .75, 0), ('BCA982', .45, 1), ('3E2D22', .75, 0), ('36271D', .75, 0), ('2B2A27', .65, 0)],
    # Ramhorn = punggung oker kulit samak, pita gading tua, lambung bawah cokelat sangat gelap
    ram=[('86593C', .75, 0), ('38291C', .45, 1), ('936D37', .08, 1), (DECK, .75, 0), ('B79E72', .45, 1), ('3F2C1D', .75, 0), ('38271A', .75, 0), ('2F2923', .65, 0)],
)
# Lionheart = punggung marun kusam bercat tebal, pita gading tua, lambung bawah cokelat gelap (bukan kayu merah polos kapal Pirate)
SETS['lion'] = [('86593C', .75, 0), ('35261B', .45, 1), ('63291D', .10, 1), (DECK, .75, 0), ('BBA377', .45, 1), ('3F2C1D', .75, 0), ('38271A', .75, 0), ('2F2923', .65, 0)]
# Sea Eagle = punggung hitam arang hangat (papan tetap terbaca), pita gading tua, lambung bawah cokelat sangat gelap
SETS['eagle'] = [('86593C', .75, 0), ('2A1C13', .50, 1), ('352C24', .50, 1), (DECK, .75, 0), ('BDA97E', .45, 1), ('3A291C', .75, 0), ('33251A', .75, 0), ('2D2722', .65, 0)]
# Ember Bull = punggung arang hangat, pita merah hangus (retakan bara), lambung bawah nyaris hitam
SETS['bull'] = [('86593C', .75, 0), ('231C18', .50, 1), ('3C332D', .45, 1), (DECK, .75, 0), ('4A1F17', .40, 1), ('33251A', .75, 0), ('2C2018', .75, 0), ('2A2420', .65, 0)]
# Lantern Maiden = punggung biru malam kusam, pita navy gelap (jendela kuning), lambung bawah cokelat sangat gelap
SETS['lantern'] = [('86593C', .75, 0), ('2B221C', .50, 1), ('3B4752', .45, 1), (DECK, .75, 0), ('252C34', .40, 1), ('3E2C1E', .75, 0), ('36271A', .75, 0), ('2D2722', .65, 0)]
src = np.asarray(Image.open(f'{SRC}/ShipWood_Color.png').convert('RGB'), float); N = src.shape[1]; H = src.shape[0] // 8; rng = np.random.default_rng(5)
def noise(sx, sy):
    f = np.fft.fft2(rng.standard_normal((H, N))); y = np.fft.fftfreq(H)[:, None]; x = np.fft.fftfreq(N)[None]
    a = np.real(np.fft.ifft2(f * np.exp(-2 * np.pi ** 2 * ((x * sx) ** 2 + (y * sy) ** 2)))); return np.clip(a / (a.std() * 2.5), -1, 1)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float); e = np.minimum(np.arange(H), np.arange(H)[::-1])[:, None]; SEAM = np.where(e < 4, .5, np.where(e < 7, .8, 1))[..., None]
for name, rows in SETS.items():
    out = []
    for i, (c, g, paint) in enumerate(rows):
        lum = src[H * i:][:H].mean(2); core = lum[8:-8].mean(); a = rgb(c) * (1 + (np.clip(lum / core, .55, 1.4) - 1) * g)[..., None]
        if paint:   # cat pudar: awan halus, aus di tepi papan sampai kayunya sedikit terlihat
            wear = np.clip((noise(38, 5) * .8 + np.exp(-(e - 7) / 7.) * 1.0 - .62) * 2.2, 0, 1) * .5; a *= (1 + noise(60, 26) * .05)[..., None]; a = a * (1 - wear[..., None]) + rgb('8A6446') * wear[..., None]
        out.append(a * SEAM)
    Image.fromarray(np.clip(np.concatenate(out), 0, 255).round().astype('uint8')).save(f'{OUT}/Hull_{name}_Color.png')
    for n in ('Normal', 'Roughness'): Image.open(f'{SRC}/ShipWood_{n}.png').save(f'{OUT}/Hull_{name}_{n}.png')
# Ramhorn: serat timbul di baris cat atas diredam supaya oker terbaca cat tebal, bukan kayu; celah papan tetap
n = np.asarray(Image.open(f'{OUT}/Hull_ram_Normal.png').convert('RGB'), float).copy(); h = n.shape[0] // 8; q = slice(2 * h + h // 16, 3 * h - h // 16); n[q] = n[q] * .4 + np.array([127.5, 127.5, 255]) * .6
Image.fromarray(n.round().astype('uint8')).save(f'{OUT}/Hull_ram_Normal.png')
Image.fromarray(n.round().astype('uint8')).save(f'{OUT}/Hull_lion_Normal.png')   # Lionheart: sama, supaya marun terbaca cat, bukan kayu merah
