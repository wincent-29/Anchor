# Lembar sketsa kapal ke-6 & ke-7 + barisan ketujuh kapal pemain: python lowerdeck_ship_sheet_67.py <folder render induk> <folder hasil>
#   <induk>/h6, /h7 = lowerdeck_ship_sketch.py (HULL=6 / 7); /h3, /h4, /h5 = sama, tampak side; /w = wavebreaker_cabin_sketch.py side; /s = starter_ship_sketch.py side
import sys, json; ROOT = sys.argv[1]; sys.argv[1] = f'{ROOT}/h6'
import sketch_sheet as K
from sketch_sheet import *
from PIL import ImageOps
def page(h, title, sub, dimL, dimW, side, facts, cutlabs, cutsub, topl, last, rowh=760):
    K.D = f'{ROOT}/h{h}'; K.XY = json.load(open(f'{K.D}/xy.json')); s = ShipSheet(2600, 3200 + rowh, title, sub)
    s.fit('side', 50, 190, 1480, 1030, 'b'); s.wave(s.pt('sea0')[1], 40, 1540); s.dim(s.pt('bow')[0], s.pt('stern')[0], dimL, 1240); s.cap(60, 1290, 'Samping (kiri kapal)'); o = s.o
    for k, x, y, t in side: s.lab(k, x, y, t, 'mm', o=o)
    for n, x, c in (('front', 1580, 'Depan'), ('rear', 2090, 'Belakang')):
        s.fit(n, x, 190, 460, 1030, 'b'); s.wave(s.pt('sea0')[1], x, x + 460); s.cap(x + 20, 1290, c)
        if n == 'front': s.dim(s.pt('L')[0], s.pt('R')[0], dimW, 1240)
    s.fit('hero', 40, 1380, 860, 740); s.cap(60, 2140, 'Perspektif depan'); s.fit('aft', 930, 1380, 560, 740); s.cap(950, 2140, 'Perspektif belakang')
    s.fit('top', 1540, 1440, 1010, 400); [s.lab(k, x, y, t, 'mm') for k, x, y, t in topl]; s.cap(1550, 1930, 'Atas (tanpa layar)'); s.d.multiline_text((1550, 1985), facts, INK, T, spacing=12)
    s.d.line([(60, 2215), (2540, 2215)], fill=(205, 190, 165), width=3)
    s.fit('cut', 50, 2330, 1560, 560, 'b'); s.wave(s.pt('sea0')[1], 40, 1630); [s.lab(k, x, y, t, 'mm') for k, x, y, t in cutlabs]
    s.cap(60, 2950, 'Potongan memanjang (haluan ke kanan)', cutsub); s.fit('plan', 1700, 2330, 840, 540); s.cap(1710, 2950, 'Denah dek bawah', 'Haluan ke kiri. Lantai tengah sengaja lapang.')
    for n, x, w, c in last: s.fit(n, x, 3080, w, rowh, 'b'); s.cap(x + 10, 3110 + rowh, c)
    s.im.save(f'{OUT}/Ship{h}_Sketch.png')
DOLL = ' Boneka biru = pemain (5 stud), jingga = kru AI.'
page(6, 'Sketsa · Kapal ke-6', 'Tiga tiang, buritan bertingkat dua dengan kemudi di puncaknya, geladak depan naik, satu dek bawah.' + DOLL, '104 stud (kapal ke-5: 97)', '40 stud (kapal ke-5: 35)',
     (('jib', 190, 420, 'Side sail'), ('main0', 400, 300, 'Layar 1'), ('main1', 640, 235, 'Layar 2'), ('main2', 990, 330, 'Layar 3'), ('back', 1370, 480, 'Back sail'), ('helm', 1270, 800, 'Helm'), ('ladder', 560, 1195, 'Tangga tali (E)')),
     '5 pemain + 3 kru AI · 3 tiang\n10 cannon (5 per sisi), semua di geladak utama\n10 barrel (2 atas, 8 bawah)',
     (('quarter', 300, 2275, 'Geladak tengah buritan'), ('bt', 640, 2275, 'Barrel atas ×2'), ('hatch', 900, 2275, 'Lubang tangga'), ('fore', 1400, 2275, 'Geladak depan'), ('bl', 800, 2920, 'Barrel bawah ×8')),
     'Garis biru = permukaan laut. Dek bawah 37 × 96, tinggi 11,3 stud.',
     (('foreS', 1830, 1400, 'Tangga geladak depan ×2'), ('canL', 1900, 1890, 'Cannon ×10'), ('hatch', 2200, 1400, 'Tangga ke dek bawah'), ('stairP', 2400, 1890, 'Tangga ke kemudi ×2')),
     (('deck', 40, 840, 'Geladak'), ('fored', 900, 500, 'Geladak depan'), ('room', 1420, 720, 'Dek bawah (geladak dibuka)'), ('cabin', 2160, 410, 'Isi kabin (atap dibuka)')))
