# Lembar sketsa 18 komponen kapal: python ship_parts_sheet.py <folder render> <folder hasil>
# Angka di sini usulan *(AI)*; sumber tetapnya vault/Content_Lists/Ship_Components_and_Tools.md bagian 2-5.
import sys, os, json
if not os.path.exists(f'{sys.argv[1]}/xy.json'): json.dump({}, open(f'{sys.argv[1]}/xy.json', 'w'))
from sketch_sheet import *
TAG = {0: ('PUNYA SEJAK AWAL', (120, 104, 88)), 1: ('TINGKAT I', (96, 122, 70)), 2: ('TINGKAT II', (52, 104, 150)), 3: ('TINGKAT III', (128, 70, 140)), 4: ('FANTASI', (20, 122, 118))}
SETS = {
 's': ('Sail', 'Mengubah cara kapal bergerak. Bentuknya terbaca dari jauh, jadi kru lain langsung tahu kapal ini tipe apa.', [
  ('starter', 'Starter Sail', 0, 'Dasar pembanding', 'Laju 60, tanpa bonus'),
  ('lateen', 'Lateen Sail', 1, 'Lincah berbelok', 'Belok +20%\nLaju −4%'),
  ('batten', 'Battened Sail', 2, 'Cepat jalan, cepat berhenti', 'Akselerasi & rem +35%'),
  ('cloud', 'Cloudchaser Sail', 3, 'Paling kencang di jalur lurus', 'Laju +12%\nBelok −10%'),
  ('storm', 'Stormwing Sail', 4, 'Melesat setelah tembakan jitu', 'Laju +6%, belok +6%\nTembakan Perfect: laju +15%\nselama 5 detik')]),
 'c': ('Cannon', 'Mengubah jarak dan cara menembak. Dijual sepasang (kiri dan kanan), boleh campur jenis.', [
  ('starter', 'Starter Cannon', 0, 'Serba bisa', '60 damage / 3 dtk\nJarak 240'),
  ('carronade', 'Carronade', 1, 'Sakit dari dekat', '95 damage / 4,5 dtk\nJarak 130'),
  ('twin', 'Twin Cannon', 2, 'Dua peluru sekaligus', '2 × 36 damage / 3,6 dtk\nJarak 200, pakai 2 peluru'),
  ('culverin', 'Culverin', 2, 'Menembak duluan', '60 damage / 3,6 dtk\nJarak 340'),
  ('mortar', 'Deck Mortar', 3, 'Meledak di area, untuk pulau', '70 damage / 5 dtk, area 12\nMusuh darat 45 (dasar 20)'),
  ('storm', 'Stormcoil Cannon', 4, 'Petir menyambar kapal kedua', '60 damage / 3,2 dtk\nSambaran 40%')]),
 'h': ('Helm', 'Memberi satu kelebihan untuk kapal. Dilihat paling sering oleh juru mudi, jadi detailnya di sisi belakang.', [
  ('starter', 'Starter Helm', 0, 'Dasar pembanding', 'Tanpa bonus'),
  ('iron', 'Ironbound Wheel', 1, 'Tahan bocor', 'Damage kebocoran −25%'),
  ('twin', 'Twin Wheel', 2, 'Kokoh saat menabrak', 'Damage tabrakan & kandas\n−30%'),
  ('gunner', "Gunner's Wheel", 3, 'Lebih mudah jitu', 'Zona Perfect meriam\n+30% lebar'),
  ('storm', 'Tempest Wheel', 4, 'Pulih seketika', 'HP kapal mulai pulih begitu\nlubang tertutup, 1,5× cepat')]),
 'f': ('Figurehead', 'Memberi satu kelebihan untuk semua pemain di kru. Slot ini kosong di awal, jadi pembelian pertama paling terasa.', [
  ('marlin', 'Marlin', 1, 'Kru lebih gesit', 'Lari +6%\nRenang +20%'),
  ('turtle', 'Sea Turtle', 1, 'Kru lebih tahan', 'HP pemain +10%'),
  ('ram', "Ram's Head", 2, 'Kru lebih kuat', 'Damage melee +8%'),
  ('keeper', 'Lantern Keeper', 3, 'Kru saling menolong', 'Menolong kawan 30% lebih cepat\nHP setelah bangkit 50% → 65%'),
  ('serpent', 'Storm Serpent', 4, 'Jurus lebih sering', 'Cooldown jurus −12%')])}
