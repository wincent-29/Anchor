# Tekstur kapal Drowned (dipakai d1-d4) -> ../textures_drowned_ship/.   python drowned_ship_tex.py
# DrShipWood 1024 = kayu kapal diwarnai ulang jadi kayu terendam hijau keabu-abuan (urutan baris sama dengan SkShipWood).
# DrShipTrim 1024 = 8 baris: besi, layar, peralihan layar -> lumut (batasnya di gambar supaya tidak kotak-kotak), teritip / tanduk / gigi, karat, tali, gelap (rongga), layar berlumut.
# DrShipSea 1024 = 8 baris: rumput laut, rumput laut muda, lumut, karang, karang muda, cangkang, kulit ikan laut dalam, kulit ikan terang.
import os
import numpy as np
from PIL import Image
M = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/..'); OUT = M + '/textures_drowned_ship'; os.makedirs(OUT, exist_ok=True)
N = 1024; R = N // 8; rng = np.random.default_rng(29)
def noise(sx, sy, h=R):
    f = np.fft.fft2(rng.standard_normal((h, N))); y = np.fft.fftfreq(h)[:, None]; x = np.fft.fftfreq(N)[None]
    a = np.real(np.fft.ifft2(f * np.exp(-2 * np.pi ** 2 * ((x * sx) ** 2 + (y * sy) ** 2)))); return np.clip(a / (a.std() * 2.5), -1, 1)
def normal(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    n = np.dstack([-gx, gy, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
def row(hi, lo, mix, height, k, rough):
    m = np.clip(mix, 0, 1)[..., None]; return (np.array(hi) * (1 - m) + np.array(lo) * m) / 255, normal(height, k), np.clip(rough, 0, 1)
v = np.linspace(0, 1, R)[:, None] * np.ones((1, N))
def sail(hi, lo):
    seam = np.exp(-((v - .035) / .014) ** 2) + np.exp(-((v - .965) / .014) ** 2)
    return row(hi, lo, .40 + .36 * noise(60, 26) + .16 * noise(9, 5) + seam * .5, noise(30, 12) * .8 - seam * .5, 1.1, .94 + 0 * v)
def soft(hi, lo, sx, sy, k=.6, rough=.86, fine=.14): g = noise(sx, sy); return row(hi, lo, .42 + .36 * noise(sx * 1.6, sy * 1.6) + fine * noise(5, 5), g * .7 + noise(9, 7) * .3, k, rough + .04 * noise(20, 14))
def leaf(hi, lo): mid = np.exp(-((v - .5) / .05) ** 2); return row(hi, lo, .42 + .30 * noise(50, 8) + .12 * noise(8, 3) + mid * .3, noise(30, 5) * .5 + mid * .8, .7, .80 + 0 * v)   # urat di tengah helai
iron = row((92, 98, 98), (58, 66, 66), .45 + .35 * noise(26, 16) + .15 * noise(3, 3), noise(3, 3) * .5 + noise(14, 10), .25, .66 + noise(10, 8) * .06)
tw = np.sin(2 * np.pi * (np.arange(N)[None] / 32 + v * 4)); rope = row((142, 132, 98), (88, 82, 58), .45 + .3 * tw + .15 * noise(8, 8), tw * 1.5, .8, .93 + 0 * v)
void = row((22, 28, 30), (13, 17, 19), .5 + .4 * noise(30, 20), noise(30, 20), .2, .96 + 0 * v)
dry, wet = sail((148, 163, 138), (112, 130, 108)), sail((88, 116, 82), (58, 84, 58))
edge = np.clip((v - .50 - .30 * noise(26, 400) - .10 * noise(7, 60) - .05 * noise(5, 5)) / .05, 0, 1)[..., None]; mix = (dry[0] * (1 - edge) + wet[0] * edge, dry[1], dry[2])
TRIM = [iron, dry, mix, soft((204, 197, 174), (160, 152, 130), 20, 12), soft((142, 90, 58), (100, 60, 40), 22, 14), rope, void, wet]
def shell():   # garis tumbuh melintang + bintik pucat
    x = np.arange(N)[None] * np.ones((R, 1)); g = np.sin(2 * np.pi * (x / 64 + .22 * noise(40, 20))); sp = np.clip(noise(7, 7) * 1.6 - .75, 0, 1); c, n, r = row((150, 76, 60), (92, 44, 40), .45 + .34 * noise(40, 24) - .22 * g, g * .9 + noise(9, 7) * .3, .9, .60 + .05 * noise(20, 14)); return c * (1 - sp[..., None] * .55) + np.array((206, 150, 118)) / 255 * sp[..., None] * .55, n, r
SEA = [leaf((82, 112, 48), (52, 78, 32)), leaf((122, 142, 66), (86, 106, 46)), soft((86, 112, 56), (56, 80, 38), 14, 10, 1., .92, .2), soft((182, 84, 72), (138, 58, 52), 24, 14), soft((214, 132, 100), (174, 98, 74), 24, 14),
       shell(), soft((58, 86, 100), (38, 60, 74), 30, 16, .6, .6), soft((98, 130, 144), (68, 98, 112), 30, 14, .6, .62)]
for name, rows in (('Trim', TRIM), ('Sea', SEA)):
    for i, n in enumerate(('Color', 'Normal', 'Roughness')):
        a = np.concatenate([r[i] if r[i].ndim == 3 else np.dstack([r[i]] * 3) for r in rows]); Image.fromarray((np.clip(a, 0, 1) * 255).round().astype('uint8')).save(f'{OUT}/DrShip{name}_{n}.png')
a = np.asarray(Image.open(M + '/textures_dock/DockWood_Color.png').convert('RGB'), float); H = a.shape[0] // 8; out = []
TONE = [(92, 104, 97), (84, 97, 91), (100, 111, 102), (134, 134, 112), (126, 127, 107), (58, 67, 63), (51, 60, 57), (66, 78, 68)]
for i, c in enumerate(TONE):
    r = a[H * (i if i < 7 else 5):][:H]; lum = r.mean(2, keepdims=True); core = lum[8:-8].mean(); e = np.minimum(np.arange(H), np.arange(H)[::-1])[:, None, None]
    m = np.clip(noise(70, 14, H) - .25, 0, 1)[..., None] * .45   # noda lumut tipis
    out.append((np.array(c) * (1 - m) + np.array((80, 102, 62)) * m) * (1 + (lum / core - 1) * .8) * np.where(e < 4, .5, np.where(e < 7, .78, 1)))
Image.fromarray(np.clip(np.concatenate(out), 0, 255).round().astype('uint8')).save(f'{OUT}/DrShipWood_Color.png')
for n in ('Normal', 'Roughness'): Image.open(f'{M}/textures_dock/DockWood_{n}.png').save(f'{OUT}/DrShipWood_{n}.png')
