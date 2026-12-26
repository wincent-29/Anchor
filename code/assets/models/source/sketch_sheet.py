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