W = 2600
def fitpic(s, n, x, y, w, h, va='c'):
    a = Image.open(f'{D}/{n}.png').convert('RGBA'); c = a.crop(a.getbbox()); k = min(w / c.width, h / c.height); c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
    s.im.paste(c, (round(x + (w - c.width) / 2), round(y + (h - c.height if va == 'b' else (h - c.height) / 2))), c)
def same(s, ns, xs, y, w, h):   # beberapa gambar dengan skala yang sama, rata bawah
    A = [Image.open(f'{D}/{n}.png').convert('RGBA') for n in ns]; B = [a.crop(a.getbbox()) for a in A]; k = min(w / max(b.width for b in B), h / max(b.height for b in B))
    for b, x in zip(B, xs): b = b.resize((round(b.width * k), round(b.height * k)), Image.LANCZOS); s.im.paste(b, (round(x + (w - b.width) / 2), round(y + h - b.height)), b)
def tag(s, x, y, t):
    n, c = TAG[t]; b = s.d.textbbox((x + 12, y + 5), n, font=SM); s.d.rounded_rectangle([x, y, b[2] + 12, b[3] + 8], 8, fill=c); s.d.text((x + 12, y + 5), n, PAPER, SM)
ROWS = dict(s=(400, 700, 0, 560), c=(400, 270, 220, 330), h=(400, 420, 330, 380), f=(390, 350, 340, 460))   # atas & tinggi gambar, tinggi tampak samping, tinggi gambar di kapal
def page(no, k):
    nm, sub, L = SETS[k]; n = len(L); cw = (W - 80) / n; y0, h1, h2, h3 = ROWS[k]; y1 = y0 + h1 + 30; y2 = y1 + h2 + (30 if h2 else 0); H = y2 + h3 + 60
    s = Sheet(W, H, f'Sketsa {no} · {nm}', sub); xs = [40 + i * cw for i in range(n)]; w = cw - 20
    for x, (i, name, t, role, stat) in zip(xs, L):
        s.d.rounded_rectangle([x, 170, x + w, H - 30], 16, outline=(205, 190, 165), width=3); tag(s, x + 20, 190, t); s.d.text((x + 20, 235), name, INK, H2); s.d.text((x + 20, 282), role, RED, SM)
        s.d.multiline_text((x + 20, 316), stat, MUTE, SM, spacing=6); s.d.line([(x + 20, y2 - 8), (x + w - 20, y2 - 8)], fill=(222, 210, 188), width=2); fitpic(s, f'k{k}_{i}', x + 8, y2 + 6, w - 16, h3)
    same(s, [f'{k}_{q[0]}' for q in L], [x + 12 for x in xs], y0, w - 24, h1)
    if h2: same(s, [f'{k}s_{q[0]}' for q in L], [x + 20 for x in xs], y1, w - 40, h2)
    s.im.save(f'{OUT}/ShipParts_{no}_{nm}.png')
for no, k in enumerate('schf', 1): page(no, k)
s = Sheet(W, 1900, 'Sketsa 0 · 18 komponen kapal untuk rilis', '14 bertema bajak laut dan 4 fantasi (terbuka setelah menang Mode Hard). Semua angka masih usulan.')
y = 180
for k in 'schf':
    nm, _, L = SETS[k]; s.d.text((60, y + 150), nm, INK, H1); q = [t for *_, t, _, _ in L if t]; s.d.text((62, y + 222), f'{len(q)} baru', RED, H2)
    for j, (i, name, t, role, _) in enumerate(L):
        x = 400 + j * 362; s.d.rounded_rectangle([x, y, x + 346, y + 410], 14, outline=TAG[t][1], width=4); fitpic(s, f'{k}s_{i}' if k == 'h' else f'{k}_{i}', x + 14, y + 56, 318, 262); tag(s, x + 12, y + 12, t)
        s.d.text((x + 16, y + 326), name, INK, T); s.d.text((x + 16, y + 362), role, MUTE, F('segoeui', 19))
    y += 428
s.im.save(f'{OUT}/ShipParts_0_Semua.png')
