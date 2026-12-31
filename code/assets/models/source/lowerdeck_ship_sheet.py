# Lembar sketsa kapal ke-3 & ke-4: python lowerdeck_ship_sheet.py <folder render induk> <folder hasil>
#   <induk>/h3, h4 = lowerdeck_ship_sketch.py; /w = wavebreaker_cabin_sketch.py side; /s = starter_ship_sketch.py side
import sys, os; ROOT = sys.argv[1]; sys.argv[1] = f'{ROOT}/h3'
import json, sketch_sheet as K
from sketch_sheet import *
def page(h, title, sub, L, B, stats, notes):
    K.D = f'{ROOT}/h{h}'; K.XY = json.load(open(f'{K.D}/xy.json')); c4 = h == 4
    s = ShipSheet(2600, 3640, title, sub); base = 1200
    s.fit('side', 50, 170, 1430, 1030, 'b'); y = s.pt('sea0')[1]; s.wave(y, 40, 1490); s.dim(s.pt('bow')[0], s.pt('stern')[0], f'{L} stud (Wavebreaker 50)', 1222); s.cap(60, 1275, 'Samping (kiri kapal)')
    s.lab('jib', 260, 330, 'Side sail (ikut tiang depan)', 'mm'); s.lab('main0', 500, 230, 'Layar 1', 'mm'); s.lab('main1', 860 if not c4 else 850, 215, 'Layar 2', 'mm'); s.lab('helm', 1370, 700, 'Helm', 'mm'); s.lab('ladder', 330, 1165, 'Tangga tali (E)', 'mm')
    for n, x, c in (('front', 1540, 'Depan'), ('rear', 2070, 'Belakang')):
        s.fit(n, x, 170, 480, 1030, 'b'); s.wave(s.pt('sea0')[1], x, x + 480); s.cap(x + 20, 1275, c)
        if n == 'front': s.dim(s.pt('L')[0], s.pt('R')[0], f'{B} stud (Wavebreaker 21)', 1222)
    s.fit('hero', 40, 1370, 860, 720); s.cap(60, 2110, 'Perspektif depan'); s.fit('aft', 930, 1370, 560, 720); s.cap(950, 2110, 'Perspektif belakang')
    s.fit('top', 1540, 1420, 1010, 400); s.lab('canL', 1960, 1870, f'Cannon ×{len_c[h]}', 'mm'); s.lab('hatch', 2060, 1385, 'Tangga ke dek bawah', 'mm'); s.lab('stairL', 2300, 1870, 'Tangga ke atas (kiri & kanan)', 'mm'); s.cap(1550, 1905, 'Atas (tanpa layar)')
    s.d.multiline_text((1550, 1965), stats, INK, T, spacing=12)
    s.d.line([(60, 2185), (2540, 2185)], fill=(205, 190, 165), width=3)
    s.fit('cut', 50, 2230, 1520, 560, 'b'); s.wave(s.pt('sea0')[1], 40, 1590); s.lab('bt', 620 if not c4 else 560, 2235, 'Barrel atas ×2', 'mm'); s.lab('hatch', 900, 2235, 'Lubang tangga', 'mm'); s.lab('blR', 1290, 2815, f'Barrel bawah ×{low[h]}', 'mm'); s.lab('hamR', 420, 2815, f'Tempat tidur kru AI ×{ai[h]}', 'mm')
    if c4: s.lab('cabin', 190, 2235, 'Kabin', 'mm')
    s.cap(60, 2850, 'Potongan memanjang (haluan ke kanan)', 'Garis biru = permukaan laut. ' + room[h])
    s.fit('plan', 1640, 2260, 910, 500); s.lab('balls', 1960, 2790, 'Peluru meriam', 'mm'); s.lab('ham' if c4 else 'hamR', 2400, 2790 if c4 else 2225, 'Tempat tidur gantung', 'mm'); s.lab('blR', 1760, 2225, f'Barrel ×{low[h]}', 'mm'); s.cap(1650, 2850, 'Denah dek bawah', 'Haluan ke kiri.')
    if c4: cols = (('deck', 40, 880, 'Geladak'), ('room', 940, 840, 'Dek bawah (geladak dibuka)'), ('cabin', 1810, 760, 'Isi kabin (atap dibuka)'))
    else: cols = (('deck', 40, 1200, 'Geladak'), ('room', 1300, 1250, 'Dek bawah (geladak dibuka)'))
    for n, x, w, c in cols: s.fit(n, x, 2960, w, 560); s.cap(x + 20, 3550, c)
    s.d.text((62, 3608), notes, MUTE, SM, anchor='lm'); s.im.save(f'{OUT}/Ship{h}_Sketch.png')
