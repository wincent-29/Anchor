# Tekstur Client/Vfx/Shockwave: python shockwave_textures.py -> ../ShockWall.png (dinding bergerigi, direbahkan: Beam membaca sumbu X gambar sebagai lebarnya) & ../ShockRing.png (cincin tanah)
import os
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
rnd = np.random.default_rng(7)


def loop_noise(n, waves, seed):  # derau 1D yang bersambung
    r = np.random.default_rng(seed)
    x = np.arange(n) / n * 2 * np.pi
    y = sum(np.sin(x * k + r.uniform(0, 6.28)) / (1 + 0.15 * k) for k in waves)
    return (y - y.min()) / (y.max() - y.min())


def save(alpha, name):
    out = np.full(alpha.shape + (4,), 255, np.uint8)
    out[..., 3] = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(out).filter(ImageFilter.GaussianBlur(0.7)).save(f"{HERE}/../{name}.png")


# Dinding: duri tidak rata, padat di bawah, runcing & memudar di atas.
W, H = 512, 128
height = np.full(W, 0.2) + 0.12 * loop_noise(W, (2, 3, 5), 1)
for _ in range(26):
    c, w, h = rnd.uniform(0, W), rnd.uniform(9, 26), rnd.uniform(0.3, 0.97)
    d = np.abs((np.arange(W) - c + W / 2) % W - W / 2)
    height = np.maximum(height, h * np.clip(1 - d / w, 0, 1) ** 1.3)
y = (1 - (np.arange(H) + 0.5) / H)[:, None]
body = np.clip((height[None] - y) * 14, 0, 1)
streak = 0.65 + 0.35 * loop_noise(W, range(30, 70, 3), 3)[None]
wall = body * (0.95 - 0.6 * y) * streak + 0.5 * np.exp(-((y / 0.07) ** 2))
save(wall.T, "ShockWall")

# Cincin: tepi luar tegas & bergerigi, goresan memudar ke dalam, tengah kosong.
N = 512
v, u = np.mgrid[0:N, 0:N]
dx, dy = (u - N / 2 + 0.5) / (N / 2), (v - N / 2 + 0.5) / (N / 2)
r = np.hypot(dx, dy)
a = ((np.arctan2(dy, dx) / (2 * np.pi)) % 1 * 2048).astype(int) % 2048
edge = 0.9 + 0.07 * loop_noise(2048, (3, 7, 13, 29, 41), 5)[a]
depth = 0.1 + 0.34 * loop_noise(2048, (2, 5, 11, 37, 53, 71), 6)[a] ** 2
inside = np.clip((edge - r) / 0.012, 0, 1)
tail = np.clip(1 - (edge - r) / depth, 0, 1) ** 1.7
save(inside * tail * (0.7 + 0.3 * loop_noise(2048, range(60, 120, 7), 8)[a]), "ShockRing")
