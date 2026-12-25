"""Atlas bersama semua Drowned (1024 x 1024): Face Decal 2D gaya Arcane Odyssey + UV pakaian R15 (d1-d4) + 32 petak material PBR lembut.
   python drowned_tex.py  ->  ../textures_drowned/Drowned_{Color,Normal,ORM}.png
"""
import math, os
try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    np = Image = ImageDraw = ImageFilter = None

OUT = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/../textures_drowned')
SIZE = 1024
TILE = 128

# 32 petak material PBR di baris y=384..896 (4 x 8)
MATERIALS = dict(
    skin=((112, 138, 136), (86, 108, 108), .76, 0, 'skin'),
    skind=((78, 100, 100), (58, 76, 78), .78, 0, 'skin'),
    abyss=((44, 58, 74), (28, 38, 52), .74, 0, 'skin'),
    abyssd=((26, 36, 48), (16, 24, 34), .76, 0, 'skin'),
    kelp=((72, 98, 54), (48, 68, 36), .86, 0, 'hair'),
    kelpl=((104, 128, 72), (76, 96, 52), .86, 0, 'hair'),
    barn=((194, 188, 168), (150, 144, 126), .88, 0, 'leather'),
    tooth=((214, 208, 184), (176, 168, 144), .70, 0, 'skin'),

    shirt=((176, 172, 154), (144, 140, 124), .90, 0, 'cloth'),
    coat=((48, 60, 66), (34, 42, 48), .88, 0, 'cloth'),
    cloak=((92, 50, 62), (66, 34, 44), .90, 0, 'cloth'),
    cloth=((116, 102, 82), (88, 76, 60), .92, 0, 'cloth'),
    sail=((184, 174, 148), (148, 138, 114), .92, 0, 'cloth'),
    rope=((164, 142, 102), (128, 108, 76), .92, 0, 'rope'),
    wood=((124, 92, 62), (86, 62, 40), .82, 0, 'grain'),
    woodd=((78, 60, 44), (54, 40, 29), .84, 0, 'grain'),

    iron=((96, 102, 108), (68, 74, 80), .52, .55, 'metal'),
    rust=((130, 80, 52), (92, 54, 36), .76, .28, 'leather'),
    brass=((192, 152, 74), (142, 108, 46), .46, .58, 'metal'),
    patina=((86, 136, 124), (58, 96, 88), .58, .42, 'metal'),
    coral=((174, 78, 68), (132, 54, 48), .80, 0, 'leather'),
    corall=((208, 122, 98), (168, 92, 72), .80, 0, 'leather'),
    shell=((146, 82, 68), (104, 54, 46), .64, .12, 'leather'),
    dark=((28, 34, 40), (18, 22, 28), .90, 0, 'skin'),
)
NAMES = list(MATERIALS)

def px_rect(x0, y0, x1, y1, pad=1.5):
    return ((x0 + pad) / SIZE, 1.0 - (y1 - pad) / SIZE, (x1 - pad) / SIZE, 1.0 - (y0 + pad) / SIZE)

def mat_rect(name):
    i = NAMES.index(name)
    col, row = i % 8, i // 8
    x0, y0 = col * TILE, 384 + row * TILE
    return px_rect(x0, y0, x0 + TILE, y0 + TILE, pad=3.0)

def face_rect(tier):
    i = ('d1', 'd2', 'd3', 'd4').index(tier)
    return px_rect(i * 128, 0, (i + 1) * 128, 128, pad=1.5)

def outfit_rects(tier):
    idx = ('d1', 'd2', 'd3', 'd4').index(tier)
    ox = (idx % 2) * 512
    oy = 128 + (idx // 2) * 128
    return dict(
        front=px_rect(ox + 0, oy, ox + 128, oy + 128, pad=1.5),
        back=px_rect(ox + 128, oy, ox + 256, oy + 128, pad=1.5),
        side=px_rect(ox + 256, oy, ox + 320, oy + 128, pad=1.5),
        arm=px_rect(ox + 320, oy, ox + 384, oy + 128, pad=1.5),
        leg=px_rect(ox + 384, oy, ox + 448, oy + 128, pad=1.5),
        coat=px_rect(ox + 448, oy, ox + 512, oy + 128, pad=1.5),
    )

def _noise(rng, n, fy, fx):
    F = np.fft.rfft2(rng.standard_normal((n, n)))
    ky, kx = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.rfftfreq(n) * n, indexing='ij')
    arr = np.fft.irfft2(F * np.exp(-(ky / fy) ** 2 - (kx / fx) ** 2), (n, n))
    mx = np.abs(arr).max()
    return arr / mx if mx > 1e-9 else arr

