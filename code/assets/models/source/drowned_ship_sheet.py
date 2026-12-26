# Lembar sketsa kapal Drowned d1-d4: python drowned_ship_sheet.py <folder render> <folder hasil>
# <folder render> berisi hasil drowned_ship_sketch.py; pembanding kapal pemain = side.png dari starter_ship_sketch.py di <folder render>/starter
from sketch_sheet import *
# kunci, tingkat, nama, panjang, lebar, tiang, meriam per sisi, HP
SHIPS = (('A', 'd1', 'Sloop', 38, 14, 1, 2, '300'), ('C', 'd2', 'Brigantine', 54, 20, 2, 3, '600'), ('G', 'd3', 'Galleon', 73, 26.4, 3, 5, '1.000'), ('M', 'd4', "Man o' War", 95, 34, 4, 7, '1.600'))
s = ShipSheet(3000, 1080, 'Kapal Drowned 0 · Barisan d1–d4', 'Kapal karam yang naik lagi dari dasar laut. Tingkat = jumlah tiang, ukuran sama dengan kapal Skeleton, satu skala untuk semua.')
base, px, x = 760, 6.2, 60; s.wave(base, 40, 2960)
for n, sp, d, t, u in [('side', 56, D + '/starter', 'Kapal pemain', '39 stud\n1.200 HP\n1 meriam per sisi')] + [(k + '_side', L * 1.75, None, f'{lv} · {nm}', f'{ma} tiang · {L} stud\n{hp} HP\n{g} meriam per sisi') for k, lv, nm, L, W, ma, g, hp in SHIPS]:
    w = s.scaled(n, x, base, px, sp, d); s.d.text((x + w / 2, 855), t, INK, H2, anchor='ma'); s.d.multiline_text((x + w / 2, 905), u, MUTE if n == 'side' else RED, SM, anchor='ma', align='center', spacing=6); x += w + 45
print('lebar barisan', x); s.im.save(f'{OUT}/DrownedShip_0_Barisan.png')
def page(i, k, sub, labels, notes):
    _, lv, nm, L, W, ma, g, hp = SHIPS[i - 1]; s = ShipSheet(2600, 2420, f'Kapal Drowned {i} · {lv} {nm}', sub)
    s.fit(k + '_side', 60, 170, 1560, 1120, 'b'); h = s.o; y = s.pt('sea0')[1]; s.wave(y, 50, 1640); s.dim(s.pt(k + 'stern')[0], s.pt(k + 'bow')[0], f'{L} stud', 1312); s.cap(70, 1350, 'Samping')
    for key, a, b, t, an in labels: s.lab(key, a, b, t, an, o=h)
    s.fit(k + '_front', 1700, 170, 820, 1120, 'b'); s.wave(s.pt('sea0')[1], 1690, 2540); s.dim(s.pt(k + 'L')[0], s.pt(k + 'R')[0], f'{W} stud'.replace('.', ','), 1312); s.cap(1720, 1350, 'Depan')
    s.fit(k + '_hero', 60, 1430, 1000, 860); s.cap(70, 2310, 'Perspektif depan')
    s.fit(k + '_stern', 1120, 1430, 680, 500); s.cap(1130, 1950, 'Buritan'); s.fit(k + '_bow', 1860, 1430, 680, 500); s.cap(1870, 1950, 'Haluan')
    s.d.multiline_text((1130, 2050), notes, INK, T, spacing=14); s.im.save(f"{OUT}/DrownedShip_{i}_{lv}_{nm.replace(' ', '').replace(chr(39), '')}.png")
page(1, 'A', 'Paling polos: kapal kecil yang lama terendam. Pasangan Drowned d1 (rambut rumput laut, senjata jangkar).', [('Aanchor', 1240, 1262, 'Jangkar berkarat', 'lm'), ('Akelp', 700, 1262, 'Rumput laut', 'lm'), ('Aalgae', 1130, 260, 'Bawah layar berlumut', 'lm')],
     'Layar: 2 persegi + 1 samping belakang + 1 segitiga depan.\nHaluan: gelungan kayu sederhana, tanpa kepala.\n1 lentera di buritan. Awak patung: 2.')
page(2, 'C', 'Mulai ditumbuhi laut. Pasangan Barnacled Drowned (bahu kanan bongkah teritip, jenggot rumput laut).', [('Cbarn', 1200, 1262, 'Bongkah teritip (kanan saja)', 'lm'), ('Cbeard', 1360, 330, 'Jenggot rumput laut', 'lm'), ('Cnet', 90, 330, 'Jaring ikan berpelampung', 'lm')],
     'Layar: 3 persegi + 1 samping belakang + 1 di antara tiang + 2 segitiga.\nSisi kiri tidak kembar: tanpa bongkah teritip, jaringnya di tengah.\n1 lentera di buritan. Awak patung: 3.')
page(3, 'G', 'Ikan laut dalam. Pasangan Abyssal Drowned (umpan menyala, kulit bertitik cahaya, sirip punggung).', [('Glure', 1390, 330, 'Umpan = lentera', 'lm'), ('Gface', 1290, 1262, 'Kepala ikan, tertanam', 'lm'), ('Gfan', 330, 300, 'Layar sirip', 'lm'), ('Gfin', 90, 300, 'Sirip punggung', 'lm'), ('Gdots', 860, 1262, 'Titik cahaya redup', 'lm')],
     'Layar: 7 persegi + 1 layar sirip + 1 di antara tiang + 3 segitiga.\nHaluan: separuh belakang kepala terbenam di lambung.\nTanpa lentera buritan, umpan menggantikannya. Awak patung: 4.')
page(4, 'M', 'Kapal terbesar. Pasangan Tide Warden (mahkota karang, bahu cangkang, pedang hiu gergaji, tiang patah berlentera).', [('Mram', 1330, 1262, 'Tanduk hiu gergaji', 'lm'), ('Mplate', 930, 1262, 'Cangkang berduri', 'lm'), ('Mcoral', 90, 330, 'Mahkota karang', 'lm'), ('Mlamp', 420, 330, 'Lentera di tiang patah', 'lm'), ('Memb', 1130, 260, 'Jangkar bermahkota karang', 'lm'), ('Mhole', 440, 1262, 'Karang dari lubang lambung', 'lm')],
     'Layar: 9 persegi + 1 samping belakang + 1 di antara tiang + 3 segitiga.\nHaluan: tanduk hiu gergaji dijepit capit, dua geladak meriam.\n1 lentera, di tiang patah. Awak patung: 6, satu di keranjang tiang.')
