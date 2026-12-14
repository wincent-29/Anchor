# Tekstur kapal awal: ShipTrim 512 (4 baris: besi polos, kain putih A, kain putih B, kaca lentera hangat). Bisa diulang mendatar.
# + ShipWood_Color 1024: DockWood diwarnai ulang (baris 0-2 lambung, 3-4 dek terang, 5-6 lis gelap, 7 di bawah air). Normal & Roughness-nya sama dengan DockWood.
#   python ship_tex.py <folder hasil> <folder textures_dock>
import sys
import numpy as np
from PIL import Image
OUT, DOCK = sys.argv[1:3]; N = 512; R = N // 4; rng = np.random.default_rng(7)
def noise(sx, sy, h=R):   # bising halus yang menyambung di tepi (FFT), rata-rata 0, puncak +-1
    f = np.fft.fft2(rng.standard_normal((h, N))); y = np.fft.fftfreq(h)[:, None]; x = np.fft.fftfreq(N)[None]
    a = np.real(np.fft.ifft2(f * np.exp(-2 * np.pi ** 2 * ((x * sx) ** 2 + (y * sy) ** 2)))); return np.clip(a / (a.std() * 2.5), -1, 1)
def normal(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    n = np.dstack([-gx, gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return n * .5 + .5
def row(c, shade, height, k, rough): return np.clip(np.array(c)[None, None] / 255 * (1 + shade[..., None]), 0, 1), normal(height, k), rough
v = np.linspace(0, 1, R)[:, None] * np.ones((1, N))
def sail():
    weave = (np.sin(np.arange(N) * np.pi / 2)[None] * np.sin(np.arange(R) * np.pi / 2)[:, None])
    seam = np.exp(-((v - .03) / .012) ** 2) + np.exp(-((v - .97) / .012) ** 2)   # jahitan antar-panel
    return row((236, 233, 224), noise(40, 18) * .03 + noise(5, 2) * .012 - seam * .10, noise(30, 10) * .8 + weave * .08 - seam * .5, 1.1, .95 + 0 * v)
iron = row((74, 78, 84), noise(22, 14) * .06 + noise(2, 2) * .035, noise(3, 3) * .5 + noise(14, 10), .22, .62 + noise(10, 8) * .06)
glass = row((255, 196, 112), noise(30, 20) * .05, noise(30, 20), .2, .5 + 0 * v)
rows = [iron, sail(), sail(), glass]
for i, n in enumerate(('Color', 'Normal', 'Roughness')):
    a = np.concatenate([r[i] if r[i].ndim == 3 else np.dstack([r[i]] * 3) for r in rows]); Image.fromarray((np.clip(a, 0, 1) * 255).round().astype('uint8')).save(f'{OUT}/ShipTrim_{n}.png')

src = Image.open(f'{DOCK}/DockWood_Color.png').convert('RGB'); a = np.asarray(src, float); H = a.shape[0] // 8
TONE = [(151, 107, 70), (145, 102, 67), (156, 112, 74), (184, 143, 100), (177, 137, 95), (94, 64, 45), (86, 58, 41), (104, 75, 53)]
out = []
for i, c in enumerate(TONE):
    r = a[H * (i if i < 7 else 5):][:H]; lum = r.mean(2, keepdims=True); core = lum[8:-8].mean()   # baris 7 DockWood berlumut, pakai baris 5
    t = np.array(c) * (1 + (lum / core - 1) * .75); e = np.minimum(np.arange(H), np.arange(H)[::-1])[:, None, None]
    out.append(t * np.where(e < 4, .5, np.where(e < 7, .78, 1)))   # celah papan
Image.fromarray(np.clip(np.concatenate(out), 0, 255).round().astype('uint8')).save(f'{OUT}/ShipWood_Color.png')
for n in ('Normal', 'Roughness'): Image.open(f'{DOCK}/DockWood_{n}.png').save(f'{OUT}/ShipWood_{n}.png')