def _tile_arrays(rng, a, b, ro, me, kind, n=TILE):
    lo, mid, fine = _noise(rng, n, 3, 3), _noise(rng, n, 10, 10), _noise(rng, n, 36, 36)
    k = .46 + .32 * lo + .16 * mid
    h = .22 * mid + .06 * fine
    if kind == 'skin':
        k = .48 + .22 * lo + .10 * mid; h = .08 * mid
    elif kind == 'hair':
        g = _noise(rng, n, 2, 24); k = .46 + .28 * lo + .36 * g; h = .45 * g + .12 * mid
    elif kind == 'cloth':
        g = _noise(rng, n, 6, 16); k = .46 + .26 * lo + .18 * g; h = .20 * g + .08 * fine
    elif kind == 'leather':
        k = .46 + .34 * lo + .24 * mid; h = .28 * mid + .14 * fine
    elif kind == 'rope':
        y, x = np.mgrid[0:n, 0:n] / n
        tw = np.sin(2 * np.pi * (x * 10 + y * 10)); k = .48 + .25 * tw + .16 * lo; h = .55 * tw + .15 * mid
    elif kind == 'grain':
        g = _noise(rng, n, 2, 22); k = .46 + .45 * g + .18 * lo; h = .60 * g + .14 * mid
    elif kind == 'metal':
        g = _noise(rng, n, 3, 42); k = .48 + .16 * g + .18 * lo; h = .14 * mid + .08 * g
    k = np.clip(k, 0, 1)[..., None]
    col = (np.array(a) * (1 - k) + np.array(b) * k) / 255.0
    gy, gx = np.roll(h, -1, 0) - np.roll(h, 1, 0), np.roll(h, -1, 1) - np.roll(h, 1, 1)
    v = np.dstack([-gx * 1.1, gy * 1.1, np.ones_like(h)])
    v /= np.linalg.norm(v, axis=2, keepdims=True)
    orm = np.dstack([np.ones((n, n)), np.clip(ro + .05 * lo, 0, 1), np.full((n, n), me)])
    return col, v * .5 + .5, orm

def _canvas(w, h, bg, scale=4):
    im = Image.new('RGB', (w * scale, h * scale), bg)
    return im, ImageDraw.Draw(im), scale

def _shade_v(im, top_mul=1.04, bot_mul=0.88):
    arr = np.asarray(im, dtype=np.float32)
    g = np.linspace(top_mul, bot_mul, arr.shape[0], dtype=np.float32)[:, None, None]
    return Image.fromarray(np.clip(arr * g, 0, 255).astype('uint8'))

def _soft_grain(im, rng, amp=4.0):
    arr = np.asarray(im, dtype=np.float32)
    n = _noise(rng, max(arr.shape[0], arr.shape[1]), 14, 14)[:arr.shape[0], :arr.shape[1]]
    return Image.fromarray(np.clip(arr + n[..., None] * amp, 0, 255).astype('uint8'))

def _dark(c, f=0.74): return tuple(int(round(v * f)) for v in c)
def _light(c, f=1.12): return tuple(min(255, int(round(v * f))) for v in c)
def _mix(c1, c2, t): return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1, c2))

