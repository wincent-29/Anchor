"""Atlas bersama semua Pirate (1024 x 1024): Face Decal 2D gaya Arcane Odyssey + UV pakaian R15 (d1-d4) + 40 petak material PBR lembut.
   python pirate_tex.py  ->  ../textures_pirate/Pirate_{Color,Normal,ORM}.png

Tata letak 1024 x 1024 (koordinat piksel PIL: y=0 di atas; UV Blender: v = 1 - y/1024):
  y =   0..128 : 4 Face Decal (d1..d4, @ 128x128 di x=0..512) + 4 Swatch kain/kulit gradien (@ 128x128 di x=512..1024)
  y = 128..384 : 4 Set Pakaian UV (d1 kiri-atas, d2 kanan-atas, d3 kiri-bawah, d4 kanan-bawah; masing-masing 512x128):
                   dx =   0..128 : Torso Front
                   dx = 128..256 : Torso Back
                   dx = 256..320 : Torso Side
                   dx = 320..384 : Arm (bahu atas -> tangan bawah)
                   dx = 384..448 : Leg (pinggul atas -> telapak bawah)
                   dx = 448..512 : Coat / Cape Panel (atas terang -> bawah sedikit gelap + jahitan halus)
  y = 384..1024: 5 baris x 8 kolom = 40 petak material PBR (masing-masing 128x128) untuk aksesori 3D & senjata.
"""
import math, os
try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    np = Image = ImageDraw = ImageFilter = None

OUT = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/../textures_pirate')
SIZE = 1024
TILE = 128

# ---------- 40 petak material di baris y=384..1024 (5 x 8). Nama -> (terang, gelap, roughness, metallic, kind)
MATERIALS = dict(
    skin1=((216, 174, 140), (194, 150, 118), .72, 0, 'skin'),
    skin2=((170, 126, 96), (148, 106, 78), .72, 0, 'skin'),
    skin3=((204, 162, 132), (182, 140, 112), .72, 0, 'skin'),
    skin4=((190, 144, 114), (168, 122, 94), .72, 0, 'skin'),
    hair=((86, 58, 40), (62, 40, 28), .84, 0, 'hair'),
    haird=((46, 36, 32), (30, 23, 21), .84, 0, 'hair'),
    black=((42, 40, 44), (30, 29, 33), .82, 0, 'cloth'),
    felt=((44, 40, 46), (32, 29, 35), .92, 0, 'cloth'),

    red=((138, 38, 44), (108, 28, 34), .88, 0, 'cloth'),
    redd=((88, 26, 34), (66, 19, 26), .88, 0, 'cloth'),
    redl=((182, 62, 54), (148, 46, 42), .86, 0, 'cloth'),
    linen=((216, 208, 190), (188, 180, 162), .90, 0, 'cloth'),
    linend=((174, 164, 144), (148, 138, 120), .90, 0, 'cloth'),
    pants=((78, 76, 84), (60, 58, 66), .90, 0, 'cloth'),
    pantsd=((48, 48, 56), (36, 36, 44), .90, 0, 'cloth'),
    vest=((52, 56, 66), (38, 42, 50), .88, 0, 'cloth'),

    leather=((112, 74, 48), (86, 54, 34), .70, 0, 'leather'),
    leatherd=((62, 44, 34), (46, 32, 25), .70, 0, 'leather'),
    leatherl=((156, 114, 74), (128, 90, 56), .72, 0, 'leather'),
    rope=((176, 150, 108), (144, 120, 84), .92, 0, 'rope'),
    wood=((132, 92, 58), (94, 62, 38), .80, 0, 'grain'),
    woodd=((88, 62, 44), (60, 42, 29), .82, 0, 'grain'),
    iron=((96, 100, 108), (68, 72, 80), .52, .55, 'metal'),
    steel=((178, 184, 190), (138, 144, 152), .42, .62, 'metal'),

    brass=((204, 162, 78), (154, 116, 48), .44, .60, 'metal'),
    bronze=((174, 126, 70), (128, 88, 46), .48, .55, 'metal'),
    gold=((224, 184, 88), (178, 136, 54), .38, .65, 'metal'),
    pupil=((34, 28, 26), (22, 18, 17), .40, 0, 'skin'),
    flag1=((178, 148, 92), (140, 114, 68), .90, 0, 'cloth'),
    flag2=((82, 110, 128), (58, 82, 98), .90, 0, 'cloth'),
    flag3=((192, 184, 162), (158, 150, 130), .90, 0, 'cloth'),
    boot=((54, 40, 34), (38, 28, 24), .68, 0, 'leather'),
)
NAMES = list(MATERIALS)

