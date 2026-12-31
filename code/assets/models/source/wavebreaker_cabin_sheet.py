# Lembar sketsa Wavebreaker versi kabin: python wavebreaker_cabin_sheet.py <folder render> <folder hasil>
from sketch_sheet import *
s = ShipSheet(2600, 2420, 'Sketsa 1 · Kapal kedua (Wavebreaker) · rev 2', 'Kabin selebar lambung sampai ujung buritan, side sail menyatu dengan haluan, kapal lebih lebar. Boneka biru = pemain setinggi 5 stud.')
s.fit('side', 50, 170, 1400, 1040, 'b'); y = s.pt('sea0')[1]; s.wave(y, 40, 1460); s.dim(s.pt('bow')[0], s.pt('stern')[0], '50 stud (rev 1: 47, kapal awal 39)', 1232); s.cap(60, 1290, 'Samping (kiri kapal)', 'Haluan ke kiri, sama dengan gambarmu.')
s.lab('side', 300, 330, 'Side sail', 'mm'); s.lab('main', 900, 330, 'Layar utama', 'lm'); s.lab('helm', 1230, 640, 'Helm', 'lm'); s.lab('stair', 900, 700, 'Tangga luar', 'mm'); s.lab('ladder', 330, 1180, 'Tangga tali: tekan E = langsung ke dek', 'mm'); s.lab('sprit', 170, 960, 'Tiang haluan', 'mm')
for n, x, c, t in (('front', 1500, 'Depan', '2 meriam per sisi'), ('rear', 2060, 'Belakang', 'Kabin selebar lambung')):
    s.fit(n, x, 170, 500, 1040, 'b'); s.wave(s.pt('sea0')[1], x, x + 500); s.cap(x + 20, 1290, c, t)
    if n == 'front': s.dim(s.pt('L')[0], s.pt('R')[0], '21 stud (rev 1: 17)', 1232)
s.fit('hero', 40, 1410, 900, 850); s.cap(60, 2300, 'Perspektif depan')
s.fit('aft', 960, 1410, 620, 850); s.cap(980, 2300, 'Perspektif belakang')
s.fit('top', 1620, 1430, 940, 400); s.lab('cannonR', 2100, 1405, 'Cannon ×4', 'mm'); s.lab('stairtop', 2260, 1860, 'Tangga', 'mm'); s.lab('roof', 2480, 1860, 'Atap', 'mm'); s.cap(1630, 1890, 'Atas (tanpa layar)', 'Haluan ke kiri. Tidak ada ruang di luar kabin.')
s.d.multiline_text((1630, 2020), '3 pemain · 4 meriam · 1 tiang · 2 barrel di kabin\nBonus kru AI: tidak ada\nGeladak depan kabin datar dan lapang', INK, T, spacing=16)
s.im.save(f'{OUT}/WavebreakerCabin_1_Kapal.png')

s = ShipSheet(2600, 2160, 'Sketsa 2 · Kabin & side sail · rev 2', 'Side sail bukan komponen tersendiri: ia ikut layar yang terpasang di tiangnya.')
s.fit('deck', 50, 170, 1200, 900); s.lab('helm', 300, 210, 'Helm di atap kabin', 'mm'); s.lab('door', 300, 330, 'Pintu terbuka, lebar 5', 'mm'); s.lab('stair', 1160, 760, 'Tangga luar', 'lm'); s.cap(60, 1090, 'Geladak & kabin', 'Tangga berdiri di depan kabin, menempel di sisi kiri lambung.')
s.fit('room', 1330, 170, 1220, 900); s.lab('barrel', 2380, 230, 'Barrel ×2', 'mm'); s.cap(1340, 1090, 'Isi kabin (atap dibuka)', 'Ruang dalam ±18 × 12 stud, tinggi 7 stud (rev 1: 8 × 9). Barrel stok, bangku, lentera.')
s.d.line([(60, 1190), (2540, 1190)], fill=(205, 190, 165), width=3)
for i, (n, c, t) in enumerate((('sail1', 'Tanpa side sail', 'Stat layar ×1 (seperti kapal awal)'), ('sail2', 'Dengan side sail', 'Stat layar ×1,5'), ('sail3', 'Layar diganti', 'Side sail ikut berganti, tetap ×1,5'))):
    x = 60 + i * 850; s.fit(n, x, 1250, 780, 700); s.cap(x + 20, 1980, c, t); s.lab('main', x + 640, 1330, 'Layar utama', 'mm')
    if i: s.lab('side', x + 110, 1330, 'Side sail', 'mm')
s.im.save(f'{OUT}/WavebreakerCabin_2_KabinSideSail.png')
