# Resep tekstur kapal musuh: kain, bahan lembut, helai, dan pewarnaan ulang kayu. Dipakai drowned_ship_tex.py & pirate_ship_tex.py
import os
import numpy as np
from PIL import Image
M = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/..')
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
def blend(dry, wet):   # peralihan kain bersih -> kotor, batasnya di gambar supaya tidak kotak-kotak
    edge = np.clip((v - .50 - .30 * noise(26, 400) - .10 * noise(7, 60) - .05 * noise(5, 5)) / .05, 0, 1)[..., None]; return dry[0] * (1 - edge) + wet[0] * edge, dry[1], dry[2]
def save(rows, out):
    for i, n in enumerate(('Color', 'Normal', 'Roughness')):
        a = np.concatenate([r[i] if r[i].ndim == 3 else np.dstack([r[i]] * 3) for r in rows]); Image.fromarray((np.clip(a, 0, 1) * 255).round().astype('uint8')).save(f'{out}_{n}.png')
def wood(tone, stain, out):   # kayu dermaga diwarnai ulang per baris + noda tipis
    a = np.asarray(Image.open(M + '/textures_dock/DockWood_Color.png').convert('RGB'), float); H = a.shape[0] // 8; rows = []
    for i, c in enumerate(tone):
        r = a[H * (i if i < 7 else 5):][:H]; lum = r.mean(2, keepdims=True); core = lum[8:-8].mean(); e = np.minimum(np.arange(H), np.arange(H)[::-1])[:, None, None]
        m = np.clip(noise(70, 14, H) - .25, 0, 1)[..., None] * .45
        rows.append((np.array(c) * (1 - m) + np.array(stain) * m) * (1 + (lum / core - 1) * .8) * np.where(e < 4, .5, np.where(e < 7, .78, 1)))
    Image.fromarray(np.clip(np.concatenate(rows), 0, 255).round().astype('uint8')).save(f'{out}_Color.png')
    for n in ('Normal', 'Roughness'): Image.open(f'{M}/textures_dock/DockWood_{n}.png').save(f'{out}_{n}.png')