# ---------- Pemetaan wilayah UV (u0, v0, u1, v1) di ruang UV Blender (v=0 bawah, v=1 atas)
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

# ---------- Pembangkit derau lembut
def _noise(rng, n, fy, fx):
    F = np.fft.rfft2(rng.standard_normal((n, n)))
    ky, kx = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.rfftfreq(n) * n, indexing='ij')
    arr = np.fft.irfft2(F * np.exp(-(ky / fy) ** 2 - (kx / fx) ** 2), (n, n))
    mx = np.abs(arr).max()
    return arr / mx if mx > 1e-9 else arr

def _tile_arrays(rng, a, b, ro, me, kind, n=TILE):
    lo, mid, fine = _noise(rng, n, 3, 3), _noise(rng, n, 10, 10), _noise(rng, n, 38, 38)
    k = .46 + .32 * lo + .16 * mid
    h = .22 * mid + .06 * fine
    if kind == 'skin':
        k = .48 + .20 * lo + .08 * mid
        h = .06 * mid
    elif kind == 'hair':
        g = _noise(rng, n, 2, 24)
        k = .46 + .28 * lo + .36 * g
        h = .45 * g + .12 * mid
    elif kind == 'cloth':
        g = _noise(rng, n, 6, 16)
        k = .46 + .26 * lo + .18 * g
        h = .20 * g + .08 * fine
    elif kind == 'leather':
        k = .46 + .34 * lo + .24 * mid
        h = .28 * mid + .14 * fine
    elif kind == 'rope':
        y, x = np.mgrid[0:n, 0:n] / n
        tw = np.sin(2 * np.pi * (x * 10 + y * 10))
        k = .48 + .25 * tw + .16 * lo
        h = .55 * tw + .15 * mid
    elif kind == 'grain':
        g = _noise(rng, n, 2, 22)
        k = .46 + .45 * g + .18 * lo
        h = .60 * g + .14 * mid
    elif kind == 'metal':
        g = _noise(rng, n, 3, 42)
        k = .48 + .16 * g + .18 * lo
        h = .14 * mid + .08 * g
    k = np.clip(k, 0, 1)[..., None]
    col = (np.array(a) * (1 - k) + np.array(b) * k) / 255.0
    gy, gx = np.roll(h, -1, 0) - np.roll(h, 1, 0), np.roll(h, -1, 1) - np.roll(h, 1, 1)
    v = np.dstack([-gx * 1.1, gy * 1.1, np.ones_like(h)])
    v /= np.linalg.norm(v, axis=2, keepdims=True)
    orm = np.dstack([np.ones((n, n)), np.clip(ro + .05 * lo, 0, 1), np.full((n, n), me)])
    return col, v * .5 + .5, orm

# ---------- Helper lukis 2D supersampled (4x)
def _canvas(w, h, bg, scale=4):
    im = Image.new('RGB', (w * scale, h * scale), bg)
    return im, ImageDraw.Draw(im), scale

def _shade_v(im, top_mul=1.05, bot_mul=0.88):
    arr = np.asarray(im, dtype=np.float32)
    h = arr.shape[0]
    g = np.linspace(top_mul, bot_mul, h, dtype=np.float32)[:, None, None]
    return Image.fromarray(np.clip(arr * g, 0, 255).astype('uint8'))

def _soft_grain(im, rng, amp=6.0):
    arr = np.asarray(im, dtype=np.float32)
    n = _noise(rng, max(arr.shape[0], arr.shape[1]), 14, 14)[:arr.shape[0], :arr.shape[1]]
    return Image.fromarray(np.clip(arr + n[..., None] * amp, 0, 255).astype('uint8'))

def _mix(c1, c2, t):
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1, c2))

def _dark(c, f=0.72):
    return tuple(int(round(v * f)) for v in c)

def _light(c, f=1.12):
    return tuple(min(255, int(round(v * f))) for v in c)