low, ai, len_c = {3: 2, 4: 4}, {3: 1, 4: 2}, {3: 6, 4: 8}; room = {3: 'Ruang dek bawah 16 × 31, tinggi 8,9 stud.', 4: 'Ruang dek bawah 20 × 41, tinggi 10,2 stud. Kabin ±29 × 17, tinggi 8.'}
page(3, 'Sketsa · Kapal ke-3', 'Berdek bawah, geladak buritan naik setengah tingkat, tanpa kabin. Boneka biru = pemain (5 stud), jingga = kru AI.', 65, 25, '4 pemain + 1 kru AI · 2 tiang · 4 barrel\n6 cannon (3 per sisi), semua di geladak', 'Dek bawah tanpa jendela karena lantainya di bawah permukaan laut.')
page(4, 'Sketsa · Kapal ke-4', 'Berdek bawah + kabin selebar lambung seperti Wavebreaker, lebih besar. Boneka biru = pemain (5 stud), jingga = kru AI.', 79, 31, '4 pemain + 2 kru AI · 2 tiang · 6 barrel\n8 cannon (4 per sisi), semua di geladak', 'Jendela hanya di kabin; dek bawah tanpa jendela karena lantainya di bawah permukaan laut.')
# barisan: skala sama
s = ShipSheet(3000, 1130, 'Sketsa · Barisan kapal pemain', 'Skala sama. Kapal ke-3 & ke-4 = usulan.'); base, px, x = 790, 9.4, 60; s.wave(base, 40, 2960)
def put(d, span, flip, cap, t, col):
    global x
    from PIL import ImageOps
    a = Image.open(f'{ROOT}/{d}/side.png').convert('RGBA'); a = ImageOps.mirror(a) if flip else a; k = px * span / a.width; bb = a.getbbox(); v = json.load(open(f'{ROOT}/{d}/xy.json'))['side']['sea0'][1]
    c = a.crop(bb).resize((round((bb[2] - bb[0]) * k), round((bb[3] - bb[1]) * k)), Image.LANCZOS); s.im.paste(c, (x, round(base - ((1 - v) * a.height - bb[1]) * k)), c)
    s.d.text((x + c.width / 2, 890), cap, INK, H2, anchor='ma'); s.d.multiline_text((x + c.width / 2, 940), t, col, SM, anchor='ma', align='center', spacing=7); x += c.width + 50
put('s', 56, True, 'Kapal awal', '39 stud · 2 cannon\n1 barrel', MUTE); put('w', 74, False, 'Wavebreaker', '50 × 21 · 3 pemain\n4 cannon · 2 barrel', MUTE)
put('h3', 50 + 26.5 + 8, False, 'Kapal ke-3', '65 × 25 · 4 pemain + 1 AI\n6 cannon · 4 barrel · dek bawah', RED); put('h4', 61 + 32 + 8, False, 'Kapal ke-4', '79 × 31 · 4 pemain + 2 AI\n8 cannon · 6 barrel · dek bawah + kabin', RED)
print('lebar', x); s.im.save(f'{OUT}/Ship3_4_Lineup.png')