page(7, 'Sketsa · Kapal ke-7 (terbesar)', 'Empat tiang, kabin depan, buritan berkabin dua tingkat, balkon keliling dari kamar kapten, dua tangga ke dek bawah.' + DOLL, "112 stud (Man o' War musuh: 104)", "47 stud (Man o' War: 46)",
     (('jib', 190, 420, 'Side sail'), ('main0', 380, 300, 'Layar 1'), ('main1', 590, 235, 'Layar 2'), ('main2', 920, 260, 'Layar 3'), ('main3', 1120, 330, 'Layar 4'), ('back', 1400, 450, 'Back sail'), ('helm', 1180, 760, 'Helm'), ('ladder', 560, 1195, 'Tangga tali (E)'), ('galdoor', 1440, 1110, 'Pintu balkon')),
     '6 pemain + 4 kru AI · 4 tiang\n12 cannon (6 per sisi), semua di geladak utama\n12 barrel (2 atas, 10 bawah)',
     (('poop', 190, 2275, 'Kamar kapten'), ('hatch2', 250, 2920, 'Tangga kedua (di dalam kabin)'), ('bt', 620, 2275, 'Barrel atas ×2'), ('hatch', 880, 2275, 'Tangga utama'), ('fcab', 1420, 2275, 'Kabin kru AI'), ('bl', 800, 2920, 'Barrel bawah ×10')),
     'Garis biru = permukaan laut. Dek bawah 44 × 103, tinggi 12,4 stud.',
     (('foreS', 1830, 1400, 'Tangga geladak depan ×2'), ('canL', 1900, 1890, 'Cannon ×12'), ('hatch', 2200, 1400, 'Tangga ke dek bawah'), ('stairP', 2400, 1890, 'Tangga ke kemudi ×2')),
     (('deck', 30, 620, 'Geladak'), ('fcab', 670, 430, 'Isi kabin depan'), ('room', 1120, 580, 'Dek bawah (geladak dibuka)'), ('gallery', 1725, 850, 'Kamar kapten & balkon')), 600)
# barisan: skala sama
s = ShipSheet(4620, 1150, 'Sketsa · Barisan kapal pemain', 'Skala sama. Kapal ke-6 & ke-7 = usulan.'); base, px, x = 810, 6.4, 60; s.wave(base, 40, 4580)
def put(d, flip, L, cap, t, col):
    global x
    a = Image.open(f'{ROOT}/{d}/side.png').convert('RGBA'); a = ImageOps.mirror(a) if flip else a; v = json.load(open(f'{ROOT}/{d}/xy.json'))['side']; k = px * L / (abs(v['bow'][0] - v['stern'][0]) * a.width); bb = a.getbbox()
    c = a.crop(bb).resize((round((bb[2] - bb[0]) * k), round((bb[3] - bb[1]) * k)), Image.LANCZOS); s.im.paste(c, (x, round(base - ((1 - v['sea0'][1]) * a.height - bb[1]) * k)), c)
    s.d.text((x + c.width / 2, 910), cap, INK, H2, anchor='ma'); s.d.multiline_text((x + c.width / 2, 960), t, col, SM, anchor='ma', align='center', spacing=7); x += c.width + 40
for a in (('s', True, 39, 'Kapal awal', '39 stud\n2 pemain + 1 AI\n2 cannon', MUTE), ('w', False, 50, 'Wavebreaker', '50 × 21\n3 pemain\n4 cannon', MUTE), ('h3', False, 69, 'Tradewind', '69 × 25\n4 pemain + 1 AI\n6 cannon', MUTE), ('h4', False, 85, 'Sovereign', '85 × 31\n4 pemain + 2 AI\n6 cannon', MUTE),
          ('h5', False, 97, 'Kapal ke-5', '97 × 35\n5 pemain + 2 AI\n8 cannon', MUTE), ('h6', False, 104, 'Kapal ke-6', '104 × 40\n5 pemain + 3 AI\n10 cannon', RED), ('h7', False, 112, 'Kapal ke-7', '112 × 47\n6 pemain + 4 AI\n12 cannon', RED)): put(*a)
print('lebar', x); s.im.save(f'{OUT}/Ship7_Lineup.png')