# ---------- 1. Face Decals 2D gaya Arcane Odyssey (supersampled 512 -> 128)
def _draw_eye(dr, cx, cy, sx, s, iris=(64, 46, 36), narrow=0.0, fierce=0.0):
    # Mata gaya Arcane Odyssey: lebih ramping/tajam (action-RPG Roblox), iris tegas menyentuh kelopak atas
    w = 14.2 * s
    h = (9.6 - narrow * 2.8) * s
    # Bayangan lembut kelopak & bawah mata
    dr.ellipse((cx - w * 1.05, cy - h * 1.10, cx + w * 1.05, cy + h * 1.10), fill=(158, 118, 94))
    # Sclera hangat & lebih sempit agar tidak terlihat melotot kartun
    dr.polygon([
        (cx - sx * w * .98, cy - h * .10),
        (cx - sx * w * .45, cy - h * .92),
        (cx + sx * w * .52, cy - h * .95),
        (cx + sx * w * .98, cy - h * .18),
        (cx + sx * w * .62, cy + h * .78),
        (cx - sx * w * .58, cy + h * .78),
    ], fill=(238, 232, 224))
    # Iris penuh menyentuh kelopak atas (kunci tampilan sharp AO/Roblox)
    ir = 6.2 * s
    iy = cy - 0.6 * s
    dr.ellipse((cx - ir, iy - ir * .98, cx + ir, iy + ir * .98), fill=iris)
    pr = 3.5 * s
    dr.ellipse((cx - pr, iy - pr * .98, cx + pr, iy + pr * .98), fill=(22, 18, 18))
    # Kilau kecil tajam di sudut atas iris
    dr.ellipse((cx - 3.4 * s, iy - 3.6 * s, cx - 1.1 * s, iy - 1.3 * s), fill=(248, 246, 242))
    # Kelopak atas gelap tebal & menyudut tegas
    t_in = (fierce * 2.8) * s
    t_out = (-fierce * 1.6) * s
    lid = [
        (cx - sx * w * 1.15, cy - h * .05 + t_in),
        (cx - sx * w * .45, cy - h * 1.12 + t_in * .35),
        (cx + sx * w * .55, cy - h * 1.10 + t_out * .35),
        (cx + sx * w * 1.16, cy - h * .38 + t_out),
        (cx + sx * w * 1.02, cy + h * .02 + t_out),
        (cx + sx * w * .48, cy - h * .55 + t_out * .25),
        (cx - sx * w * .46, cy - h * .55 + t_in * .25),
        (cx - sx * w * .98, cy + h * .14 + t_in),
    ]
    dr.polygon(lid, fill=(24, 19, 18))
    dr.line([(cx - w * .56, cy + h * .78), (cx + w * .56, cy + h * .78)], fill=(68, 48, 40), width=max(1, int(1.4 * s)))

def _draw_brow(dr, cx, cy, sx, s, col, tilt=0.0, thick=4.2):
    # sx = +1 untuk mata kanan layar (kiri karakter), -1 untuk mata kiri layar
    w = 17.5 * s
    th = thick * s
    pts = [
        (cx - sx * w * .95, cy + tilt * s - th * .45),
        (cx - sx * w * .15, cy - th * .72),
        (cx + sx * w * .98, cy - tilt * .65 * s - th * .30),
        (cx + sx * w * .92, cy - tilt * .65 * s + th * .35),
        (cx - sx * w * .10, cy + th * .38),
        (cx - sx * w * .92, cy + tilt * s + th * .55),
    ]
    dr.polygon(pts, fill=col)

