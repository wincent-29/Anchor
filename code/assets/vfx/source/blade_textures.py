# Tekstur Client/Vfx/BladeArc: python blade_textures.py [folder pratinjau] -> ../BladeArc.png & ../BladeCut.png
# BladeArc: sabit angin yang direbahkan. Beam membaca sumbu Y gambar sebagai panjangnya (atas = ekor, bawah = kepala) dan
# sumbu X sebagai lebarnya (kiri = tepi luar tegas, kanan = dalam, goresan compang-camping).
# BladeCut: goresan runcing tegak (garis sayatan, garis angin).
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d

HERE = os.path.dirname(os.path.abspath(__file__))
rnd = np.random.default_rng(11)


def rows(n, sigma, size, coord):  # nilai acak per goresan, 0..1
    r = gaussian_filter1d(rnd.random(n), sigma)
    r = (r - r.min()) / np.ptp(r)
    return np.interp(coord, np.linspace(0, 1, n), r)


def save(alpha, name, turn):
    out = np.full(alpha.shape + (4,), 255, np.uint8)
    out[..., 3] = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    out = out.transpose(1, 0, 2) if turn else out
    image = Image.fromarray(out)
    image.save(f"{HERE}/../{name}.png")
    if len(sys.argv) > 1:
        flat = Image.new("RGBA", image.size, (110, 140, 120, 255))
        flat.alpha_composite(image)
        (flat.transpose(Image.TRANSPOSE) if turn else flat).save(f"{sys.argv[1]}/{name}.png")


# --- Sabit: u = panjang (0 ekor, 1 kepala), v = lebar (0 luar, 1 dalam) ---
W, H = 512, 128
PAD = 0.06  # pinggir bening: tanpa ini tepi luar bocor jadi garis tipis di sisi dalam
u = np.linspace(0, 1, W)[None, :]
v = np.linspace(0, 1, H)[:, None]
# Paling tebal sedikit di depan tengah, kedua ujungnya runcing.
thick = 0.95 * np.sin(np.pi * u**1.45) ** 0.85 + 0.015
v = (v - PAD) / (1 - PAD)
q = v / thick  # 0 tepi luar .. 1 tepi dalam
qi = np.clip(q, 0, 1)
stroke = rows(46, 0.9, H, qi)
fine = rows(110, 0.8, H, qi)
start = rows(40, 0.5, H, qi) * 0.8 * qi**0.7  # tiap goresan dalam mulai di tempat berbeda
stop = 1 - rows(40, 0.5, H, qi) * 0.42 * qi**0.7
body = np.where(stroke > 0.26 + 0.2 * qi, 0.66 + 0.34 * fine, 0.3)
body = body * (1 - 0.35 * qi)
body *= np.clip((u - start) / 0.16, 0, 1) * np.clip((stop - u) / 0.07, 0, 1)
rim = np.clip((0.2 - q) / 0.05, 0, 1)  # tepi luar padat
arc = np.maximum(body, rim) * np.clip((1 - q) / 0.08, 0, 1) * np.clip(v / 0.02, 0, 1)
save(gaussian_filter(arc, (0.6, 1.4)), "BladeArc", True)

# --- Goresan runcing ---
N = 256
y, x = np.mgrid[0:N, 0:N]
y, x = (y - N / 2 + 0.5) / (N / 2), (x - N / 2 + 0.5) / (N / 2)
half = 0.13 * np.clip(1 - np.abs(y) / 0.97, 0, 1) ** 0.8
cut = np.clip((half - np.abs(x)) / 0.02, 0, 1)
save(gaussian_filter(cut, 0.8), "BladeCut", False)
