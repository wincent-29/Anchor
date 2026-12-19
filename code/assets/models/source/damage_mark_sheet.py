# Lembar desain tanda kerusakan: python damage_mark_sheet.py <folder render> <folder hasil>
import sys
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1:3]
F = lambda n, z: ImageFont.truetype(f'C:/Windows/Fonts/{n}.ttf', z)
H1, H2, T, SM = F('segoeuib', 54), F('segoeuib', 34), F('segoeui', 26), F('segoeuib', 28)
PAPER, INK, RED, MUTE = (245, 239, 225), (52, 38, 28), (158, 40, 24), (112, 94, 78)
ROWS = (('wood', 'Di kayu', [(i * 520, f'Lv {i + 1}') for i in range(5)]), ('stone', 'Di batu (bentuk yang sama persis)', [(i * 520, f'Lv {i + 1}') for i in range(5)]),
        ('other', 'Di bahan lain, Lv 4', [(i * 650, t) for i, t in enumerate(('Plester', 'Genteng', 'Kayu dermaga', 'Lantai batu'))]),
        ('size', 'Ukuran mengikuti komponen (skala sama, siluet = pemain)', [(0, 'Kapal: Lv 2 dan Lv 5'), (1215, 'Tembok: Lv 2 dan Lv 5')]))
pics = [Image.open(f'{D}/{n}.png').convert('RGB') for n, _, _ in ROWS]
im = Image.new('RGB', (2720, 210 + sum(p.height + 84 for p in pics)), PAPER); d = ImageDraw.Draw(im)
d.text((60, 30), 'Retakan Universal, Tingkat 1-5', INK, H1); d.text((62, 104), 'Satu bentuk untuk semua bahan. Warna bibirnya ikut bahan di bawahnya.', MUTE, T)
y = 165
for (n, t, tags), p in zip(ROWS, pics):
    d.text((60, y), t, INK, H2); im.paste(p, (60, y + 54))
    for x, s in tags: b = d.textbbox((60 + x + 30, y + 74), s, SM); d.rounded_rectangle([b[0] - 14, b[1] - 8, b[2] + 14, b[3] + 10], 8, fill=PAPER, outline=RED, width=2); d.text((60 + x + 30, y + 74), s, INK, SM)
    y += p.height + 84
im.save(f'{OUT}/DamageMark_1_Tingkat.png')