def draw_face(tier, rng):
    skin_name = dict(d1='skin1', d2='skin2', d3='skin3', d4='skin4')[tier]
    skin = MATERIALS[skin_name][0]
    skin_d = MATERIALS[skin_name][1]
    im, dr, s = _canvas(128, 128, skin, 4)

    # Shading halus pipi & dagu agar kepala tidak terasa datar seperti plastik
    dr.rectangle((0, 96 * s, 128 * s, 128 * s), fill=_mix(skin, skin_d, 0.35))
    dr.ellipse((14 * s, 56 * s, 44 * s, 82 * s), fill=_mix(skin, (195, 118, 96), 0.16))
    dr.ellipse((84 * s, 56 * s, 114 * s, 82 * s), fill=_mix(skin, (195, 118, 96), 0.16))
    im = im.filter(ImageFilter.GaussianBlur(radius=3 * s))
    dr = ImageDraw.Draw(im)

    lx, rx, ey = 39 * s, 89 * s, 58 * s
    if tier == 'd1':
        # Deckhand: bajak laut muda nakal — smirk percaya diri, alis miring santai
        _draw_eye(dr, lx, ey, -1, s, iris=(78, 54, 38), narrow=0.10, fierce=0.35)
        _draw_eye(dr, rx, ey, +1, s, iris=(78, 54, 38), narrow=0.10, fierce=0.35)
        _draw_brow(dr, lx, ey - 14 * s, -1, s, (64, 42, 30), tilt=3.0, thick=3.6)
        _draw_brow(dr, rx, ey - 15 * s, +1, s, (64, 42, 30), tilt=1.2, thick=3.6)
        # Smirk miring khas Roblox/AO
        pts = [(48 * s, 86 * s), (62 * s, 87 * s), (76 * s, 84 * s), (82 * s, 79 * s)]
        dr.line(pts, fill=(44, 30, 26), width=int(2.8 * s), joint='curve')
        dr.line([(60 * s, 92 * s), (71 * s, 91 * s)], fill=_dark(skin, .84), width=int(1.4 * s))
    elif tier == 'd2':
        # Marauder: veteran garang — mata kanan tajam, mata kiri tertutup eyepatch + bekas luka pipi
        _draw_eye(dr, lx, ey, -1, s, iris=(74, 48, 34), narrow=0.32, fierce=0.80)
        _draw_brow(dr, lx, ey - 13.5 * s, -1, s, (30, 24, 22), tilt=4.5, thick=4.6)
        # Bekas luka di pipi kiri layar (kanan karakter)
        dr.line([(23 * s, 44 * s), (43 * s, 76 * s)], fill=_mix(skin, (132, 74, 66), 0.55), width=int(2.2 * s))
        dr.line([(26 * s, 44 * s), (46 * s, 76 * s)], fill=_light(skin, 1.07), width=int(1.1 * s))
        # Eyepatch 2D di mata kiri karakter (kanan layar) + tali miring bersih
        dr.line([(0, 28 * s), (128 * s, 66 * s)], fill=(30, 26, 26), width=int(4.8 * s))
        dr.polygon([
            (72 * s, 46 * s), (103 * s, 49 * s), (105 * s, 65 * s),
            (94 * s, 72 * s), (78 * s, 71 * s), (71 * s, 60 * s)
        ], fill=(28, 24, 26), outline=(58, 46, 40), width=int(1.5 * s))
        # Bayangan stubble melengkung lembut di rahang (bukan kotak persegi!)
        dr.chord((14 * s, 62 * s, 114 * s, 134 * s), 0, 180, fill=_mix(skin_d, (38, 32, 30), 0.45))
        dr.line([(48 * s, 87 * s), (64 * s, 84 * s), (80 * s, 88 * s)], fill=(30, 22, 20), width=int(3.0 * s))
    elif tier == 'd3':
        # Corsair: pendekar dingin & fokus — mata tajam sipit ala AO duelist
        _draw_eye(dr, lx, ey, -1, s, iris=(58, 72, 84), narrow=0.45, fierce=0.60)
        _draw_eye(dr, rx, ey, +1, s, iris=(58, 72, 84), narrow=0.45, fierce=0.60)
        _draw_brow(dr, lx, ey - 12.5 * s, -1, s, (58, 40, 28), tilt=3.2, thick=3.5)
        _draw_brow(dr, rx, ey - 12.5 * s, +1, s, (58, 40, 28), tilt=3.2, thick=3.5)
        # Bagian bawah tetap diberi warna masker merah agar tidak pernah bocor kulit di tepi kain
        dr.polygon([(0, 74 * s), (64 * s, 70 * s), (128 * s, 74 * s), (128 * s, 128 * s), (0, 128 * s)], fill=(124, 34, 40))
    else:
        # d4 Broadside Captain: kapten berwibawa — alis tebal, mata tajam, bekas luka di pelipis
        _draw_eye(dr, lx, ey, -1, s, iris=(84, 56, 34), narrow=0.35, fierce=0.78)
        _draw_eye(dr, rx, ey, +1, s, iris=(84, 56, 34), narrow=0.35, fierce=0.78)
        _draw_brow(dr, lx, ey - 13.5 * s, -1, s, (26, 22, 22), tilt=4.2, thick=5.0)
        _draw_brow(dr, rx, ey - 13.5 * s, +1, s, (26, 22, 22), tilt=4.2, thick=5.0)
        # Guratan luka tegas di kanan atas mata
        dr.line([(94 * s, 30 * s), (83 * s, 48 * s)], fill=_mix(skin, (130, 70, 62), 0.55), width=int(2.0 * s))
        dr.line([(81 * s, 68 * s), (77 * s, 78 * s)], fill=_mix(skin, (130, 70, 62), 0.50), width=int(1.8 * s))
        # Bayangan jenggot melengkung alami di rahang
        dr.chord((14 * s, 64 * s, 114 * s, 134 * s), 0, 180, fill=_mix(skin_d, (32, 26, 26), 0.55))
        dr.line([(49 * s, 85 * s), (64 * s, 83 * s), (79 * s, 86 * s)], fill=(26, 20, 18), width=int(2.8 * s))

    im = im.resize((128, 128), Image.LANCZOS)
    im = _soft_grain(im, rng, amp=3.5)
    return im

