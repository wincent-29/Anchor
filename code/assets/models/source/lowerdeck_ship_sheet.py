# Lembar sketsa kapal ke-5 + barisan kelima kapal pemain: python lowerdeck_ship_sheet.py <folder render induk> <folder hasil>
#   <induk>/h5 = lowerdeck_ship_sketch.py (HULL=5); /h3, /h4 = sama, tampak side; /w = wavebreaker_cabin_sketch.py side; /s = starter_ship_sketch.py side
import sys; ROOT = sys.argv[1]; sys.argv[1] = f'{ROOT}/h5'
import json
from sketch_sheet import *
s = ShipSheet(2600, 3900, 'Sketsa · Kapal ke-5', 'Tiga tiang, geladak depan naik, kabin selebar lambung, satu dek bawah. Boneka biru = pemain (5 stud), jingga = kru AI.')
s.fit('side', 50, 190, 1480, 1030, 'b'); s.wave(s.pt('sea0')[1], 40, 1540); s.dim(s.pt('bow')[0], s.pt('stern')[0], '97 stud (Sovereign 85)', 1240); s.cap(60, 1290, 'Samping (kiri kapal)')
for k, x, y, t in (('jib', 190, 420, 'Side sail'), ('main0', 400, 300, 'Layar 1'), ('main1', 640, 235, 'Layar 2'), ('main2', 1010, 330, 'Layar 3'), ('back', 1370, 480, 'Back sail'), ('helm', 1430, 850, 'Helm'), ('ladder', 560, 1195, 'Tangga tali (E)')): s.lab(k, x, y, t, 'mm')
for n, x, c in (('front', 1580, 'Depan'), ('rear', 2090, 'Belakang')):
    s.fit(n, x, 190, 460, 1030, 'b'); s.wave(s.pt('sea0')[1], x, x + 460); s.cap(x + 20, 1290, c)
    if n == 'front': s.dim(s.pt('L')[0], s.pt('R')[0], '35 stud (Sovereign 31)', 1240)
s.fit('hero', 40, 1380, 860, 740); s.cap(60, 2140, 'Perspektif depan'); s.fit('aft', 930, 1380, 560, 740); s.cap(950, 2140, 'Perspektif belakang')
s.fit('top', 1540, 1440, 1010, 400); s.lab('foreS', 1830, 1400, 'Tangga geladak depan ×2', 'mm'); s.lab('canL', 1900, 1890, 'Cannon ×8', 'mm'); s.lab('hatch', 2230, 1400, 'Tangga ke dek bawah', 'mm'); s.lab('stairL', 2300, 1890, 'Tangga ke kemudi ×2', 'mm'); s.cap(1550, 1930, 'Atas (tanpa layar)')
s.d.multiline_text((1550, 1985), '5 pemain + 2 kru AI · 3 tiang\n8 cannon (4 per sisi), semua di geladak utama\n8 barrel (2 atas, 6 bawah)', INK, T, spacing=12)
s.d.line([(60, 2215), (2540, 2215)], fill=(205, 190, 165), width=3)
s.fit('cut', 50, 2310, 1560, 480, 'b'); s.wave(s.pt('sea0')[1], 40, 1630)
for k, x, y, t in (('cabin', 200, 2275, 'Kabin'), ('bt', 480, 2275, 'Barrel atas ×2'), ('hatch', 800, 2275, 'Lubang tangga'), ('fore', 1330, 2275, 'Geladak depan'), ('bl', 1190, 2830, 'Barrel bawah ×6')): s.lab(k, x, y, t, 'mm')
s.cap(60, 2870, 'Potongan memanjang (haluan ke kanan)', 'Garis biru = permukaan laut. Dek bawah 32 × 49, tinggi 10,6 stud.')
s.fit('plan', 1700, 2270, 840, 560); s.cap(1710, 2870, 'Denah dek bawah', 'Haluan ke kiri. Sengaja lapang.')
for n, x, y, w, h, c in (('deck', 40, 2990, 780, 780, 'Geladak'), ('fored', 840, 2990, 620, 780, 'Geladak depan'), ('room', 1480, 2990, 600, 780, 'Dek bawah (geladak dibuka)'), ('cabin', 2100, 2990, 460, 780, 'Isi kabin (atap dibuka)')): s.fit(n, x, y, w, h, 'b'); s.cap(x + 15, 3800, c)
s.im.save(f'{OUT}/Ship5_Sketch.png')
# barisan: skala sama
s = ShipSheet(3000, 1000, 'Sketsa · Barisan kapal pemain', 'Skala sama. Kapal ke-5 = usulan.'); base, px, x = 690, 6.75, 60; s.wave(base, 40, 2960)
def put(d, flip, px_ref, cap, t, col):   # px_ref = (titik a, titik b, jarak stud) atau bentang tampak
    global x
    from PIL import ImageOps
    a = Image.open(f'{ROOT}/{d}/side.png').convert('RGBA'); a = ImageOps.mirror(a) if flip else a; v = json.load(open(f'{ROOT}/{d}/xy.json'))['side']; k = px * px_ref / (abs(v['bow'][0] - v['stern'][0]) * a.width); bb = a.getbbox()
    c = a.crop(bb).resize((round((bb[2] - bb[0]) * k), round((bb[3] - bb[1]) * k)), Image.LANCZOS); s.im.paste(c, (x, round(base - ((1 - v['sea0'][1]) * a.height - bb[1]) * k)), c)
    s.d.text((x + c.width / 2, 780), cap, INK, H2, anchor='ma'); s.d.multiline_text((x + c.width / 2, 830), t, col, SM, anchor='ma', align='center', spacing=7); x += c.width + 45
put('s', True, 39, 'Kapal awal', '39 stud\n2 pemain + 1 AI\n2 cannon', MUTE); put('w', False, 50, 'Wavebreaker', '50 × 21\n3 pemain\n4 cannon', MUTE)
put('h3', False, 69, 'Tradewind', '69 × 25\n4 pemain + 1 AI\n6 cannon', MUTE); put('h4', False, 85, 'Sovereign', '85 × 31\n4 pemain + 2 AI\n6 cannon', MUTE); put('h5', False, 97, 'Kapal ke-5', '97 × 35\n5 pemain + 2 AI\n8 cannon', RED)
print('lebar', x); s.im.save(f'{OUT}/Ship5_Lineup.png')
