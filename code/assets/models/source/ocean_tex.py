# Tekstur laut seamless: python ocean_tex.py <folder keluaran>
# Water_* = warna netral (di-tint lewat WaveConfig.Ocean.SurfaceColor) + riak tajam.
import sys
import numpy as np
from PIL import Image

out = sys.argv[1]
N = 1024
R = np.random.default_rng(21)
yy, xx = np.mgrid[0:N, 0:N] / N


def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def waves(lo, hi, count, wind=0.6, spread=1.1):
    """Jumlah gelombang periodik (bilangan gelombang bulat = seamless)."""
    h = np.zeros((N, N))
    for _ in range(count):
        k = np.exp(R.uniform(np.log(lo), np.log(hi)))
        a = wind + R.normal(0, spread)
        kx, ky = round(k * np.cos(a)), round(k * np.sin(a))
        m = np.hypot(kx, ky)
        if m:
            h += np.sin(2 * np.pi * (kx * xx + ky * yy) + R.uniform(0, 6.283)) / m
    return h


def unit(h):
    return (h - h.mean()) / h.std()


def save(name, a):
    Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(f"{out}/{name}.png")


big = unit(waves(4, 10, 40))
mid = unit(waves(10, 26, 70))
fine = unit(waves(26, 60, 90, spread=1.6))
# Puncak runcing & palung landai: ciri permukaan air (bukan gundukan jeli).
ridge = lambda h, w: -np.sqrt(h * h + w)
h = 0.9 * big + 0.55 * unit(ridge(mid, 0.25)) + 0.10 * fine

gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 3.6
gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 3.6
# Batasi kemiringan: riak terlalu curam jadi bintik gelap di Roblox.
slope = np.hypot(gx, gy)
limit = 0.42 * np.tanh(slope / 0.42) / np.maximum(slope, 1e-6)
gx, gy = gx * limit, gy * limit
n = np.dstack([-gx, gy, np.ones_like(h)])
n /= np.linalg.norm(n, axis=2, keepdims=True)
save("Water_Normal", n * 0.5 + 0.5)

u = unit(h)
t = sm(-1.8, 2.0, u)[..., None]
col = np.array([0.70, 0.83, 0.91]) * (1 - t) + np.array([0.98, 1.0, 1.0]) * t
save("Water_Color", col)
save("Water_Roughness", np.clip(0.17 + 0.05 * (1 - t[..., 0]), 0, 1))