def draw_face(tier, rng):
    is_abyss = (tier == 'd3')
    skin = MATERIALS['abyss' if is_abyss else 'skin'][0]
    skin_d = MATERIALS['abyssd' if is_abyss else 'skind'][0]
    glow = (98, 232, 236)
    im, dr, s = _canvas(128, 128, skin, 4)

    # Bayangan cekung pipi & bawah mata bergaya Roblox/AO monster laut ramah anak
    dr.ellipse((22 * s, 44 * s, 56 * s, 72 * s), fill=_dark(skin_d, 0.72))
    dr.ellipse((72 * s, 44 * s, 106 * s, 72 * s), fill=_dark(skin_d, 0.72))
    im = im.filter(ImageFilter.GaussianBlur(radius=3 * s))
    dr = ImageDraw.Draw(im)

    lx, rx, ey = 39 * s, 89 * s, 57 * s
    # Rongga mata gelap tajam + alis geram
    for cx, sx in ((lx, -1), (rx, 1)):
        w, h = 15 * s, 10 * s
        dr.polygon([
            (cx - sx * w, cy := ey - h * .10),
            (cx - sx * w * .45, ey - h * .95),
            (cx + sx * w * .55, ey - h * .95),
            (cx + sx * w, ey - h * .30),
            (cx + sx * w * .65, ey + h * .82),
            (cx - sx * w * .62, ey + h * .82),
        ], fill=(16, 22, 28))
        # Kilau mata toska (juga didukung titik _Glow 3D tipis tepat di atas mata)
        r_g = 6.2 * s if tier != 'd3' else 5.2 * s
        dr.ellipse((cx - r_g, ey - r_g * .82, cx + r_g, ey + r_g * .82), fill=glow)
        dr.ellipse((cx - r_g * .5, ey - r_g * .45, cx + r_g * .5, ey + r_g * .45), fill=(210, 252, 255))
        # Alis tegas turun ke tengah
        brow_pts = [
            (cx - sx * 17 * s, ey - 10 * s),
            (cx - sx * 3 * s, ey - 15 * s),
            (cx + sx * 17 * s, ey - 18 * s),
            (cx + sx * 16 * s, ey - 13 * s),
            (cx - sx * 2 * s, ey - 10 * s),
            (cx - sx * 16 * s, ey - 6 * s),
        ]
        dr.polygon(brow_pts, fill=_dark(skin_d, 0.65))

    # Garis insang kecil di pipi (ciri khas makhluk laut)
    for sx in (-1, 1):
        gx = (16 if sx < 0 else 112) * s
        for gy in (70, 77, 84):
            dr.line([(gx - sx * 7 * s, gy * s), (gx + sx * 5 * s, (gy + 2) * s)], fill=_dark(skin_d, 0.7), width=int(1.8 * s))

    # Titik bioluminesensi di pipi d3 (Abyssal)
    if is_abyss:
        for sx in (-1, 1):
            px = (25 if sx < 0 else 103) * s
            dr.ellipse((px - 3 * s, 66 * s, px + 3 * s, 72 * s), fill=glow)
            dr.ellipse((px + sx * 5 * s - 2 * s, 74 * s, px + sx * 5 * s + 2 * s, 78 * s), fill=glow)

    # Mulut geram ramah anak dengan 2-4 taring bawah 2D bersih
    my = 87 * s
    dr.polygon([
        (40 * s, my + 4 * s), (52 * s, my - 4 * s), (76 * s, my - 4 * s), (88 * s, my + 4 * s),
        (84 * s, my + 11 * s), (44 * s, my + 11 * s)
    ], fill=(20, 26, 30))
    tooth = MATERIALS['tooth'][0]
    for tx, th in ((47, 9), (58, 6), (70, 6), (81, 9)):
        dr.polygon([((tx - 3.5) * s, my + 10 * s), (tx * s, my + (10 - th) * s), ((tx + 3.5) * s, my + 10 * s)], fill=tooth)

    im = im.resize((128, 128), Image.LANCZOS)
    return _soft_grain(im, rng, amp=3.5)