# ---------- 2. Tekstur Pakaian UV 2D (512 x 128 per tier — Classic Roblox Shirt/Pants yang dilukis bersih!)
def _cloth_folds(dr, x0, y0, x1, y1, col, s, n=3):
    # Lipatan kain lembut & sedikit asimetris (bukan garis chevron simetris kaku)
    dark = _dark(col, 0.90)
    lite = _light(col, 1.04)
    w = x1 - x0
    for i in range(n):
        t = (i + 0.45) / n
        yy = y0 + (y1 - y0) * t
        skew = (2.5 if i % 2 == 0 else -2.0) * s
        dr.line([(x0 + w * .12, yy + skew), (x0 + w * .52, yy + 2.2 * s), (x1 - w * .10, yy - skew * .7)], fill=dark, width=max(1, int(1.4 * s)))
        dr.line([(x0 + w * .16, yy + skew - 1.5 * s), (x0 + w * .48, yy + 0.6 * s)], fill=lite, width=max(1, int(0.9 * s)))

def _ao_box(dr, x0, y0, x1, y1, col, s):
    # Bayangan pinggir lembut di atas & bawah blok torso/limb agar terasa berdimensi di Studio
    for i in range(8):
        f = 0.86 + 0.14 * (i / 8)
        dr.line([(x0, y1 - i * s), (x1, y1 - i * s)], fill=_dark(col, f), width=s)

