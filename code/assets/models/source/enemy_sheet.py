# Lembar sketsa musuh berlabel + pemanggil Blender (dipakai pirate_sketch.py; pakai ini untuk musuh berikutnya).
#   render(berkas sketsa, nama semua tampak, sheets(D, dst), folder hasil) -> lineup / tier / options menyusun lembarnya
import json, os, subprocess, sys, tempfile
BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
def kit(D, dst): sys.argv = ['', D, dst]; import sketch_sheet; return sketch_sheet
def crop(D, n):
    from PIL import Image
    a = Image.open(f'{D}/{n}.png').convert('RGBA'); return a.crop(a.getchannel('A').point(lambda v: 255 * (v > 8)).getbbox())
def fit(s, a, x, y, w, h, k=None, mid=False):
    from PIL import Image
    k = k or min(w / a.width, h / a.height); a = a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS); s.im.paste(a, (round(x + (w - a.width) / 2), round(y + (h - a.height) / (2 if mid else 1))), a)
def lineup(D, dst, name, tiers, sub):   # tiers = {'d1': (nama, tinggi)}
    q = kit(D, dst); s = q.Sheet(2600, 2420, f'{name} 0 · Barisan', sub)
    for n, y, t in (('line', 190, 'Depan'), ('back', 1310, 'Belakang')):
        o = s.pic(n, 50, y, 2500); s.cap(60, y + 10, t); g = s.pt('g0', o)[1]; s.d.line([(60, g), (2540, g)], fill=q.MUTE, width=2)
        for k, a, b in [('man', 'Pemain (skala)', '5 stud')] + [(t, f'{t} {a}', b) for t, (a, b) in tiers.items()]: x = s.pt(k + 'B', o)[0]; s.d.text((x, g + 22), a, q.INK, q.T, anchor='ma'); s.d.text((x, g + 56), b, q.RED, q.T, anchor='ma')
    s.im.save(f'{dst}/{name}_0_Barisan.png')
def tier(D, path, t, title, sub, points, weapon, ranged, ranged_title):
    q = kit(D, os.path.dirname(path)); s = q.Sheet(2600, 2760, title, sub); C = lambda n: crop(D, f'{t}_{n}')
    O = [C(n) for n in ('front', 'left', 'back', 'right')]; k = min(700 / max(a.height for a in O), 600 / max(a.width for a in O))   # empat sisi berskala sama
    for i, c in enumerate(('Depan', 'Sisi kanan', 'Belakang', 'Sisi kiri')): s.cap(70 + 630 * i, 170, c); fit(s, O[i], 45 + 630 * i, 230, 600, 700, k)
    for x, c, n, w in ((70, 'Serong depan', 'q', 900), (1000, 'Serong belakang', 'qb', 880), (1930, 'Kepala dari dekat', 'face', 660)): s.cap(x, 990, c); fit(s, C(n), x - 20, 1050, w, 900 if n != 'face' else 660)
    for i, a in enumerate(points): s.d.text((1930, 1745 + i * 38), '•  ' + a, q.INK, q.SM)
    s.cap(70, 2030, 'Senjata', weapon); fit(s, C('w'), 60, 2140, 860 if ranged else 2300, 540, mid=True)
    if ranged: s.cap(1000, 2030, ranged_title, ranged); fit(s, C('h'), 980, 2140, 640, 540, mid=True); fit(s, C('r'), 1700, 2030, 860, 670)
    s.im.save(path)
def options(D, path, title, sub, L):   # L = (kunci, judul, penjelasan)
    q = kit(D, os.path.dirname(path)); W = 1250; s = q.Sheet(100 + W * len(L), 2240, title, sub)
    for i, (k, a, b) in enumerate(L): x = 50 + W * i; s.cap(x + 20, 175, a, b); fit(s, crop(D, 'a_' + k), x + 60, 330, W - 120, 980); fit(s, crop(D, 'aw_' + k), x + 40, 1390, 560, 760, mid=True); fit(s, crop(D, 'at_' + k), x + 640, 1390, 560, 760, mid=True)
    s.im.save(path)
def render(script, names, sheets, dst):   # dua Blender sekaligus (batas user), hasilnya digabung
    out = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else tempfile.mkdtemp(); os.makedirs(out, exist_ok=True); P = []; N = sys.argv[2:] or names
    for i in range(2):
        if N[i::2]: d = f'{out}/_{i}'; os.makedirs(d, exist_ok=True); P.append((d, subprocess.Popen([BLENDER, '--background', '--python-exit-code', '1', '--python', script, '--', d] + N[i::2], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf8', errors='replace')))
    XY = json.load(open(f'{out}/xy.json')) if os.path.exists(f'{out}/xy.json') else {}
    for d, p in P:
        log = p.communicate()[0]; print('\n'.join(sorted({q for q in log.splitlines() if 'LEPAS' in q}))); assert p.returncode == 0, log[-2500:]
        XY.update(json.load(open(f'{d}/xy.json'))); [os.replace(f'{d}/{q}', f'{out}/{q}') for q in os.listdir(d) if q.endswith('.png')]
    json.dump(XY, open(f'{out}/xy.json', 'w'))
    if all(os.path.exists(f'{out}/{n}.png') for n in names): sheets(out, os.path.normpath(dst))