def draw_outfit(tier, rng):
    im, dr, s = _canvas(512, 128, (50, 64, 66), 4)
    is_abyss = (tier == 'd3')
    skin = MATERIALS['abyss' if is_abyss else 'skin'][0]
    skind = MATERIALS['abyssd' if is_abyss else 'skind'][0]
    shirt = MATERIALS['shirt'][0]
    coat = MATERIALS['coat'][0]
    cloak = MATERIALS['cloak'][0]
    cloth = MATERIALS['cloth'][0]
    sail = MATERIALS['sail'][0]
    rope = MATERIALS['rope'][0]
    wood = MATERIALS['wood'][0]
    woodd = MATERIALS['woodd'][0]
    brass = MATERIALS['brass'][0]
    kelp = MATERIALS['kelp'][0]
    glow = (96, 232, 236)

    def rect(x0, y0, x1, y1, fill):
        dr.rectangle((x0 * s, y0 * s, x1 * s, y1 * s), fill=fill)

    if tier == 'd1':
        # d1 Drowned: kaus garis pelaut usang sobek + celana kumal + kulit kebiruan di lengan & kaki bawah
        for ox in (0, 128):
            rect(ox, 0, ox + 128, 108, shirt)
            for y in (16, 38, 60, 82):
                rect(ox, y, ox + 128, y + 10, coat)
            # Tepi robek di bawah kaus memperlihatkan kulit & tali pinggang
            dr.polygon([((ox + i * 16) * s, (96 + (i % 2) * 10) * s) for i in range(9)] + [((ox + 128) * s, 128 * s), (ox * s, 128 * s)], fill=cloth)
            rect(ox, 98, ox + 128, 108, rope)
        rect(256, 0, 320, 98, shirt)
        for y in (16, 38, 60, 82): rect(256, y, 320, y + 10, coat)
        rect(256, 98, 320, 128, cloth)
        # Arm: lengan kaus pendek sobek + lengan kulit kebiruan + lilitan lumut
        rect(320, 0, 384, 34, shirt)
        rect(320, 16, 384, 24, coat)
        rect(320, 34, 384, 128, skin)
        rect(320, 86, 384, 96, kelp)
        # Leg: celana kumal sobek selutut + betis & kaki kulit kebiruan
        rect(384, 0, 448, 76, cloth)
        rect(384, 68, 448, 76, _dark(cloth, 0.78))
        rect(384, 76, 448, 128, skin)
        rect(384, 112, 448, 128, skind)
        rect(448, 0, 512, 128, cloth)

    elif tier == 'd2':
        # d2 Barnacled: tubuh kulit kebiruan kekar + tali ikat + celana robek + balutan kain
        for ox in (0, 128, 256):
            w = 128 if ox < 256 else 64
            rect(ox, 0, ox + w, 102, skin)
            rect(ox, 96, ox + w, 110, rope)
            rect(ox, 108, ox + w, 128, cloth)
        # Garis otot / tulang selangka samar di dada depan
        dr.line([(34 * s, 22 * s), (62 * s, 26 * s)], fill=skind, width=int(2.2 * s))
        dr.line([(94 * s, 22 * s), (66 * s, 26 * s)], fill=skind, width=int(2.2 * s))
        # Arm: kulit kebiruan + lilitan tali pergelangan
        rect(320, 0, 384, 128, skin)
        rect(320, 74, 384, 96, rope)
        rect(320, 106, 384, 128, skind)
        # Leg: celana robek + lilitan layar + kaki biru
        rect(384, 0, 448, 74, cloth)
        rect(384, 74, 448, 94, sail)
        rect(384, 94, 448, 128, skin)
        rect(448, 0, 512, 128, sail)

    elif tier == 'd3':
        # d3 Abyssal: pemburu palung kulit biru gelap bertitik cahaya + insang menyala di dada + balutan kain
        for ox in (0, 128, 256):
            w = 128 if ox < 256 else 64
            rect(ox, 0, ox + w, 102, skin)
            rect(ox, 98, ox + w, 112, rope)
            rect(ox, 110, ox + w, 128, woodd)
        # Celah insang menyala di rusuk dada depan (d3)
        for sx in (-1, 1):
            for i, y in enumerate((38, 52, 66)):
                x0 = (64 + sx * 18) * s
                x1 = (64 + sx * 42) * s
                dr.line([(x0, y * s), (x1, (y - 6) * s)], fill=glow, width=int(3.0 * s))
        # Arm: kulit abyssal + titik cahaya + balutan kain layar di lengan bawah
        rect(320, 0, 384, 128, skin)
        for y in (26, 38): dr.ellipse((346 * s, y * s, 354 * s, (y + 6) * s), fill=glow)
        for y in (68, 78, 88):
            rect(320, y, 384, y + 7, sail if y != 78 else rope)
        rect(320, 106, 384, 128, skind)
        # Leg: celana gelap + balutan kain layar di betis
        rect(384, 0, 448, 66, woodd)
        for y in (72, 82, 92):
            rect(384, y, 448, y + 7, sail if y != 82 else rope)
        rect(384, 102, 448, 128, skin)
        # Coat/cloak panel (448..512): ungu tua pudar bertepi robek
        rect(448, 0, 512, 128, cloak)

    else:
        # d4 Tide Warden: rompi dalam kelam + mantel laksamana biru-abu gelap + ban lengan kuningan + celana laksamana
        rect(0, 0, 128, 128, skind)
        rect(0, 0, 34, 128, coat)
        rect(94, 0, 128, 128, coat)
        dr.line([(34 * s, 0), (34 * s, 128 * s)], fill=brass, width=int(2.2 * s))
        dr.line([(94 * s, 0), (94 * s, 128 * s)], fill=brass, width=int(2.2 * s))
        rect(0, 96, 128, 122, woodd)
        rect(128, 0, 320, 128, coat)
        rect(128, 96, 320, 122, woodd)
        # Arm: lengan mantel gelap + gelang kuningan lebar + tangan kebiruan
        rect(320, 0, 384, 68, coat)
        rect(320, 66, 384, 96, brass)
        rect(320, 74, 384, 88, _dark(brass, 0.80))
        rect(320, 96, 384, 128, skin)
        # Leg: celana laksamana gelap + kaki kebiruan
        rect(384, 0, 448, 80, coat)
        rect(384, 74, 448, 80, brass)
        rect(384, 80, 448, 128, skin)
        # Coat panel: biru-abu gelap dengan garis kuningan kusam di bawah
        rect(448, 0, 512, 128, coat)
        rect(448, 116, 512, 123, brass)

    im = _shade_v(im, 1.04, 0.88)
    im = im.resize((512, 128), Image.LANCZOS)
    return _soft_grain(im, rng, amp=4.0)

