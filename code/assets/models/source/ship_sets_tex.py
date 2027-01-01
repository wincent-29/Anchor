# Tekstur model final 10 set komponen kapal. python ship_sets_tex.py <set> <folder hasil>
#   Set_<set> 1024: 8 baris bahan (urutan = BANDS), dipakai semua komponen set itu. u: 16 stud, v: satu baris; tepi baris sedikit lebih terang = sisi tajam yang aus.
#   Flag_<set> 1024: gambar ship_sets_flags.py + anyaman kain halus. Jib_<set> 512: kain side sail (warna, tepi, & lambang kecil yang sama).
# Aturan: lembut & kontras rendah; dari jauh tiap bahan = satu warna.
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FLAGS = os.path.join(HERE, '..', 'textures_ship_sets')
HEX = dict(
    white='D8CFBA', navy='2C4059', steel='858A8E', blue='3A6788', blued='263E54', black='1D1D22', trim='735238', rope='CEBC99',
    # Bridging palette (semi-realistis, matte forged iron & satin antique brass/gold — tidak silau/kuning neon)
    oak='744E30', wood_dark='462E1C', mahogany='52271B', walnut_dark='321A12',
    iron_forged='2E3138', iron_dark='1E2026', iron_rivet='4B4F58', steel_dark='232934',
    brass='9C7836', bronze='725224', gold_plate='B68936', gold_satin='8E6826',
    cream='DDD3BE', navy_deep='223452', rope_dark='7C6445',
    sea_green='4B7C55', sea_jade='7CA66F', shell_bronze='AD8450', shell_iron='6F7379', old_ivory='E5D7B8',   # Ironshell
    # Ramhorn: cokelat tanah kusam, tanduk gading tua, besi tempa hangat, kuningan matte
    umber='6E4F36', umber_dark='43301F', tan='9C7F59', horn='CDBB94', iron_warm='3B3835', brass_old='94743F', rope_tan='B79F75',
)
# Warna tekstur supaya di cahaya game (langit biru, matahari terang) tampil seperti HEX lembar sketsa: tanpa ini putih & baja sama-sama biru pucat.
GAME = dict(white='C6BA9C', steel='7A7972', blue='426A84', navy='34475C', blued='2B4152')   # Marlin rev 4 semi-realistis: cat laut kusam, baja biru (blued), gading tua
GAME.update(umber='654A34', umber_dark='422D1C', tan='9A794E', horn='B59C70', rope_tan='A68C62', iron_warm='3E3932', brass_old='8C6D3E')   # Ramhorn: krem lebih cokelat, besi lebih hangat
GAME.update(sea_green='505F41', sea_jade='78855A', shell_bronze='836338', shell_iron='55544F', old_ivory='C4B58F')   # Ironshell: hijau laut kusam, perunggu tua matte, gading tua
# Reefshark: baja meriam (gunmetal) hangat, baja sikat, teal nyaris hitam, gading tua, merah tua kusam
HEX.update(shark_gun='6B6C68', shark_steel='A09E96', shark_deep='2B4245', shark_ivory='D9CDB0', shark_red='7C2A26')
GAME.update(shark_gun='45423C', shark_steel='77746B', shark_deep='293837', shark_ivory='B9A985', shark_red='5A2620')
HEX.update(eagle_char='38332F', eagle_soot='57483B', eagle_ivory='D3C6A6', eagle_brass='8F6F3C', eagle_iron='292725', eagle_steel='77736C')   # Sea Eagle: arang hangat, bulu gading tua, kuningan tua sikat, baja hitam
GAME.update(eagle_char='37302A', eagle_soot='53422F', eagle_ivory='BBAA82', eagle_brass='876637', eagle_iron='2A2622', eagle_steel='6F6A5F')
KIND = dict(
    shark_gun='iron', shark_steel='iron',
    eagle_brass='satin_metal', eagle_iron='satin_metal', eagle_steel='iron',   # Sea Eagle
    shell_bronze='iron', shell_iron='iron',
    steel='iron', blued='iron', rope='rope', rope_dark='rope', black='flat',
    # Bridging: besi tempa/baja MATTE (roughness 0.68-0.80), kuningan/emas SATIN (roughness 0.48-0.60)
    iron_forged='iron', iron_dark='iron', iron_rivet='iron', steel_dark='iron',
    brass='satin_metal', bronze='satin_metal', gold_plate='satin_metal', gold_satin='satin_metal',
    iron_warm='iron', brass_old='satin_metal', rope_tan='rope',
)   # sisanya kayu bercat
BANDS = dict(
    eagle=['eagle_char', 'eagle_soot', 'eagle_ivory', 'eagle_brass', 'eagle_iron', 'eagle_steel', 'rope', 'black'],
    shark=['shark_gun', 'shark_steel', 'shark_deep', 'shark_ivory', 'shark_red', 'trim', 'rope', 'black'],
    turtle=['sea_green', 'sea_jade', 'shell_bronze', 'shell_iron', 'old_ivory', 'trim', 'rope', 'black'],
    marlin=['blue', 'navy', 'white', 'steel', 'black', 'trim', 'rope', 'blued'],
    ram=['umber', 'umber_dark', 'tan', 'horn', 'iron_warm', 'brass_old', 'rope_tan', 'black'],
    ironbound=['oak', 'wood_dark', 'iron_forged', 'iron_dark', 'iron_rivet', 'rope', 'cream', 'black'],
    navalbrass=['oak', 'wood_dark', 'iron_dark', 'brass', 'bronze', 'rope', 'cream', 'black'],
    gilded=['mahogany', 'walnut_dark', 'steel_dark', 'gold_plate', 'gold_satin', 'navy_deep', 'rope_dark', 'black'],
)
# Lionheart: marun kusam, emas tua sikat, surai cokelat tua, gading, besi tempa hitam, bara mati (tanpa cahaya)
HEX.update(lion_maroon='7A2F2C', lion_maroon_dark='4C2120', lion_gold='A67F40', lion_gold_dark='7F5E2E', lion_mane='5E4028', lion_ivory='CDBE9A', lion_iron='2A2725', lion_ember='702815')
GAME.update(lion_maroon='64251F', lion_maroon_dark='401C15', lion_gold='88632D', lion_gold_dark='664821', lion_mane='4C321F', lion_ivory='B5A27A')
KIND.update(lion_gold='satin_metal', lion_gold_dark='satin_metal', lion_iron='iron', lion_ember='flat')
BANDS['lion'] = ['lion_maroon', 'lion_maroon_dark', 'lion_gold', 'lion_gold_dark', 'lion_mane', 'lion_ivory', 'lion_iron', 'lion_ember']
# Ember Bull: kayu & besi arang hangat, tanduk gading tua, perunggu kusam, merah bara padam. Bagian menyala bukan tekstur (mesh Glow, ship_sets_kit.py)
HEX.update(bull_char='3B3431', bull_dark='262221', bull_gun='37312E', bull_iron='5A5049', bull_horn='CDBD9B', bull_red='64261C', bull_bronze='84633A')
GAME.update(bull_char='3A312A', bull_dark='27201B', bull_gun='352D27', bull_iron='574B3F', bull_horn='B7A27A', bull_red='5A2117', bull_bronze='7C5C33')
KIND.update(bull_gun='iron', bull_iron='iron', bull_dark='iron', bull_bronze='satin_metal')
BANDS['bull'] = ['bull_char', 'bull_dark', 'bull_gun', 'bull_iron', 'bull_horn', 'bull_red', 'bull_bronze', 'rope']
# Lantern Maiden: biru malam kusam, kuningan tua sikat, jubah biru abu, kayu ukir pucat (wajah), rambut cokelat kemerahan, gading
HEX.update(lan_navy='2F4059', lan_deep='1F2A3A', lan_brass='9A7539', lan_robe='4F6A80', lan_ivory='CDBE9A', lan_skin='BE9A78', lan_hair='6B3A22', lan_line='37231A')
GAME.update(lan_navy='35424F', lan_deep='232A32', lan_brass='8E6930', lan_robe='566A74', lan_ivory='B9A77F', lan_skin='AE8A64', lan_hair='5E331D')
KIND.update(lan_brass='satin_metal', lan_line='flat')
BANDS['lantern'] = ['lan_navy', 'lan_deep', 'lan_brass', 'lan_robe', 'lan_ivory', 'lan_skin', 'lan_hair', 'lan_line']
if __name__ == '__main__':
    from PIL import Image
    name, OUT = sys.argv[1:3]; N = 1024; R = N // 8; rng = np.random.default_rng(11)
    def noise(sx, sy, h=R, w=N):
        f = np.fft.fft2(rng.standard_normal((h, w))); y = np.fft.fftfreq(h)[:, None]; x = np.fft.fftfreq(w)[None]
        a = np.real(np.fft.ifft2(f * np.exp(-2 * np.pi ** 2 * ((x * sx) ** 2 + (y * sy) ** 2)))); return np.clip(a / (a.std() * 2.5), -1, 1)
    def normal(h, k):
        gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
        n = np.dstack([-gx, gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return n * .5 + .5
    rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255
    d = np.minimum(np.arange(R), np.arange(R)[::-1])[:, None] * np.ones((1, N)); edge = np.clip(1 - d / 8, 0, 1)
    C, M, G = [], [], []
    for b in BANDS[name]:
        k = KIND.get(b, 'paint'); c = rgb(GAME.get(b, HEX[b])); grain = noise(46, 1.6) * .6 + noise(90, 4) * .4; cloud = noise(40, 22)
        if k == 'paint': s = grain * .035 + cloud * .035 + edge * .10; h = grain * .8; r = .82 + cloud * .05; q = .55
        elif k == 'metal': s = cloud * .05 + noise(3, 3) * .015 + edge * .12; h = noise(10, 8) * .7; r = .52 + cloud * .07; q = .25
        elif k == 'iron': s = cloud * .045 + noise(5, 5) * .02 + edge * .08; h = noise(14, 12) * .6; r = .74 + cloud * .05; q = .30
        elif k == 'satin_metal': s = cloud * .04 + noise(48, 2) * .02 + edge * .09; h = noise(28, 3) * .45; r = .54 + cloud * .05; q = .20
        elif k == 'rope': t = np.sin((np.arange(N)[None] * 32 + np.arange(R)[:, None] * 16) * 2 * np.pi / N * 1.); s = t * .10 + cloud * .03; h = t; r = .95 + 0 * d; q = .8
        else: s = cloud * .04; h = cloud * .2; r = .9 + 0 * d; q = .2
        C.append(np.clip(c[None, None] * (1 + s[..., None]), 0, 1)); M.append(normal(h, q)); G.append(np.dstack([r] * 3))
    def save(n, *a):
        for s, x in zip(('Color', 'Normal', 'Roughness'), a): Image.fromarray((np.clip(x, 0, 1) * 255).round().astype('uint8')).save(f'{OUT}/{n}_{s}.png')
    save(f'Set_{name}', *[np.concatenate(x) for x in (C, M, G)])
    def cloth(n, im, w):
        a = np.asarray(im.convert('RGB').resize((w, w), Image.LANCZOS), float) / 255 * (.86, .84, .76) + (.089, .104, .104); q = noise(60, 40, w, w); i = np.arange(w); weave = np.sin(i * np.pi / 2)[None] * np.sin(i * np.pi / 2)[:, None]
        seam = sum(np.exp(-((i / w - s / 6) * w / 5) ** 2) for s in range(1, 6))[None] * np.ones((w, 1))
        save(n, a * (1 + q[..., None] * .025), normal(q * 2 + weave * .06 - seam * .6, .8), np.dstack([.95 + 0 * q] * 3))
    cloth(f'Flag_{name}', Image.open(f'{FLAGS}/{name}.png'), 1024)
    jib = f'{FLAGS}/jib_{name}.png'
    if os.path.exists(jib): cloth(f'Jib_{name}', Image.open(jib), 512)
