# Lembar sketsa kapal Skeleton: python skeleton_ship_sheet.py <folder render> <folder hasil>
# <folder render> berisi hasil skeleton_ship_sketch.py; pembanding StarterShip = side.png dari starter_ship_sketch.py di <folder render>/starter
from sketch_sheet import *
class S2(Sheet):
    def fit(s, n, x, y, w, h, va='c'):   # potong tepi kosong lalu paskan ke kotak; titik label tetap cocok
        a = Image.open(f'{D}/{n}.png').convert('RGBA'); bb = a.getbbox(); c = a.crop(bb); k = min(w / c.width, h / c.height)
        c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS); px = x + (w - c.width) // 2; py = y + (h - c.height if va == 'b' else (h - c.height) // 2)
        s.im.paste(c, (px, py), c); s.o = (n, px - bb[0] * k, py - bb[1] * k, a.width * k, a.height * k); return s.o
    def scaled(s, n, x, base, px, span, sea='sea0', d=None):   # 1 stud = px piksel, garis air di `base`, haluan ke kanan; x = tepi kiri isi
        import os
        d = d or D; a = Image.open(f'{d}/{n}.png').convert('RGBA'); k = px * span / a.width; bb = a.getbbox(); v = json.load(open(f'{d}/xy.json'))[n][sea][1]
        c = a.crop(bb).resize((round((bb[2] - bb[0]) * k), round((bb[3] - bb[1]) * k)), Image.LANCZOS); y = round(base - ((1 - v) * a.height - bb[1]) * k); s.im.paste(c, (x, y), c); return c.width
    def wave(s, y, x0, x1):
        for x in range(int(x0), int(x1), 26): s.d.line([(x, y), (x + 15, y)], fill=SEA, width=3)
SPAN = {n: L * 1.62 for n, L in (('A', 30), ('C', 48), ('G', 68))}
# ---------- 0: barisan
s = S2(2800, 1200, 'Kapal Skeleton 0 · Barisan', 'Satu skala untuk semua, dilihat dari samping. Haluan ke kanan, garis putus-putus = permukaan air.')
base, px, x = 890, 10.7, 60; s.wave(base, 40, 2760)
for n, sp, d, t, u in (('side', 56, D + '/starter', 'Kapal pemain', '39 stud · 1.200 HP · 1 meriam per sisi'), ('A_side', SPAN['A'], None, 'Skeleton Sloop', '30 stud · 300 HP · 2 meriam per sisi'),
                    ('C_side', SPAN['C'], None, 'Skeleton Brigantine', '48 stud · 600 HP · 3 meriam per sisi'), ('G_side', SPAN['G'], None, 'Skeleton Galleon', '68 stud · 1.000 HP · 5 meriam per sisi')):
    w = s.scaled(n, x, base, px, sp, d=d); s.d.text((x + w / 2, 1000), t, INK, H2, anchor='ma'); s.d.multiline_text((x + w / 2, 1046), u.replace(' · ', '\n'), RED if n != 'side' else MUTE, SM, anchor='ma', align='center', spacing=6); x += w + 62
print('lebar barisan', x); s.im.save(f'{OUT}/SkeletonShip_0_Barisan.png')
# ---------- 1-3: tiap kapal
def page(i, n, title, sub, L, W, labs, notes):
    s = S2(2600, 2300, f'Kapal Skeleton {i} · {title}', sub)
    s.fit(n + '_hero', 60, 180, 1560, 1180); h = s.o
    for key, x, y, t, a in labs.get('hero', []): s.lab(key, x, y, t, a, o=h)
    s.fit(n + '_back', 1680, 180, 860, 900); h = s.o; s.cap(1760, 1100, 'Belakang')
    for key, x, y, t, a in labs.get('back', []): s.lab(key, x, y, t, a, o=h)
    s.cap(70, 1370, 'Perspektif depan')
    s.fit(n + '_side', 60, 1450, 1000, 640, 'b'); y = s.pt('sea0')[1]; s.wave(y, 50, 1080); s.dim(s.pt(n + 'stern')[0], s.pt(n + 'bow')[0], f'{L} stud', 2110); s.cap(70, 2170, 'Samping')
    s.fit(n + '_front', 1120, 1450, 440, 640, 'b'); y = s.pt('sea0')[1]; s.wave(y, 1110, 1570); s.dim(s.pt(n + 'L')[0], s.pt(n + 'R')[0], f'{W} stud', 2110); s.cap(1130, 2170, 'Depan')
    s.cap(1680, 1230, 'Haluan dari dekat'); s.fit(n + '_bow', 1680, 1290, 860, 560)
    s.d.multiline_text((1680, 1890), notes, INK, T, spacing=13); s.im.save(f'{OUT}/SkeletonShip_{i}_{title.split()[-1]}.png')
page(1, 'A', 'Skeleton Sloop', 'Layer 2-3. Kapal lapuk dengan kepala tengkorak kecil. Paling polos.', 30, 10,
     dict(hero=[('Ahole', 330, 1300, 'Papan bolong,\nrusuk tulang terlihat', 'lm'), ('Askull', 1330, 1270, 'Kepala tengkorak', 'lm'), ('Asail', 1180, 420, 'Layar biru tua sobek', 'lm')], back=[('Alamp', 1720, 330, 'Lentera biru pucat', 'lm')]),
     'Tanda dari jauh: 1 tiang, tanpa rusuk di luar lambung.\nAwak di dek: 2 Skeleton (patung).\n2 meriam per sisi, menembus pagar dek.')
page(2, 'C', 'Skeleton Brigantine', 'Layer 3-4. Empat pasang rusuk raksasa mulai mencengkeram haluan.', 48, 15,
     dict(hero=[('Crib', 330, 1330, 'Rusuk raksasa', 'lm'), ('Cskull', 1330, 1290, 'Kepala tengkorak', 'lm'), ('Cspine', 1330, 500, 'Cucur dari\ntulang belakang', 'lm')], back=[('Cq', 1720, 1040, 'Buritan naik', 'lm')]),
     'Tanda dari jauh: 2 tiang dan rusuk di haluan.\nAwak di dek: 3 + 1 pengintai di keranjang tiang.\n3 meriam per sisi, layar belakang miring dan robek.')
page(3, 'G', 'Skeleton Galleon', 'Layer 4. Lambungnya jadi rongga dada: rusuk penuh dengan inti kabut menyala di dalam.', 68, 20,
     dict(hero=[('Gcore', 300, 1330, 'Inti kabut menyala', 'lm'), ('Gskull', 1330, 1310, 'Rahang terbuka,\nlentera di mulut', 'lm'), ('Gspine', 1330, 560, 'Cucur dari\ntulang belakang', 'lm')], back=[('Gmast', 1700, 330, 'Tiang patah', 'lm'), ('Gwin', 1700, 1040, 'Jendela kabin menyala', 'lm')]),
     'Tanda dari jauh: 3 tiang (belakang patah) dan cahaya di dada.\nAwak di dek: 5 + 1 pengintai di keranjang tiang.\n5 meriam per sisi di bawah dek, buritan tinggi berkabin.')
