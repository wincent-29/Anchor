# Serpihan kena pukul: HitBone, HitKelp, HitCloth (lembar 2x2, tiap partikel memilih satu gambar acak), HitDrop, HitStar.
# Abu-abu terang berbayang supaya bisa diwarnai lewat ParticleEmitter.Color. Jalankan: python hit_debris.py [folder pratinjau]
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); S = 4; C = 128 * S; g = np.random.default_rng(11)
def cell(shape, shade, line=None):  # shape & shade: daftar poligon 0..1 (y ke bawah)
    im = Image.new('RGBA', (C, C), (255, 255, 255, 0)); m = Image.new('L', (C, C), 0); d = ImageDraw.Draw(m)
    for p in shape: d.polygon([(x * C, y * C) for x, y in p], fill=255)
    t = Image.new('L', (C, C), 250); e = ImageDraw.Draw(t)
    for p, v in shade: e.polygon([(x * C, y * C) for x, y in p], fill=v)
    for p, v, w in line or []: e.line([(x * C, y * C) for x, y in p], fill=v, width=int(w * C), joint='curve')
    t = t.filter(ImageFilter.GaussianBlur(S * 1.2)); im = Image.merge('RGBA', (t, t, t, m.filter(ImageFilter.GaussianBlur(S * .5))))
    return im.resize((128, 128), Image.LANCZOS)
def sheet(name, cells):
    im = Image.new('RGBA', (256, 256), (255, 255, 255, 0))
    for i, c in enumerate(cells): im.paste(c, (i % 2 * 128, i // 2 * 128))
    im.save(f'{OUT}/{name}.png'); return im
def circle(x, y, r, n=20): return [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, False)]
bones = [
    cell([[(.22, .30), (.62, .16), (.84, .44), (.60, .80), (.30, .70)]], [([(.30, .70), (.60, .80), (.84, .44), (.62, .52), (.40, .58)], 178)]),
    cell([[(.12, .56), (.40, .34), (.90, .22), (.66, .52), (.30, .76)]], [([(.12, .56), (.30, .76), (.66, .52), (.90, .22), (.55, .46)], 184)]),
    # tulang patah: satu ujung bonggol, satu ujung bergerigi
    cell([circle(.24, .36, .13), circle(.36, .24, .13), [(.24, .44), (.44, .24), (.80, .62), (.70, .66), (.74, .78), (.62, .74), (.60, .82)]], [([(.24, .46), (.33, .40), (.68, .74), (.60, .82)], 182)]),
    cell([[(.34, .18), (.58, .30), (.66, .62), (.46, .84), (.36, .56)]], [([(.46, .84), (.66, .62), (.58, .30), (.52, .56)], 176)])]
def leaf(points, widths):
    P = np.array(points, float); u = np.linspace(0, 1, 40); k = np.linspace(0, 1, len(P)); x, y = np.interp(u, k, P[:, 0]), np.interp(u, k, P[:, 1])
    K = np.ones(9) / 9; x = np.convolve(np.pad(x, 4, 'edge'), K, 'valid'); y = np.convolve(np.pad(y, 4, 'edge'), K, 'valid'); w = np.interp(u, np.linspace(0, 1, len(widths)), widths)
    dx, dy = np.gradient(x), np.gradient(y); n = np.hypot(dx, dy); nx, ny = -dy / n, dx / n
    a = list(zip(x + nx * w, y + ny * w)); b = list(zip(x - nx * w, y - ny * w)); mid = list(zip(x, y))
    return cell([a + b[::-1]], [(mid + b[::-1], 176)], [(mid, 140, .014)])
kelp = [leaf([(.1, .7), (.35, .42), (.6, .56), (.9, .28)], [.02, .10, .13, .09, .01]), leaf([(.2, .15), (.42, .4), (.4, .66), (.62, .9)], [.02, .09, .12, .10, .01]),
        leaf([(.15, .4), (.5, .34), (.88, .62)], [.03, .14, .15, .02]), leaf([(.14, .82), (.4, .62), (.5, .36), (.84, .16)], [.01, .06, .10, .08, .02])]
def rag(cx, cy, r, turn):
    p = []
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 26, False)):
        sq = r / max(abs(math.cos(a)), abs(math.sin(a))) ** .8; q = sq * (1 + (.10 if i % 2 else -.10) * g.uniform(.3, 1.3)); p.append((cx + q * math.cos(a + turn), cy + q * .72 * math.sin(a + turn)))
    f = [(cx - r * 1.3, cy + .02), (cx + r * 1.3, cy - .10), (cx + r * 1.3, cy + r * 1.3), (cx - r * 1.3, cy + r * 1.3)]
    return cell([p], [(f, 186)], [([(cx - r, cy + .04), (cx, cy - .02), (cx + r, cy - .08)], 160, .02)])
cloth = [rag(.5, .5, .27, .2), rag(.5, .5, .24, .9), rag(.48, .52, .29, 1.7), rag(.5, .5, .22, 2.6)]
y, x = np.mgrid[-1:1:128j, -1:1:128j]
def soft(a, name):
    im = Image.fromarray(np.dstack([np.full((128, 128, 3), 255.), np.clip(a, 0, 1) * 255]).astype('uint8'), 'RGBA'); im.save(f'{OUT}/{name}.png'); return im
w = np.clip(.34 * np.sqrt(np.clip(1 - ((y - .28) / .55) ** 2, 0, 1)), 0, 1); w = np.where(y < .1, .34 * np.clip((y + .85) / .95, 0, 1) ** 1.3, w)  # tetes: runcing di atas
drop = soft(np.clip((w - np.abs(x)) / .05, 0, 1) * (.72 + .28 * (x < -.03)), 'HitDrop')
r = np.hypot(x, y); ray = lambda a, b, L, t: np.clip(1 - np.abs(a) / (t * np.clip(1 - np.abs(b) / L, 0, 1) ** 1.6 + 1e-4), 0, 1) * (np.abs(b) < L)
q1, q2 = (x + y) / 2 ** .5, (x - y) / 2 ** .5
star = soft(np.maximum.reduce([ray(x, y, .97, .15), ray(y, x, .80, .13), .85 * ray(q1, q2, .42, .09), .85 * ray(q2, q1, .42, .09), np.clip(1.25 - r / .17, 0, 1)]) ** .75, 'HitStar')
sheets = [sheet('HitBone', bones), sheet('HitKelp', kelp), sheet('HitCloth', cloth), drop, star]
if len(sys.argv) > 1:
    bg = Image.new('RGBA', (1310, 270), (86, 110, 122, 255)); X = 5
    for im, c in zip(sheets, ((245, 236, 214), (96, 138, 84), (196, 178, 150), (190, 226, 238), (255, 236, 200))):
        t = Image.fromarray((np.asarray(im) * np.array([*c, 255]) / 255).astype('uint8'), 'RGBA').resize((256, 256)); bg.alpha_composite(t, (X, 7)); X += 261
    bg.save(f'{sys.argv[1]}/debris.png')
