# Tekstur Client/Vfx/SlashArc: python slash_arc_texture.py -> ../SlashArc.png. Sabit: tepi luar tegas, goresan memudar ke dalam, kedua ujung runcing.
# Direbahkan seperti ShockWall: Beam membaca sumbu X gambar sebagai lebarnya (kiri = tepi luar), Y = sepanjang busur.
import os
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 512, 128


def noise(waves, seed):
    r = np.random.default_rng(seed)
    x = np.arange(W) / W * 2 * np.pi
    y = sum(np.sin(x * k + r.uniform(0, 6.28)) / (1 + 0.15 * k) for k in waves)
    return (y - y.min()) / (y.max() - y.min())


t = (np.arange(W) + 0.5) / W  # 0 = ekor, 1 = kepala
y = ((np.arange(H) + 0.5) / H)[:, None]  # 0 = tepi luar
taper = np.sin(np.pi * t**1.35) ** 0.8  # paling tebal dekat kepala
depth = 0.1 + taper * (0.55 + 0.3 * noise((3, 7, 11, 19), 2))
rim = 0.05 + 0.1 * (1 - taper)
inside = np.clip((y - rim) / 0.03, 0, 1)
tail = np.clip(1 - (y - rim) / depth, 0, 1) ** 1.6
rng = np.random.default_rng(4)
streak = np.asarray(Image.fromarray((rng.random((H, 12)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)) / 255
alpha = inside * tail * (0.6 + 0.4 * streak) * np.clip(taper * 2.2, 0, 1)
out = np.full((W, H, 4), 255, np.uint8)
out[..., 3] = (np.clip(alpha, 0, 1).T * 255).astype(np.uint8)
Image.fromarray(out).filter(ImageFilter.GaussianBlur(0.6)).save(f"{HERE}/../SlashArc.png")