def build():
    rng = np.random.default_rng(13)
    col_img = Image.new('RGB', (SIZE, SIZE), (54, 68, 68))
    nrm_arr = np.full((SIZE, SIZE, 3), [0.5, 0.5, 1.0], dtype=np.float32)
    orm_arr = np.full((SIZE, SIZE, 3), [1.0, 0.86, 0.0], dtype=np.float32)

    for i, tier in enumerate(('d1', 'd2', 'd3', 'd4')):
        col_img.paste(draw_face(tier, rng), (i * 128, 0))
        orm_arr[0:128, i * 128:(i + 1) * 128, 1] = 0.76
    for i, name in enumerate(('kelp', 'kelpl', 'coat', 'cloak')):
        c, n, o = _tile_arrays(rng, *MATERIALS[name])
        col_img.paste(Image.fromarray((np.clip(c, 0, 1) * 255).astype('uint8')), (512 + i * 128, 0))
        nrm_arr[0:128, 512 + i * 128:512 + (i + 1) * 128] = n
        orm_arr[0:128, 512 + i * 128:512 + (i + 1) * 128] = o

    for i, tier in enumerate(('d1', 'd2', 'd3', 'd4')):
        ox, oy = (i % 2) * 512, 128 + (i // 2) * 128
        col_img.paste(draw_outfit(tier, rng), (ox, oy))
        h = _noise(rng, 128, 12, 12) * 0.16
        gy, gx = np.roll(h, -1, 0) - np.roll(h, 1, 0), np.roll(h, -1, 1) - np.roll(h, 1, 1)
        v = np.dstack([-gx, gy, np.ones_like(h)]); v /= np.linalg.norm(v, axis=2, keepdims=True)
        for bx in range(0, 512, 128): nrm_arr[oy:oy + 128, ox + bx:ox + bx + 128] = v * 0.5 + 0.5
        orm_arr[oy:oy + 128, ox:ox + 512, 1] = 0.86

    for i, name in enumerate(NAMES):
        c, n, o = _tile_arrays(rng, *MATERIALS[name])
        x0, y0 = (i % 8) * TILE, 384 + (i // 8) * TILE
        col_img.paste(Image.fromarray((np.clip(c, 0, 1) * 255).astype('uint8')), (x0, y0))
        nrm_arr[y0:y0 + TILE, x0:x0 + TILE] = n
        orm_arr[y0:y0 + TILE, x0:x0 + TILE] = o

    os.makedirs(OUT, exist_ok=True)
    col_img.save(f'{OUT}/Drowned_Color.png')
    Image.fromarray((np.clip(nrm_arr, 0, 1) * 255).astype('uint8')).save(f'{OUT}/Drowned_Normal.png')
    Image.fromarray((np.clip(orm_arr, 0, 1) * 255).astype('uint8')).save(f'{OUT}/Drowned_ORM.png')
    print('SAVED', f'{OUT}/Drowned_{{Color,Normal,ORM}}.png', SIZE)

if __name__ == '__main__':
    build()
