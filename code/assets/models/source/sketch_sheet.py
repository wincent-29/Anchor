# Lembar sketsa berlabel untuk SEMUA konten. Contoh pemakaian: starter_ship_sheet.py
#   python <konten>_sheet.py <folder render> <folder hasil>
import sys, json
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1:3]; XY = json.load(open(f'{D}/xy.json'))
F = lambda n, z: ImageFont.truetype(f'C:/Windows/Fonts/{n}.ttf', z)
H1, H2, T, SM = F('segoeuib', 54), F('segoeuib', 32), F('segoeui', 25), F('segoeui', 22)
PAPER, INK, RED, MUTE, SEA = (245, 239, 225), (52, 38, 28), (158, 40, 24), (112, 94, 78), (88, 140, 165)
class Sheet:
    def __init__(s, w, h, title, sub):
        s.im = Image.new('RGB', (w, h), PAPER); s.d = ImageDraw.Draw(s.im); s.d.text((60, 36), title, INK, H1); s.d.text((62, 108), sub, MUTE, T)
    def pic(s, n, x, y, w, crop=None):
        a = Image.open(f'{D}/{n}.png').convert('RGBA'); k = w / a.width; a = a.resize((w, round(a.height * k)), Image.LANCZOS)
        s.im.paste(a, (x, y), a); s.o = (n, x, y, a.width, a.height); return s.o
    def pt(s, key, o=None):
        n, x, y, w, h = o or s.o; u, v = XY[n][key]; return x + u * w, y + (1 - v) * h
    def lab(s, key, tx, ty, txt, anchor='lm', col=INK, o=None):
        p = s.pt(key, o); s.d.line([p, (tx, ty)], fill=RED, width=3); s.d.ellipse([p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6], fill=RED)
        dx = 10 if anchor[0] == 'l' else -10 if anchor[0] == 'r' else 0
        b = s.d.multiline_textbbox((tx + dx, ty), txt, font=T, anchor=anchor); s.d.rounded_rectangle([b[0] - 8, b[1] - 5, b[2] + 8, b[3] + 6], 7, fill=PAPER, outline=RED, width=2); s.d.multiline_text((tx + dx, ty), txt, col, T, anchor=anchor)
    def cap(s, x, y, t, sub=None):
        s.d.text((x, y), t, INK, H2)
        if sub: s.d.multiline_text((x, y + 44), sub, MUTE, SM, spacing=7)
    def sea(s, x0, x1, key='sea0'):
        y = s.pt(key)[1]
        for x in range(int(x0), int(x1), 26): s.d.line([(x, y), (x + 15, y)], fill=SEA, width=3)
        return y
    def dim(s, a, b, t, off):   # garis ukuran mendatar
        y = off; s.d.line([(a, y), (b, y)], fill=MUTE, width=2)
        for x in (a, b): s.d.line([(x, y - 10), (x, y + 10)], fill=MUTE, width=2)
        s.d.text(((a + b) / 2, y + 8), t, MUTE, SM, anchor='ma')
class ShipSheet(Sheet):   # lembar kapal musuh
    def fit(s, n, x, y, w, h, va='c'):   # potong tepi kosong lalu paskan ke kotak; titik label tetap cocok
        a = Image.open(f'{D}/{n}.png').convert('RGBA'); bb = a.getbbox(); c = a.crop(bb); k = min(w / c.width, h / c.height)
        c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS); px = x + (w - c.width) // 2; py = y + (h - c.height if va == 'b' else (h - c.height) // 2)
        s.im.paste(c, (px, py), c); s.o = (n, px - bb[0] * k, py - bb[1] * k, a.width * k, a.height * k); return s.o
    def scaled(s, n, x, base, px, span, d=None):   # 1 stud = px piksel, garis air di `base`
        d = d or D; a = Image.open(f'{d}/{n}.png').convert('RGBA'); k = px * span / a.width; bb = a.getbbox(); v = json.load(open(f'{d}/xy.json'))[n]['sea0'][1]
        c = a.crop(bb).resize((round((bb[2] - bb[0]) * k), round((bb[3] - bb[1]) * k)), Image.LANCZOS); y = round(base - ((1 - v) * a.height - bb[1]) * k); s.im.paste(c, (x, y), c); return c.width
    def wave(s, y, x0, x1):
        for x in range(int(x0), int(x1), 26): s.d.line([(x, y), (x + 15, y)], fill=SEA, width=3)
# kunci, tingkat, nama, panjang, lebar, tiang, meriam per sisi, HP (sama untuk semua faksi)
SHIPS = (('A', 'd1', 'Sloop', 38, 14, 1, 2, '300'), ('C', 'd2', 'Brigantine', 54, 20, 2, 3, '600'), ('G', 'd3', 'Galleon', 73, 26.4, 3, 5, '1.000'), ('M', 'd4', "Man o' War", 95, 34, 4, 7, '1.600'))
def ship_row(fac, sub):
    s = ShipSheet(3000, 1080, f'Kapal {fac} 0 · Barisan d1–d4', sub)
    base, px, x = 760, 6.2, 60; s.wave(base, 40, 2960)
    for n, sp, d, t, u in [('side', 56, D + '/starter', 'Kapal pemain', '39 stud\n1.200 HP\n1 meriam per sisi')] + [(k + '_side', L * 1.75, None, f'{lv} · {nm}', f'{ma} tiang · {L} stud\n{hp} HP\n{g} meriam per sisi') for k, lv, nm, L, W, ma, g, hp in SHIPS]:
        w = s.scaled(n, x, base, px, sp, d); s.d.text((x + w / 2, 855), t, INK, H2, anchor='ma'); s.d.multiline_text((x + w / 2, 905), u, MUTE if n == 'side' else RED, SM, anchor='ma', align='center', spacing=6); x += w + 45
    print('lebar barisan', x); s.im.save(f'{OUT}/{fac}Ship_0_Barisan.png')
def ship_page(fac, i, k, sub, labels, notes):
    _, lv, nm, L, W, ma, g, hp = SHIPS[i - 1]; s = ShipSheet(2600, 2420, f'Kapal {fac} {i} · {lv} {nm}', sub)
    s.fit(k + '_side', 60, 170, 1560, 1120, 'b'); h = s.o; y = s.pt('sea0')[1]; s.wave(y, 50, 1640); s.dim(s.pt(k + 'stern')[0], s.pt(k + 'bow')[0], f'{L} stud', 1312); s.cap(70, 1350, 'Samping')
    for key, a, b, t, an in labels: s.lab(key, a, b, t, an, o=h)
    s.fit(k + '_front', 1700, 170, 820, 1120, 'b'); s.wave(s.pt('sea0')[1], 1690, 2540); s.dim(s.pt(k + 'L')[0], s.pt(k + 'R')[0], f'{W} stud'.replace('.', ','), 1312); s.cap(1720, 1350, 'Depan')
    s.fit(k + '_hero', 60, 1430, 1000, 860); s.cap(70, 2310, 'Perspektif depan')
    s.fit(k + '_stern', 1120, 1430, 680, 500); s.cap(1130, 1950, 'Buritan'); s.fit(k + '_bow', 1860, 1430, 680, 500); s.cap(1870, 1950, 'Haluan')
    s.d.multiline_text((1130, 2050), notes, INK, T, spacing=14); s.im.save(f"{OUT}/{fac}Ship_{i}_{lv}_{nm.replace(' ', '').replace(chr(39), '')}.png")