def draw_outfit(tier, rng):
    im, dr, s = _canvas(512, 128, (60, 56, 56), 4)
    skin = MATERIALS[dict(d1='skin1', d2='skin2', d3='skin3', d4='skin4')[tier]][0]
    skin_d = _dark(skin, 0.86)
    red = MATERIALS['red'][0]
    redd = MATERIALS['redd'][0]
    linen = MATERIALS['linen'][0]
    linend = MATERIALS['linend'][0]
    pants = MATERIALS['pants'][0]
    pantsd = MATERIALS['pantsd'][0]
    vest = MATERIALS['vest'][0]
    leather = MATERIALS['leather'][0]
    leatherd = MATERIALS['leatherd'][0]
    leatherl = MATERIALS['leatherl'][0]
    black = MATERIALS['black'][0]
    brass = MATERIALS['brass'][0]
    gold = MATERIALS['gold'][0]
    boot = MATERIALS['boot'][0]

    def rect(x0, y0, x1, y1, fill, outline=None, w=1):
        dr.rectangle((x0 * s, y0 * s, x1 * s, y1 * s), fill=fill, outline=outline, width=int(w * s) if outline else 0)

    def stitch(x0, y0, x1, y1, col, step=5):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(2, int(L / step))
        for i in range(0, n, 2):
            t0, t1 = i / n, min(1, (i + 1) / n)
            dr.line([( (x0 + (x1 - x0) * t0) * s, (y0 + (y1 - y0) * t0) * s ),
                     ( (x0 + (x1 - x0) * t1) * s, (y0 + (y1 - y0) * t1) * s )], fill=col, width=max(1, int(1.3 * s)))

    if tier == 'd1':
        # --- d1 DECKHAND: kemeja krem terbuka di dada + rompi gelap simpel + celana pendek selutut + bot rendah
        # Torso Front (0..128)
        rect(0, 0, 128, 128, linen)
        _cloth_folds(dr, 34 * s, 26 * s, 94 * s, 102 * s, linen, s, 4)
        # Dada V terbuka memperlihatkan kulit + tali kerah kemeja
        dr.polygon([(46 * s, 0), (82 * s, 0), (64 * s, 44 * s)], fill=skin)
        dr.line([(64 * s, 28 * s), (64 * s, 43 * s)], fill=skin_d, width=int(1.8 * s))
        for y in (12, 22, 32):
            w = 13 - (y - 12) * 0.45
            dr.line([((64 - w) * s, y * s), ((64 + w) * s, (y + 3) * s)], fill=leather, width=int(2.0 * s))
            dr.line([((64 + w) * s, y * s), ((64 - w) * s, (y + 3) * s)], fill=leather, width=int(2.0 * s))
        # Rompi gelap kiri & kanan (tanpa pipa tebal — hanya garis jahitan halus + 3 kancing kuningan)
        rect(0, 0, 38, 102, vest)
        rect(90, 0, 128, 102, vest)
        dr.line([(38 * s, 0), (38 * s, 102 * s)], fill=_dark(vest, 0.65), width=int(2.2 * s))
        dr.line([(90 * s, 0), (90 * s, 102 * s)], fill=_dark(vest, 0.65), width=int(2.2 * s))
        stitch(34, 4, 34, 98, _light(vest, 1.35))
        stitch(94, 4, 94, 98, _light(vest, 1.35))
        for y in (42, 64, 86):
            for x in (30, 98):
                dr.ellipse(((x - 3) * s, (y - 3) * s, (x + 3) * s, (y + 3) * s), fill=brass, outline=_dark(brass, .6), width=s)
        # Selempang merah di dasar pinggang (menyambung ke selempang 3D)
        rect(0, 98, 128, 128, red)
        _cloth_folds(dr, 0, 100 * s, 128 * s, 124 * s, red, s, 2)
        # Torso Back (128..256)
        rect(128, 0, 256, 100, vest)
        _cloth_folds(dr, 134 * s, 16 * s, 250 * s, 92 * s, vest, s, 3)
        dr.line([(192 * s, 0), (192 * s, 100 * s)], fill=_dark(vest, 0.72), width=int(1.8 * s))
        rect(128, 98, 256, 128, red)
        # Torso Side (256..320)
        rect(256, 0, 320, 100, vest)
        rect(256, 98, 320, 128, red)
        # Arm (320..384): lengan kemeja digulung setengah + lengan kulit + gelang kulit + tangan
        rect(320, 0, 384, 46, linen)
        rect(320, 40, 384, 48, linend)
        dr.line([(320 * s, 48 * s), (384 * s, 48 * s)], fill=_dark(skin, .76), width=int(2.5 * s))
        rect(320, 48, 384, 128, skin)
        # Gelang kulit tipis di pergelangan
        rect(320, 92, 384, 101, leatherd)
        # Garis jemari samar di ujung tangan balok
        dr.line([(320 * s, 108 * s), (384 * s, 108 * s)], fill=_dark(skin, .90), width=int(1.4 * s))
        # Leg (384..448): celana abu gelap selutut + betis kulit + sepatu kulit rendah
        rect(384, 0, 448, 72, pants)
        _cloth_folds(dr, 386 * s, 12 * s, 446 * s, 66 * s, pants, s, 3)
        rect(384, 65, 448, 73, pantsd)
        rect(384, 73, 448, 96, skin)
        rect(384, 96, 448, 120, boot)
        rect(384, 118, 448, 128, black)
        dr.line([(384 * s, 96 * s), (448 * s, 96 * s)], fill=leather, width=int(2.4 * s))
        # Coat/Accent swatch (448..512)
        rect(448, 0, 512, 128, red)

    elif tier == 'd2':
        # --- d2 MARAUDER: rompi kulit coklat terbuka + dada kulit gelap berotot/luka + celana gelap + bot tinggi bertali
        rect(0, 0, 128, 128, skin)
        # Shading dada / tulang selangka lembut (khas karakter Roblox bertelanjang dada)
        dr.line([(44 * s, 16 * s), (62 * s, 20 * s)], fill=skin_d, width=int(2.0 * s))
        dr.line([(84 * s, 16 * s), (66 * s, 20 * s)], fill=skin_d, width=int(2.0 * s))
        dr.arc((40 * s, 24 * s, 64 * s, 54 * s), 20, 150, fill=skin_d, width=int(2.0 * s))
        dr.arc((64 * s, 24 * s, 88 * s, 54 * s), 30, 160, fill=skin_d, width=int(2.0 * s))
        # Rompi kulit coklat terbuka dengan tali silang di bawah dada
        dr.polygon([(0, 0), (42 * s, 0), (48 * s, 56 * s), (44 * s, 102 * s), (0, 102 * s)], fill=leather)
        dr.polygon([(128 * s, 0), (86 * s, 0), (80 * s, 56 * s), (84 * s, 102 * s), (128 * s, 102 * s)], fill=leather)
        dr.line([(42 * s, 0), (48 * s, 56 * s), (44 * s, 102 * s)], fill=leatherd, width=int(3.0 * s))
        dr.line([(86 * s, 0), (80 * s, 56 * s), (84 * s, 102 * s)], fill=leatherd, width=int(3.0 * s))
        for y in (58, 72, 86):
            dr.line([(46 * s, y * s), (82 * s, (y + 10) * s)], fill=MATERIALS['rope'][0], width=int(2.4 * s))
            dr.line([(82 * s, y * s), (46 * s, (y + 10) * s)], fill=MATERIALS['rope'][0], width=int(2.4 * s))
        # Sabuk gelap + selempang merah gelap di pinggang
        rect(0, 96, 128, 108, redd)
        rect(0, 106, 128, 128, leatherd)
        # Torso Back (128..256)
        rect(128, 0, 256, 98, leather)
        _cloth_folds(dr, 134 * s, 16 * s, 250 * s, 90 * s, leather, s, 3)
        stitch(192, 4, 192, 94, leatherd)
        rect(128, 96, 256, 108, redd)
        rect(128, 106, 256, 128, leatherd)
        # Torso Side (256..320)
        rect(256, 0, 320, 98, leather)
        rect(256, 96, 320, 108, redd)
        rect(256, 106, 320, 128, leatherd)
        # Arm (320..384): telanjang atas + pita merah lengan + bracer kulit + sarung tangan hitam
        rect(320, 0, 384, 72, skin)
        rect(320, 32, 384, 42, red)
        rect(320, 68, 384, 104, leatherd)
        rect(320, 74, 384, 80, leatherl)
        rect(320, 92, 384, 98, leatherl)
        rect(320, 104, 384, 128, black)
        # Leg (384..448): celana gelap + bot kulit tinggi bertali
        rect(384, 0, 448, 70, pantsd)
        _cloth_folds(dr, 386 * s, 12 * s, 446 * s, 64 * s, pantsd, s, 3)
        rect(384, 68, 448, 120, boot)
        rect(384, 68, 448, 76, leather)
        rect(384, 92, 448, 98, leather)
        rect(384, 118, 448, 128, black)
        # Coat/Accent swatch (448..512)
        rect(448, 0, 512, 128, leather)

    elif tier == 'd3':
        # --- d3 CORSAIR: kemeja gelap + jaket duelist merah tua + celana krem rapi + bot hitam tinggi
        # Torso Front (0..128): kemeja hitam rapi di tengah, panel jaket marun di samping
        rect(0, 0, 128, 128, black)
        for y in (22, 42, 62, 82):
            dr.line([(36 * s, y * s), (92 * s, y * s)], fill=_light(black, 1.30), width=int(1.6 * s))
        rect(0, 0, 36, 128, redd)
        rect(92, 0, 128, 128, redd)
        dr.line([(35 * s, 0), (35 * s, 128 * s)], fill=brass, width=int(2.0 * s))
        dr.line([(93 * s, 0), (93 * s, 128 * s)], fill=brass, width=int(2.0 * s))
        for y in (24, 46, 68, 90):
            for x in (26, 102):
                dr.ellipse(((x - 3) * s, (y - 3) * s, (x + 3) * s, (y + 3) * s), fill=gold)
        rect(0, 102, 128, 122, leatherd)
        # Torso Back (128..256)
        rect(128, 0, 256, 128, redd)
        _cloth_folds(dr, 134 * s, 14 * s, 250 * s, 100 * s, redd, s, 4)
        rect(128, 102, 256, 122, leatherd)
        # Torso Side (256..320)
        rect(256, 0, 320, 128, redd)
        rect(256, 102, 320, 122, leatherd)
        # Arm (320..384): lengan baju krem gembung/rapi + sarung tangan duelist hitam berlis tipis
        rect(320, 0, 384, 72, linen)
        _cloth_folds(dr, 322 * s, 10 * s, 382 * s, 66 * s, linen, s, 3)
        rect(320, 68, 384, 74, brass)
        rect(320, 74, 384, 128, black)
        # Leg (384..448): celana krem + bot hitam tinggi berlis emas tipis
        rect(384, 0, 448, 64, linen)
        _cloth_folds(dr, 386 * s, 12 * s, 446 * s, 58 * s, linen, s, 3)
        rect(384, 62, 448, 68, leatherl)
        rect(384, 68, 448, 120, black)
        rect(384, 92, 448, 96, leatherd)
        rect(384, 118, 448, 128, (24, 24, 28))
        # Coat/Cape panel (448..512): merah tua halus dengan garis emas tipis di tepi bawah
        rect(448, 0, 512, 128, red)
        rect(448, 118, 512, 124, gold)

    else:
        # --- d4 BROADSIDE CAPTAIN: rompi dalam hitam berkancing emas + mantel merah + celana gelap + bot kapten
        rect(0, 0, 128, 128, black)
        # Kerah putih tipis di bagian atas leher
        dr.polygon([(46 * s, 0), (82 * s, 0), (64 * s, 26 * s)], fill=linen)
        # Barisan kancing emas rapi di rompi dalam
        dr.line([(64 * s, 26 * s), (64 * s, 104 * s)], fill=_light(black, 1.35), width=int(1.6 * s))
        for y in (36, 54, 72, 90):
            dr.ellipse((61 * s, (y - 3) * s, 67 * s, (y + 3) * s), fill=gold)
            dr.line([(44 * s, y * s), (58 * s, y * s)], fill=brass, width=int(1.4 * s))
            dr.line([(70 * s, y * s), (84 * s, y * s)], fill=brass, width=int(1.4 * s))
        rect(0, 0, 32, 128, red)
        rect(96, 0, 128, 128, red)
        rect(0, 98, 128, 124, leatherd)
        # Torso Back & Side
        rect(128, 0, 320, 128, red)
        _cloth_folds(dr, 134 * s, 16 * s, 250 * s, 102 * s, red, s, 4)
        rect(128, 98, 320, 124, leatherd)
        # Arm (320..384): lengan mantel merah + manset kapten marun berlis emas + sarung tangan hitam
        rect(320, 0, 384, 70, red)
        rect(320, 68, 384, 74, gold)
        rect(320, 74, 384, 98, redd)
        rect(320, 96, 384, 100, brass)
        rect(320, 100, 384, 128, black)
        # Leg (384..448): celana gelap + bot hitam kapten berlis emas
        rect(384, 0, 448, 66, pantsd)
        rect(384, 64, 448, 70, gold)
        rect(384, 70, 448, 120, black)
        rect(384, 118, 448, 128, (22, 22, 26))
        # Coat panel (448..512): merah kapten dengan trim emas tipis rapi di bawah
        rect(448, 0, 512, 128, red)
        rect(448, 116, 512, 123, gold)

    # AO vertikal halus di semua blok + sedikit grain kain
    im = _shade_v(im, top_mul=1.04, bot_mul=0.88)
    im = im.resize((512, 128), Image.LANCZOS)
    im = _soft_grain(im, rng, amp=4.0)
    return im

