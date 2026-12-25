# Lembar sketsa kapal Skeleton d1-d4: python skeleton_ship_sheet.py <folder render> <folder hasil>
# <folder render> berisi hasil skeleton_ship_sketch.py; pembanding StarterShip = side.png dari starter_ship_sketch.py di <folder render>/starter
from sketch_sheet import *
class S2(Sheet):
    def fit(s, n, x, y, w, h, va='c'):   # potong tepi kosong lalu paskan ke kotak; titik label tetap cocok
        a = Image.open(f'{D}/{n}.png').convert('RGBA'); bb = a.getbbox(); c = a.crop(bb); k = min(w / c.width, h / c.height)
        c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS); px = x + (w - c.width) // 2; py = y + (h - c.height if va == 'b' else (h - c.height) // 2)
        s.im.paste(c, (px, py), c); s.o = (n, px - bb[0] * k, py - bb[1] * k, a.width * k, a.height * k); return s.o
    def scaled(s, n, x, base, px, span, d=None):   # 1 stud = px piksel, garis air di `base`
        d = d or D; a = Image.open(f'{d}/{n}.png').convert('RGBA'); k = px * span / a.width; bb = a.getbbox(); v = json.load(open(f'{d}/xy.json'))[n]['sea0'][1]
        c = a.crop(bb).resize((round((bb[2] - bb[0]) * k), round((bb[3] - bb[1]) * k)), Image.LANCZOS); y = round(base - ((1 - v) * a.height - bb[1]) * k); s.im.paste(c, (x, y), c); return c.width
    def wave(s, y, x0, x1):
        for x in range(int(x0), int(x1), 26): s.d.line([(x, y), (x + 15, y)], fill=SEA, width=3)
# kunci, tingkat, nama, panjang, lebar, tiang, meriam per sisi, HP
SHIPS = (('A', 'd1', 'Sloop', 30, 10, 1, 2, '300'), ('C', 'd2', 'Brigantine', 44, 14, 2, 3, '600'), ('G', 'd3', 'Galleon', 60, 18, 3, 5, '1.000'), ('M', 'd4', "Man o' War", 80, 23, 4, 7, '1.600'))
s = S2(3000, 1080, 'Kapal Skeleton 0 · Barisan d1–d4', 'Tingkat = jumlah tiang. Satu skala untuk semua, haluan ke kanan, garis putus-putus = permukaan air.')
base, px, x = 760, 7.2, 60; s.wave(base, 40, 2960)
for n, sp, d, t, u in [('side', 56, D + '/starter', 'Kapal pemain', '39 stud\n1.200 HP\n1 meriam per sisi')] + [(k + '_side', L * 1.75, None, f'{lv} · {nm}', f'{ma} tiang · {L} stud\n{hp} HP\n{g} meriam per sisi') for k, lv, nm, L, W, ma, g, hp in SHIPS]:
    w = s.scaled(n, x, base, px, sp, d); s.d.text((x + w / 2, 855), t, INK, H2, anchor='ma'); s.d.multiline_text((x + w / 2, 905), u, MUTE if n == 'side' else RED, SM, anchor='ma', align='center', spacing=6); x += w + 50
print('lebar barisan', x); s.im.save(f'{OUT}/SkeletonShip_0_Barisan.png')
def page(i, k, sub, hero, stern, notes):
    _, lv, nm, L, W, ma, g, hp = SHIPS[i - 1]; s = S2(2600, 2420, f'Kapal Skeleton {i} · {lv} {nm}', sub)
    s.fit(k + '_side', 60, 170, 1560, 1120, 'b'); h = s.o; y = s.pt('sea0')[1]; s.wave(y, 50, 1640); s.dim(s.pt(k + 'stern')[0], s.pt(k + 'bow')[0], f'{L} stud', 1312); s.cap(70, 1350, 'Samping')
    for key, a, b, t, an in hero: s.lab(key, a, b, t, an, o=h)
    s.fit(k + '_front', 1700, 170, 820, 1120, 'b'); s.wave(s.pt('sea0')[1], 1690, 2540); s.dim(s.pt(k + 'L')[0], s.pt(k + 'R')[0], f'{W} stud', 1312); s.cap(1720, 1350, 'Depan')
    s.fit(k + '_hero', 60, 1430, 1000, 860); s.cap(70, 2310, 'Perspektif depan')
    s.fit(k + '_stern', 1120, 1430, 680, 500); h = s.o; s.cap(1130, 1950, 'Buritan melengkung')
    for key, a, b, t, an in stern: s.lab(key, a, b, t, an, o=h)
    s.fit(k + '_bow', 1860, 1430, 680, 500); s.cap(1870, 1950, 'Haluan')
    s.d.multiline_text((1130, 2060), notes, INK, T, spacing=14); s.im.save(f"{OUT}/SkeletonShip_{i}_{lv}_{nm.replace(' ', '').replace(chr(39), '')}.png")
page(1, 'A', 'Paling polos: kayu lapuk, belum ada tulang di luar lambung.', [('Ajib', 1330, 330, 'Layar segitiga depan', 'lm'), ('Ahole', 1130, 1230, 'Papan bolong', 'lm')], [],
     'Layar: 2 persegi + 1 segitiga depan.\nHaluan: gelungan kayu sederhana.\n1 lentera di buritan. Awak patung: 2.')
page(2, 'C', 'Mulai ditumbuhi tulang: 3 pasang rusuk dan gelungan haluan dari tulang.', [('Cgaff', 80, 260, 'Layar samping belakang', 'lm'), ('Crib', 1240, 1250, 'Rusuk', 'lm')], [],
     'Layar: 3 persegi + 1 samping belakang + 2 segitiga depan.\nHaluan: gelungan tulang.\n1 lentera di buritan. Awak patung: 3, satu bertopi.')
page(3, 'G', 'Lima pasang rusuk, tulang belakang memanjat haluan, aura hanya samar di celah papan.', [('Ggaff', 80, 260, 'Layar samping belakang', 'lm'), ('Gaura', 700, 1262, 'Aura samar di celah papan', 'lm'), ('Gspine', 1330, 1250, 'Ruas tulang belakang', 'lm')], [],
     'Layar: 7 persegi + 1 samping belakang + 1 di antara tiang + 3 segitiga depan.\nHaluan: tulang belakang naik dari garis air sampai gelungan.\n1 lentera di buritan (sebelumnya 3). Awak patung: 4.')
page(4, 'M', 'Kapal terbesar: 4 tiang (yang belakang patah), dua geladak meriam, tujuh pasang rusuk.', [('Mgaff', 80, 260, 'Layar samping belakang', 'lm'), ('Mwheel', 1240, 250, 'Lambang roda kemudi patah', 'lm'), ('Mspine', 1330, 1250, 'Ruas tulang belakang', 'lm')], [],
     'Layar: 9 persegi + 1 samping belakang + 1 di antara tiang + 3 segitiga depan.\nLambang roda patah = roda di punggung Bone Warden (Skeleton d4).\n1 lentera di buritan. Awak patung: 6, satu di keranjang tiang.')
