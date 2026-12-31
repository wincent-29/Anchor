# Lembar 10 set komponen kapal: python ship_sets_sheet.py <folder render> <folder hasil>. Aura digambar di sini (di game: ParticleEmitter + PointLight).
# Angka = usulan *(AI)*; daftar tetapnya vault/Content_Lists/Ship_Components_and_Tools.md bagian 2-5.
import sys, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
D, OUT = sys.argv[1:3]; F = lambda n, z: ImageFont.truetype(f'C:/Windows/Fonts/{n}.ttf', z)
H1, H2, T, SM = F('segoeuib', 54), F('segoeuib', 31), F('segoeui', 26), F('segoeui', 23)
BG, CARD, LINE, TXT, MUTE = (30, 38, 46), (52, 66, 77), (84, 100, 112), (244, 238, 224), (186, 196, 200)
TAG = {1: ('TINGKAT I', (92, 124, 70)), 2: ('TINGKAT II', (48, 108, 164)), 3: ('TINGKAT III', (150, 76, 152)), 4: ('FANTASI', (16, 136, 128))}
# kunci, nama, tingkat, warna aura
SETS = [('marlin', 'Marlin', 1, 0), ('turtle', 'Ironshell', 1, 0), ('ram', 'Ramhorn', 1, 0), ('shark', 'Reefshark', 2, 0), ('eagle', 'Sea Eagle', 2, 0), ('lion', 'Lionheart', 2, 0),
        ('lantern', 'Lantern Maiden', 3, (255, 194, 97)), ('bull', 'Ember Bull', 3, (255, 124, 33)), ('storm', 'Stormcaller', 4, (97, 247, 227)), ('moon', 'Moontide', 4, (205, 165, 255))]
STAT = dict(
 s=('Laju +8%', 'Belok +12%', 'Akselerasi +20%', 'Laju +10%\nAkselerasi +15%', 'Belok +18%\nLaju +5%', 'Laju +7%\nBelok +10%', 'Laju +10%\nBelok +12%', 'Laju +15%\nBelok −5%', 'Laju +14%, belok +10%\nPerfect: melesat 5 detik', 'Laju +10%, belok +20%\nAkselerasi +25%'),
 c=('Isi ulang 8% lebih cepat', 'Damage +8%', 'Damage +14%\nJarak −10%', 'Damage +15%', 'Jarak +25%\nDamage +5%', 'Damage +10%\nIsi ulang 6% lebih cepat', 'Damage +12%\nZona Perfect +20%', 'Damage +28%\nIsi ulang 8% lebih lama', 'Damage +20%\nPetir ke kapal kedua', 'Damage +18%\nIsi ulang 15% lebih cepat'),
 h=('Damage kandas −25%', 'Damage kebocoran −15%', 'Damage tabrakan −25%', 'Tabrakanmu +30% damage', 'Zona Perfect +20%', 'HP kapal +10%', 'Menambal 25% lebih cepat', 'HP kapal +12%\nDamage tabrakan −20%', 'HP kapal langsung mulai\npulih setelah ditambal', 'Damage kebocoran −30%\nHP kapal +10%'),
 f=('Lari +5%, renang +20%', 'HP pemain +8%', 'Damage melee +6%', 'Damage melee +9%', 'Damage ranged +10%', 'HP pemain +8%\nDamage melee +5%', 'Menolong kawan\n30% lebih cepat', 'HP pemain +12%\nDamage melee +8%', 'Cooldown skill −12%', 'Cooldown skill −8%\nHP +8%, lari +5%'))
def near(im, c, tol):   # topeng piksel yang warnanya dekat c
    d = ImageChops.difference(im.convert('RGB'), Image.new('RGB', im.size, c)); a, b, e = d.split(); return ImageChops.lighter(ImageChops.lighter(a, b), e).point(lambda v: 255 if v < tol else 0)
def aura(card, pic, xy, c, tier, k, seed):   # cahaya berpendar + bara / kilat / bintang
    m = ImageChops.multiply(near(pic, c, 34 if k != 's' else 60), pic.getchannel('A').point(lambda v: 255 if v > 200 else 0)); full = Image.new('L', card.size, 0); full.paste(m, xy); base = Image.new('L', card.size, 0); base.paste(pic.getchannel('A'), xy); lay = Image.new('RGB', card.size, c)
    for r, g in ((5, 1.0), (18, 1.7), (52, 3.0 if tier == 4 else 1.9)):
        if k in 'sk': g *= .5   # layar: lambang harus tetap terbaca
        b = full.filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * g * .62))); card.paste(ImageChops.screen(card, Image.composite(lay, Image.new('RGB', card.size), b)))
    if tier == 4: b = base.filter(ImageFilter.GaussianBlur(26)); b = ImageChops.subtract(b, base).point(lambda v: int(v * .42)); card.paste(ImageChops.screen(card, Image.composite(lay, Image.new('RGB', card.size), b)))
    q = random.Random(seed); pts = [(x, y) for y in range(0, card.height, 5) for x in range(0, card.width, 5) if full.getpixel((x, y))]; p = Image.new('RGB', card.size); d = ImageDraw.Draw(p)
    for x, y in (q.sample(pts, min(len(pts), 22 if k == 's' else 46 if tier == 4 else 26)) if pts else []):
        x += q.gauss(0, 34); y -= abs(q.gauss(0, 60)); r = q.uniform(1.6, 4.6)
        if seed.startswith('storm') and q.random() < (.12 if k in 'sk' else .35):
            P = [(x, y)]; a = q.uniform(0, 6.28)
            for _ in range(4): a += q.uniform(-1, 1); P.append((P[-1][0] + 15 * math.cos(a), P[-1][1] + 15 * math.sin(a)))
            d.line(P, fill=c, width=3)
        elif seed.startswith('moon'): r *= 1.7; d.polygon([(x, y - r * 1.7), (x + r * .4, y - r * .4), (x + r * 1.7, y), (x + r * .4, y + r * .4), (x, y + r * 1.7), (x - r * .4, y + r * .4), (x - r * 1.7, y), (x - r * .4, y - r * .4)], fill=c)
        else: d.ellipse([x - r, y - r * 1.4, x + r, y + r * 1.4], fill=c)
    card.paste(ImageChops.screen(ImageChops.screen(card, p.filter(ImageFilter.GaussianBlur(7))), p))
