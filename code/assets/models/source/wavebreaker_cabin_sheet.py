# Lembar sketsa Wavebreaker versi kabin: python wavebreaker_cabin_sheet.py <folder render> <folder hasil>
from sketch_sheet import *
s = ShipSheet(2600, 2480, 'Sketsa 1 · Kapal kedua (Wavebreaker)', 'Dari gambarmu: satu tiang, kabin kecil di buritan, kemudi di atap kabin. Tanpa dek bawah. Boneka biru = pemain setinggi 5 stud.')
s.fit('side', 50, 170, 1400, 1040, 'b'); y = s.pt('sea0')[1]; s.wave(y, 40, 1460); s.dim(s.pt('bow')[0], s.pt('stern')[0], '47 stud (kapal awal 39)', 1232); s.cap(60, 1290, 'Samping (kiri kapal)', 'Haluan ke kiri, sama dengan gambarmu.')
s.lab('side', 1130, 250, 'Side sail', 'lm'); s.lab('main', 560, 330, 'Layar utama', 'rm'); s.lab('helm', 1230, 760, 'Helm', 'lm'); s.lab('stair', 860, 740, 'Tangga luar', 'rm'); s.lab('ladder', 380, 1190, 'Tangga tali', 'rm')
for n, x, c, t in (('front', 1500, 'Depan', '2 meriam per sisi'), ('rear', 2060, 'Belakang', 'Jendela kabin & papan nama')):
    s.fit(n, x, 170, 500, 1040, 'b'); s.wave(s.pt('sea0')[1], x, x + 500); s.cap(x + 20, 1290, c, t)
    if n == 'front': s.dim(s.pt('L')[0], s.pt('R')[0], '17 stud', 1232)
s.fit('hero', 40, 1400, 960, 960); s.cap(60, 2380, 'Perspektif depan')
s.fit('aft', 1010, 1400, 640, 800); s.cap(1030, 2380, 'Perspektif belakang')
s.fit('top', 1680, 1420, 880, 400); s.lab('cannonR', 2330, 1400, 'Cannon ×4', 'lm'); s.lab('stairtop', 2260, 1850, 'Tangga', 'mm'); s.cap(1690, 1880, 'Atas (tanpa layar)', 'Haluan ke kiri.')
s.d.multiline_text((1690, 2000), '3 pemain · 4 meriam · 1 tiang · 2 barrel di kabin\nBonus kru AI: tidak ada\nGeladak tengah datar dan lapang\nLorong di kanan kabin tembus ke buritan,\njadi tidak ada tempat buntu untuk terjebak', INK, T, spacing=16)
s.im.save(f'{OUT}/WavebreakerCabin_1_Kapal.png')

s = ShipSheet(2600, 2320, 'Sketsa 2 · Kabin & side sail', 'Side sail bukan komponen tersendiri: ia ikut layar yang terpasang di tiangnya.')
s.fit('deck', 50, 170, 1290, 900); s.lab('helm', 520, 200, 'Helm di atap kabin', 'rm'); s.lab('door', 330, 330, 'Pintu terbuka, lebar 4,6', 'mm'); s.lab('stair', 1170, 640, 'Tangga luar', 'lm'); s.cap(60, 1090, 'Geladak & kabin', 'Pintu tanpa daun. Kemudi 7,4 stud di atas geladak.')
s.fit('room', 1400, 170, 1140, 900); s.lab('barrelR', 1640, 230, 'Barrel ×2', 'mm'); s.cap(1410, 1090, 'Isi kabin (atap dibuka)', 'Ruang dalam 8 × 9,2 stud, tinggi 7 stud: barrel stok, bangku, lentera.')
s.d.line([(60, 1190), (2540, 1190)], fill=(205, 190, 165), width=3)
for i, (n, c, t) in enumerate((('sail1', 'Tanpa side sail', 'Stat layar ×1 (seperti kapal awal)'), ('sail2', 'Dengan side sail', 'Stat layar ×1,5'), ('sail3', 'Layar diganti', 'Side sail ikut berganti, tetap ×1,5'))):
    x = 60 + i * 850; s.fit(n, x, 1210, 780, 900); s.cap(x + 20, 2140, c, t); s.lab('main', x + 130, 1290, 'Layar utama', 'mm')
    if i: s.lab('side', x + 690, 1330, 'Side sail', 'mm')
s.im.save(f'{OUT}/WavebreakerCabin_2_KabinSideSail.png')