def build():
    rng = np.random.default_rng(7)
    col_img = Image.new('RGB', (SIZE, SIZE), (60, 56, 54))
    nrm_arr = np.full((SIZE, SIZE, 3), [0.5, 0.5, 1.0], dtype=np.float32)
    orm_arr = np.full((SIZE, SIZE, 3), [1.0, 0.86, 0.0], dtype=np.float32)

    # 1. Baris 0 (y=0..128): 4 Face Decal (x=0..512) + 4 Swatch gradien rambut/kain (x=512..1024)
    for i, tier in enumerate(('d1', 'd2', 'd3', 'd4')):
        f = draw_face(tier, rng)
        col_img.paste(f, (i * 128, 0))
        orm_arr[0:128, i * 128:(i + 1) * 128, 1] = 0.72
    # Swatch tambahan x=512..1024
    for i, name in enumerate(('hair', 'haird', 'red', 'redd')):
        c, n, o = _tile_arrays(rng, *MATERIALS[name])
        col_img.paste(Image.fromarray((np.clip(c, 0, 1) * 255).astype('uint8')), (512 + i * 128, 0))
        nrm_arr[0:128, 512 + i * 128:512 + (i + 1) * 128] = n
        orm_arr[0:128, 512 + i * 128:512 + (i + 1) * 128] = o

    # 2. Baris 1-2 (y=128..384): 4 Set Pakaian UV 2D
    for i, tier in enumerate(('d1', 'd2', 'd3', 'd4')):
        ox = (i % 2) * 512
        oy = 128 + (i // 2) * 128
        oim = draw_outfit(tier, rng)
        col_img.paste(oim, (ox, oy))
        # Normal kain sangat halus pada area pakaian
        h = _noise(rng, 128, 12, 12) * 0.16
        gy, gx = np.roll(h, -1, 0) - np.roll(h, 1, 0), np.roll(h, -1, 1) - np.roll(h, 1, 1)
        v = np.dstack([-gx, gy, np.ones_like(h)])
        v /= np.linalg.norm(v, axis=2, keepdims=True)
        for bx in range(0, 512, 128):
            nrm_arr[oy:oy + 128, ox + bx:ox + bx + 128] = v * 0.5 + 0.5
        orm_arr[oy:oy + 128, ox:ox + 512, 1] = 0.86

    # 3. Baris 3-7 (y=384..1024): 40 petak material PBR
    for i, name in enumerate(NAMES):
        c, n, o = _tile_arrays(rng, *MATERIALS[name])
        x0, y0 = (i % 8) * TILE, 384 + (i // 8) * TILE
        col_img.paste(Image.fromarray((np.clip(c, 0, 1) * 255).astype('uint8')), (x0, y0))
        nrm_arr[y0:y0 + TILE, x0:x0 + TILE] = n
        orm_arr[y0:y0 + TILE, x0:x0 + TILE] = o

    os.makedirs(OUT, exist_ok=True)
    col_img.save(f'{OUT}/Pirate_Color.png')
    Image.fromarray((np.clip(nrm_arr, 0, 1) * 255).astype('uint8')).save(f'{OUT}/Pirate_Normal.png')
    Image.fromarray((np.clip(orm_arr, 0, 1) * 255).astype('uint8')).save(f'{OUT}/Pirate_ORM.png')
    print('SAVED', f'{OUT}/Pirate_{{Color,Normal,ORM}}.png', SIZE)

if __name__ == '__main__':
    build()