def place(card, n, box, au, tier, k, seed, bottom=False, crop=True, cover=False):
    a = Image.open(f'{D}/{n}.png').convert('RGBA'); a = a.crop(a.getbbox()) if crop else a; x, y, w, h = box; q = (max if cover else min)(w / a.width, h / a.height); a = a.resize((round(a.width * q), round(a.height * q)), Image.LANCZOS)
    if cover: a = a.crop(((a.width - w) // 2, (a.height - h) // 2, (a.width - w) // 2 + w, (a.height - h) // 2 + h))
    xy = (round(x + (w - a.width) / 2), round(y + (h - a.height if bottom else (h - a.height) / 2))); card.paste(a, xy, a)
    if au: aura(card, a, xy, au, tier, k, seed)
def page(no, k, title, sub, ph, unit, two=0):
    cw, gap = 496, 16; ch = ph + two + 236 if k != 'k' else ph + 156; W = 60 + 5 * cw + 4 * gap + 60 - 40; s = Image.new('RGB', (W, 170 + 2 * (ch + gap) + 30), BG); d = ImageDraw.Draw(s); d.text((40, 34), title, TXT, H1); d.text((42, 106), sub, MUTE, T)
    for i, (key, nm, t, au) in enumerate(SETS):
        c = Image.new('RGB', (cw, ch), CARD); e = ImageDraw.Draw(c)
        for y in range(ch): f = y / ch; e.line([(0, y), (cw, y)], fill=tuple(round(CARD[j] * (1.12 - .42 * f)) for j in range(3)))
        cov = k == 'f'; place(c, f'{k}_{key}', (0, 66, cw, ph) if cov else (14, 74, cw - 28, ph - 10), au, t, k, key + k, crop=not cov, cover=cov)
        if two: place(c, f'g_{key}', (0, 66 + ph + 8, cw, two), au, t, 'g', key + 'g', crop=False, cover=True)
        e = ImageDraw.Draw(c); tn, tc = TAG[t]; b = e.textbbox((28, 21), tn, font=SM); e.rounded_rectangle([16, 16, b[2] + 12, b[3] + 8], 8, fill=tc); e.text((28, 21), tn, TXT, SM)
        y = 66 + ph + two + 20; e.text((20, y), f'{nm}{unit}', TXT, H2); 
        if k in STAT: e.multiline_text((20, y + 46), STAT[k][i], MUTE, T, spacing=6)
        m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, cw - 1, ch - 1], 18, fill=255); x0, y0 = 40 + i % 5 * (cw + gap), 160 + i // 5 * (ch + gap); s.paste(c, (x0, y0), m); d.rounded_rectangle([x0, y0, x0 + cw - 1, y0 + ch - 1], 18, outline=tc if t > 2 else LINE, width=4 if t > 2 else 2)
    s.save(f'{OUT}/ShipSets_{no}.png')
page('0_Kapal_Lengkap', 'k', 'Sketsa 0 · 10 set, terpasang lengkap di kapal awal', 'Satu set = Sail + Cannon + Helm + Figurehead. Boleh dicampur. Aura baru muncul di Tingkat III, dan paling kuat di Fantasi.', 520, ' Set')
page('1_Sail', 's', 'Sketsa 1 · Sail', 'Potongan layar sama untuk semua. Yang naik: warna, lambang besar, ujung tiang, tepi sobek, lalu cahaya. Angka masih usulan.', 470, ' Sail')
page('2_Cannon', 'c', 'Sketsa 2 · Cannon', 'Laras dan kereta sama untuk semua. Yang naik: warna, gelang, ukiran di pipi & moncong, lalu retakan menyala. Angka masih usulan.', 400, ' Cannon')
page('3_Helm', 'h', 'Sketsa 3 · Helm', 'Melanjutkan arah yang kamu suka: tiap roda punya satu ciri khas yang cocok dengan setnya. Angka masih usulan.', 450, ' Wheel')
page('4_Figurehead', 'f', 'Sketsa 4 · Figurehead', 'Patung ukir yang menerjang ke depan dan menyatu dengan haluan. Baris bawah tiap kartu = tampak samping. Angka masih usulan.', 474, '', 330)
