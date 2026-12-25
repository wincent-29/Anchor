# Atlas bersama semua Skeleton: 16 petak 256 px (4 x 4) -> ../textures_skeleton/Skeleton_{Color,Normal,ORM}.png.  python skeleton_tex.py
import os, numpy as np
from PIL import Image
OUT = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/../textures_skeleton'); C = 256
# nama: (warna terang, warna gelap, kasar, logam, corak)  -- urutan = petak, kiri-atas ke kanan-bawah
CELLS = dict(bone=((222, 208, 172), (176, 156, 116), .80, 0, 'bone'), boned=((158, 138, 100), (112, 94, 66), .86, 0, 'bone'), boneo=((196, 190, 172), (142, 136, 120), .82, 0, 'bone'), socket=((30, 32, 38), (18, 19, 24), .95, 0, 'flat'),
    rust=((138, 84, 52), (92, 56, 40), .82, .2, 'blotch'), steel=((164, 166, 168), (122, 125, 129), .48, .55, 'metal'), iron=((96, 98, 102), (65, 67, 71), .56, .5, 'metal'), black=((66, 69, 76), (42, 44, 50), .52, .45, 'metal'),
    trim=((196, 152, 74), (138, 100, 44), .46, .55, 'metal'), cloth=((106, 122, 140), (74, 86, 102), .92, 0, 'weave'), navy=((58, 68, 88), (38, 45, 60), .90, 0, 'weave'), cape=((54, 64, 72), (35, 42, 49), .93, 0, 'weave'),
    leather=((122, 82, 52), (80, 52, 33), .76, 0, 'blotch'), wood=((126, 84, 50), (84, 54, 32), .80, 0, 'grain'), trouser=((106, 98, 84), (72, 66, 56), .93, 0, 'weave'), bronze=((92, 138, 118), (58, 94, 82), .58, .45, 'metal'))
NAMES = list(CELLS)
def build(OUT=OUT, CELLS=CELLS, G=4, name='Skeleton', size=None):
    rng = np.random.default_rng(3); y, x = np.mgrid[0:C, 0:C] / C
    def noise(fy, fx):   # derau halus yang menyambung di tepi
        F = np.fft.rfft2(rng.standard_normal((C, C))); ky, kx = np.meshgrid(np.fft.fftfreq(C) * C, np.fft.rfftfreq(C) * C, indexing='ij'); n = np.fft.irfft2(F * np.exp(-(ky / fy) ** 2 - (kx / fx) ** 2), (C, C)); return n / np.abs(n).max()
    col, nrm, orm = (np.zeros((G * C, G * C, 3)) for _ in range(3))
    for i, (n, (a, b, ro, me, kind)) in enumerate(CELLS.items()):
        lo, mid, fine = noise(3, 3), noise(10, 10), noise(60, 60)
        k = .42 + .45 * lo + .22 * mid; h = .35 * mid + .1 * fine
        if kind == 'bone': g = noise(3, 22); k += .25 * g; h += .35 * g
        if kind == 'grain': g = noise(2, 26); k += .5 * g; h += .7 * g
        if kind == 'weave': w = np.sin(2 * np.pi * x * 40) * np.sin(2 * np.pi * y * 40); k += .16 * noise(5, 14); h += .03 * w + .5 * noise(5, 14)   # anyaman nyaris rata: yang tegas menjadi garis moire di Studio
        if kind == 'metal': g = noise(4, 60); k += .12 * g; h = .22 * mid + .1 * g
        if kind == 'blotch': k += .35 * mid; h += .3 * mid
        if kind == 'flat': h *= .2
        k = np.clip(k, 0, 1)[..., None]; c = (np.array(a) * (1 - k) + np.array(b) * k) / 255
        gy, gx = [np.roll(h, -1, q) - np.roll(h, 1, q) for q in (0, 1)]; v = np.dstack([-gx * 1.6, gy * 1.6, np.ones_like(h)]); v /= np.linalg.norm(v, axis=2, keepdims=True)
        s = (slice(i // G * C, (i // G + 1) * C), slice(i % G * C, (i % G + 1) * C)); col[s] = c; nrm[s] = v * .5 + .5; orm[s] = np.dstack([np.ones((C, C)), np.clip(ro + .07 * lo, 0, 1), np.full((C, C), me)])
    os.makedirs(OUT, exist_ok=True)
    for n, a in (('Color', col), ('Normal', nrm), ('ORM', orm)): im = Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')); (im.resize((size, size), Image.LANCZOS) if size else im).save(f'{OUT}/{name}_{n}.png')
if __name__ == '__main__': build()
