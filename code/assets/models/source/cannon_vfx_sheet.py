# Lembar sketsa VFX meriam: python cannon_vfx_sheet.py <folder render> <folder hasil>. Render: cannon_vfx_sketch.py
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
D, OUT = sys.argv[1:3]; F = lambda n, z: ImageFont.truetype(f'C:/Windows/Fonts/{n}.ttf', z)
H1, H2, T, B, SM = F('segoeuib', 50), F('segoeuib', 38), F('segoeui', 25), F('segoeuib', 25), F('segoeui', 23)
BG, TXT, MUTE = (30, 38, 46), (244, 238, 224), (196, 206, 210)
TAG = {1: ('TINGKAT I', (92, 124, 70)), 2: ('TINGKAT II', (48, 108, 164)), 3: ('TINGKAT III', (150, 76, 152)), 4: ('FANTASI', (16, 136, 128))}
SETS = [('marlin', 'Marlin', 1, 'Mahkota cipratan air', 'Dua pita air saling berpilin', 'Bola biru berparuh & bersirip'),
        ('turtle', 'Ironshell', 1, 'Cincin asap tebal + sisik terlempar', 'Cincin sisik mengelupas + asap', 'Bola tempurung segi enam'),
        ('ram', 'Ramhorn', 1, 'Dua ikal debu seperti tanduk', 'Gelang kejut beruntun + debu', 'Bola besi bertanduk ikal'),
        ('shark', 'Reefshark', 2, 'Rahang bergigi menganga', 'Deretan sirip membelah buih', 'Kepala hiu menggigit'),
        ('eagle', 'Sea Eagle', 2, 'Sepasang sayap bulu membuka', 'Dua garis ujung sayap + bulu', 'Elang menukik'),
        ('lion', 'Lionheart', 2, 'Surai api + cincin auman', 'Panji api merah-emas', 'Kepala singa mengaum'),
        ('lantern', 'Lantern Maiden', 3, 'Kelopak cahaya hangat', 'Untaian lentera melayang naik', 'Lentera segi enam menyala'),
        ('bull', 'Ember Bull', 3, 'Dua tanduk api + asap arang', 'Ekor api tiga lapis', 'Bola arang retak bertanduk'),
        ('storm', 'Stormcaller', 4, 'Kilat bercabang + awan badai', 'Tiga kilat memilin inti', 'Bola petir dicengkeram cakar'),
        ('moon', 'Moontide', 4, 'Sabit raksasa + bintang', 'Bayangan sabit mengecil', 'Bulan sabit memeluk bintang')]
def glow(im, name, xy, size, k=1.0):   # aura dari gambar pancaran; ditahan supaya bentuk tetap terbaca di siang hari
    g = Image.open(f'{D}/{name}_g.png').convert('RGBA'); q = Image.new('RGB', g.size); q.paste(g, (0, 0), g); q = q.resize(size, Image.LANCZOS); full = Image.new('RGB', im.size); full.paste(q, xy)
    for r, a in ((6, .22), (22, .32), (60, .38)): im.paste(ImageChops.screen(im, full.filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * a * k)))))
def card(key, nm, tier, a, b, c, w=1640, h=660):
    im = Image.new('RGB', (w + 500, h)); d = ImageDraw.Draw(im); hz = 400
    for y in range(h):
        f = y / hz if y < hz else (y - hz) / (h - hz); p, q = (((74, 134, 190), (150, 192, 216)) if y < hz else ((40, 122, 156), (22, 78, 116))); d.line([(0, y), (w + 500, y)], fill=tuple(round(p[i] + (q[i] - p[i]) * f) for i in range(3)))
    st = {1: .55, 2: .7, 3: 1, 4: 1.1}[tier]; v = Image.open(f'{D}/v_{key}.png'); glow(im, f'v_{key}', (0, 0), (w, h), st); im.paste(v, (0, 0), v); glow(im, f'v_{key}', (0, 0), (w, h), st * .35)
    ImageDraw.Draw(im).rectangle([w, 0, w + 500, h], fill=(52, 66, 77)); s = 400; p = Image.open(f'{D}/b_{key}.png').resize((s, s), Image.LANCZOS); xy = (w + 50, 8); e = im.crop((w, 0, w + 500, h)); glow(e, f'b_{key}', (50, 8), (s, s), st); e.paste(p, (50, 8), p); im.paste(e, (w, 0))
    d = ImageDraw.Draw(im); tn, tc = TAG[tier]; d.text((24, 16), nm, TXT, H2, stroke_width=3, stroke_fill=(24, 40, 54)); x = 24 + d.textlength(nm, H2) + 22; d.rounded_rectangle([x, 24, x + d.textlength(tn, SM) + 24, 60], 8, fill=tc); d.text((x + 12, 27), tn, TXT, SM)
    for i, (l, t) in enumerate((('Tembakan', a), ('Jejak', b), ('Peluru', c))): y = 420 + i * 76; d.text((w + 28, y), l, (240, 196, 110), B); d.text((w + 28, y + 32), t, TXT, T)
    return im
def page(no, keys, title, sub):
    C = [card(*q) for q in SETS if q[0] in keys]; w, h = C[0].size; s = Image.new('RGB', (w + 80, 160 + len(C) * (h + 18) + 22), BG); d = ImageDraw.Draw(s); d.text((40, 28), title, TXT, H1); d.text((42, 98), sub, MUTE, T)
    for i, c in enumerate(C): s.paste(c, (40, 160 + i * (h + 18)))
    s.save(f'{OUT}/{no}.jpg', quality=90)
SUB = 'Warna & bentuk mengikuti set. Ukuran kena, lintasan, dan kecepatan peluru sama untuk semua. Kanan = peluru dari dekat.'
page('CannonVFX_1_Tingkat_I', ('marlin', 'turtle', 'ram'), 'Sketsa VFX Meriam · Tingkat I', SUB)
page('CannonVFX_2_Tingkat_II', ('shark', 'eagle', 'lion'), 'Sketsa VFX Meriam · Tingkat II', SUB)
page('CannonVFX_3_Tingkat_III_Fantasi', ('lantern', 'bull', 'storm', 'moon'), 'Sketsa VFX Meriam · Tingkat III & Fantasi', SUB)
