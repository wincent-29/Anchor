# Tekstur kapal Skeleton (dipakai d1-d4) -> ../textures_skeleton_ship/.   python skeleton_ship_tex.py
# SkShipWood 1024 = ShipWood kapal awal diwarnai ulang jadi kayu lapuk (baris 0-2 lambung, 3-4 dek, 5-6 lis gelap, 7 di bawah air); Normal & Roughness sama dengan DockWood.
# SkShipTrim 1024 = 8 baris, bisa diulang mendatar: besi, layar A, layar B, tulang, tulang gelap, tali, gelap (rongga), kuningan kusam.
import os
import numpy as np
from PIL import Image
M = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/..'); OUT = M + '/textures_skeleton_ship'; os.makedirs(OUT, exist_ok=True)
N = 1024; R = N // 8; rng = np.random.default_rng(13)
def noise(sx, sy, h=R):
    f = np.fft.fft2(rng.standard_normal((h, N))); y = np.fft.fftfreq(h)[:, None]; x = np.fft.fftfreq(N)[None]
    a = np.real(np.fft.ifft2(f * np.exp(-2 * np.pi ** 2 * ((x * sx) ** 2 + (y * sy) ** 2)))); return np.clip(a / (a.std() * 2.5), -1, 1)
def normal(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    n = np.dstack([-gx, gy, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
def row(hi, lo, mix, height, k, rough):   # mix 0 = warna terang, 1 = warna gelap
    m = np.clip(mix, 0, 1)[..., None]; return (np.array(hi) * (1 - m) + np.array(lo) * m) / 255, normal(height, k), np.clip(rough, 0, 1)
v = np.linspace(0, 1, R)[:, None] * np.ones((1, N))
def sail():   # biru tua pudar, noda besar lembut, jahitan antar-panel
    seam = np.exp(-((v - .035) / .014) ** 2) + np.exp(-((v - .965) / .014) ** 2)
    return row((82, 104, 132), (50, 66, 90), .42 + .38 * noise(60, 26) + .16 * noise(9, 5) + seam * .55, noise(30, 12) * .8 - seam * .5, 1.1, .94 + 0 * v)
def bone(hi, lo): g = noise(46, 3); return row(hi, lo, .36 + .34 * noise(34, 16) + .22 * g, noise(12, 8) * .5 + g * .5, .8, .82 + .05 * noise(20, 14))
iron = row((92, 95, 100), (60, 63, 68), .45 + .35 * noise(26, 16) + .15 * noise(3, 3), noise(3, 3) * .5 + noise(14, 10), .25, .62 + noise(10, 8) * .06)
tw = np.sin(2 * np.pi * (np.arange(N)[None] / 32 + v * 4)); rope = row((150, 130, 96), (98, 80, 56), .45 + .3 * tw + .15 * noise(8, 8), tw * 1.5, .8, .93 + 0 * v)
void = row((26, 27, 32), (15, 16, 20), .5 + .4 * noise(30, 20), noise(30, 20), .2, .96 + 0 * v)
brass = row((150, 118, 66), (98, 76, 44), .42 + .38 * noise(26, 16) + .12 * noise(5, 5), noise(9, 9), .3, .55 + .06 * noise(12, 9))
rows = [iron, sail(), sail(), bone((222, 208, 174), (178, 160, 122)), bone((164, 146, 108), (122, 104, 74)), rope, void, brass]
for i, n in enumerate(('Color', 'Normal', 'Roughness')):
    a = np.concatenate([r[i] if r[i].ndim == 3 else np.dstack([r[i]] * 3) for r in rows]); Image.fromarray((np.clip(a, 0, 1) * 255).round().astype('uint8')).save(f'{OUT}/SkShipTrim_{n}.png')
a = np.asarray(Image.open(M + '/textures_dock/DockWood_Color.png').convert('RGB'), float); H = a.shape[0] // 8; out = []
TONE = [(112, 97, 86), (105, 91, 81), (118, 103, 91), (140, 124, 108), (133, 117, 102), (72, 61, 57), (64, 55, 52), (80, 74, 68)]
for i, c in enumerate(TONE):
    r = a[H * (i if i < 7 else 5):][:H]; lum = r.mean(2, keepdims=True); core = lum[8:-8].mean(); e = np.minimum(np.arange(H), np.arange(H)[::-1])[:, None, None]
    out.append(np.array(c) * (1 + (lum / core - 1) * .8) * np.where(e < 4, .5, np.where(e < 7, .78, 1)))
Image.fromarray(np.clip(np.concatenate(out), 0, 255).round().astype('uint8')).save(f'{OUT}/SkShipWood_Color.png')
for n in ('Normal', 'Roughness'): Image.open(f'{M}/textures_dock/DockWood_{n}.png').save(f'{OUT}/SkShipWood_{n}.png')
