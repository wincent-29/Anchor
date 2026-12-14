# Lembar sketsa StarterShip: python starter_ship_sheet.py <folder render> <folder hasil>
from sketch_sheet import *
# ---------- lembar 1: kapal utuh
s = Sheet(2600, 2400, 'Sketsa 1 · Kapal awal (StarterShip)', 'Semua tampak berasal dari satu bentuk berskala, jadi ukurannya pasti cocok. Boneka biru = pemain setinggi 5 stud.')
o = s.pic('side', 30, 170, 1300); y = s.sea(50, 1310); s.d.text((1310, y + 8), 'garis air', SEA, SM, anchor='ra')
s.dim(s.pt('stern')[0], s.pt('bow')[0], '39 stud', s.pt('keel')[1] + 28)
s.lab('ladder', 900, 1000, 'Tangga tali', 'lm')
s.lab('rudder', 60, 1010, 'Daun kemudi', 'lm'); s.cap(60, 1120, 'Samping (starboard)', 'Haluan ke kanan. Layar utama dilihat dari tepinya.')
for n, x, c, t in (('front', 1400, 'Depan', 'Meriam kiri & kanan sejajar'), ('rear', 2000, 'Belakang', 'Papan nama dan lentera')):
    s.pic(n, x, 170, 610); s.sea(x + 20, x + 590); s.cap(x + 70, 1060, c, t)
    if n == 'front': s.dim(s.pt('L')[0], s.pt('R')[0], '12,8 stud', s.pt('keel')[1] + 24)
s.lab('name', 2330, 1010, 'Papan nama', 'lm')
s.pic('top', 40, 1290, 1250); s.cap(60, 1770, 'Atas (tanpa layar)', 'Haluan ke kiri. Kedua meriam di garis yang sama,\njalur tengah selebar ±4,8 stud tetap kosong.')
s.lab('cannonR', 1090, 1290, 'Cannon', 'lm'); s.lab('helm', 1010, 1735, 'Helm', 'lm'); s.lab('mast', 560, 1735, 'Tiang', 'lm'); s.lab('barrel', 250, 1290, 'Barrel', 'lm')
s.pic('hero', 1280, 1250, 1290); s.cap(1400, 2180, 'Perspektif', 'Layar utama mulai 8 stud di atas dek,\njadi pandangan dan kamera di dek tetap lega.')
s.lab('main', 1560, 1330, 'Layar utama', 'rm'); s.lab('fig', 2330, 2000, 'Figurehead:\nbelum ada', 'lm')
s.cap(60, 1960, 'Yang diperbaiki dari gambar awalmu')
s.d.multiline_text((62, 2016), '1.  Bukaan meriam kiri dan kanan sekarang sejajar.\n2.  Haluan meninggi dan tiap sisi punya lis gelap, ala kapal Arcane Odyssey.\n3.  Figurehead hanya berupa dudukan kosong di ujung haluan.\n4.  Meriam di antara tiang dan kemudi, di bagian dek yang paling lebar.\n5.  Ukuran mengikuti kapal greybox. Di kode, letak meriam di Config perlu disesuaikan.', INK, T, spacing=16)
s.im.save(f'{OUT}/StarterShip_1_Kapal.png')

# ---------- lembar 2: komponen
s = Sheet(2600, 2420, 'Sketsa 2 · Komponen kapal', 'Tiap komponen = model terpisah yang dipasang ke titik slot di Hull. Bahan sengaja sederhana supaya upgrade terasa.')
P = [('p_hull', 'Hull ×1', 'Kayu cokelat polos. Tiang & tangga\nmenyatu dengan Hull.'), ('p_helm', 'Helm ×1', 'Roda kayu biasa, 8 jari-jari,\ntanpa ukiran. Buff kapal.'),
     ('p_cannon', 'Cannon ×2', 'Besi polos, kereta kayu 4 roda.\nSatu part per slot.'), ('p_main', 'Sail ×1', 'Kain putih polos tanpa lambang.'), ('p_barrel', 'Barrel ×1', 'Tong kayu biasa. Membuka stok kru.')]
for i, (n, c, t) in enumerate(P):
    x = 40 + i * 510; s.d.rounded_rectangle([x, 170, x + 480, 770], 16, outline=(205, 190, 165), width=3); s.pic(n, x + 10, 185, 460); s.cap(x + 24, 606, c, t)
s.cap(60, 810, 'Hull kosong dan titik slotnya'); s.pic('empty', 40, 850, 1250)
s.lab('slotCR', 240, 1150, 'Cannon', 'rm'); s.lab('slotCL', 720, 1010, 'Cannon', 'lm'); s.lab('slotH', 250, 1010, 'Helm', 'rm'); s.lab('masttop', 800, 1140, 'Sail (tiang)', 'lm'); s.lab('slotB', 420, 1640, 'Barrel', 'rm'); s.lab('fig', 1010, 1770, 'Figurehead (kosong)', 'lm')
s.cap(1340, 810, 'Hasil rakitan')
s.pic('hero', 1330, 850, 1180)
s.d.line([(60, 1800), (2540, 1800)], fill=(205, 190, 165), width=3)
s.pic('deck', 1440, 1800, 840); s.lab('man', 1370, 2060, 'Juru mudi', 'rm'); s.lab('cannonR', 2230, 2180, 'Cannon', 'lm'); s.lab('cannonL', 1370, 1920, 'Cannon', 'rm'); s.lab('barrel', 2230, 1930, 'Barrel', 'lm')
s.cap(60, 1840, 'Jumlah part di kapal awal')
for i, (a, b, c) in enumerate((('Hull', '1', 'HP, jumlah slot, kapasitas'), ('Helm', '1', 'Buff kapal'), ('Sail', '1', 'Kecepatan & belok'), ('Cannon', '2', 'Damage'), ('Figurehead', '0', 'Buff pemain, didapat nanti'), ('Barrel', '1', 'Stok kru, ikut Hull'))):
    y = 1910 + i * 62; s.d.text((62, y), a, INK, T); s.d.text((330, y), '×' + b, RED, H2, anchor='la'); s.d.text((440, y), c, MUTE, T); s.d.line([(60, y + 48), (960, y + 48)], fill=(222, 210, 188), width=2)
s.im.save(f'{OUT}/StarterShip_2_Komponen.png')
